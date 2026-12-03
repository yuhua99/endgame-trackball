# /// script
# dependencies = ["scipy"]
# ///
"""Swap the top-shell skin for G1: cad run shell/skin/g1/swap_skin.py IN.step OUT.step [SAMPLES.npz]

Every solid is cut at a smooth surface B that runs inside the old skin, PLATE_GAP below
min(old top, G1); each solid's own section on B is extruded up to the G1 envelope, so slots keep
their width and nothing below B moves. The outer BAND_W of the frame above BAND_Z is rebuilt from
the envelope, keeping the USB-C notch and the front-wall hole; it starts where the old outer wall
still meets the outline (BAND_ZONES; BAND_Z beside the roller windows, where the stock wall bulges
up to 0.006 mm past the outline). The band fill reaches FILL_OVERLAP into the kept frame so the two
overlap instead of touching. The frame is rebuilt in tiles (booleans on the whole frame fail) and
glued back; a tile or button whose boolean fails takes the mirror of its partner, unless it holds a
known asymmetric feature (ASYMMETRIC).
"""
import hashlib
import math
import sys
import time
import numpy as np
import build123d as bd
from pathlib import Path
from scipy.ndimage import distance_transform_edt

sys.path.insert(0, str(Path(__file__).parent))
import skin_g1 as g
import rib_junction

PLATE_GAP, UNDER_GAP, TOP_GAP = 0.45, 0.15, 0.2
B_POLES, B_SMOOTH, RAY_STEP = (40, 44), 0.02, 1.0
BAND_Z, BAND_W = 16.29, 1.6
BAND_ZONES = (
    ((-48, 48, -58, -21.6), 1.6, 14.6),
    ((-48, 48, -58, -21.6), 2.5, 16.3),
    ((-48, -40, -0.3, 33.25), 1.6, 16.2),
    ((40, 48, -0.3, 33.25), 1.6, 16.2),
    ((-36, 36, 33.25, 52), 1.6, 16.21),
    ((-48, -36, 33, 50), 2.5, 15.55),
    ((36, 48, 33, 50), 2.5, 15.55),
)
TILES_X = (-50, -22.58, -0.25, 0.25, 22.58, 50)
TILES_Y = (-60, -23.64, 9.0, 55)
FILL_OVERLAP = 0.05
NOTCH_X, NOTCH_Z0, NOTCH_SPRING, NOTCH_R, NOTCH_Y0 = 7.2, 10.15, 15.0, 3.5, 43.0
HOLE_X, HOLE_Z, HOLE_R, HOLE_CONE_Y, HOLE_CONE_DEG = -19.87, 14.1, 1.5, 46.8, 31.0
ASYMMETRIC = ((-22.4, -17.3, 44.0, 49.0),)
T0 = time.time()


def nondestructive():
    """OCCT booleans may modify their inputs; shapes reused across operations must stay intact."""
    import build123d.topology.shape_core as sc
    bool_op, topods_bool_op, splitter = sc.Shape._bool_op, sc._topods_bool_op, sc.BRepAlgoAPI_Splitter

    def make_splitter():
        s = splitter()
        s.SetNonDestructive(True)
        return s

    def patched(self, args, tools, operation):
        operation.SetNonDestructive(True)
        return bool_op(self, args, tools, operation)

    def patched_topods(args, tools, operation):
        operation.SetNonDestructive(True)
        return topods_bool_op(args, tools, operation)

    sc.Shape._bool_op, sc._topods_bool_op, sc.BRepAlgoAPI_Splitter = patched, patched_topods, make_splitter


nondestructive()


def log(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)


def sample(shape):
    from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
    from OCP.gp import gp_Lin, gp_Pnt, gp_Dir
    it = IntCurvesFace_ShapeIntersector()
    it.Load(shape.wrapped, 1e-6)
    xs = np.arange(-45.0, 45.01, RAY_STEP) + 0.013
    ys = np.arange(-53.5, 48.21, RAY_STEP) + 0.017
    top, bot = np.full((len(ys), len(xs)), np.nan), np.full((len(ys), len(xs)), np.nan)
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            it.Perform(gp_Lin(gp_Pnt(x, y, 40), gp_Dir(0, 0, -1)), -1e9, 1e9)
            zz = sorted({round(it.Pnt(k).Z(), 4) for k in range(1, it.NbPnt() + 1)}, reverse=True)
            top[j, i], bot[j, i] = (zz + [np.nan, np.nan])[:2]
    return xs, ys, top, bot


def plate_bottom(xs, ys, top, bot):
    X, Y = np.meshgrid(xs, ys)
    new = g.skin_z(X, Y)
    ok = np.isfinite(top) & np.isfinite(bot) & (top > new - 1.8) & (g.dist_in(X, Y) >= 0) & (top - bot > 0.6)
    idx = distance_transform_edt(~ok, return_distances=False, return_indices=True)
    z = (np.minimum(top, new) - PLATE_GAP)[tuple(idx)].ravel()
    hi = np.where(ok, np.minimum(top, new) - TOP_GAP, 99).ravel()
    lo = np.where(ok, bot + UNDER_GAP, -99).ravel()
    (Bu, ku), (Bv, kv) = g.bases(X.ravel(), Y.ravel(), B_POLES)
    D = g.smoothing_rows(B_POLES)
    A = np.einsum("ri,rj->rij", Bu, Bv).reshape(len(z), -1)
    Pinv = np.linalg.pinv(np.vstack([A, B_SMOOTH * D]))
    for _ in range(60):
        c = Pinv @ np.concatenate([z, np.zeros(len(D))])
        f = A @ c
        over, under = np.maximum(f - hi, 0), np.maximum(lo - f, 0)
        if over.max() < 1e-3 and under.max() < 1e-3:
            break
        z = z - 1.5 * over + 1.5 * under
    log(f"B: {over.max():.4f} over its ceiling, {under.max():.4f} under its floor")
    assert over.max() < 2e-3 and under.max() < 2e-3
    return g.bspline_face(c.reshape(B_POLES), ku, kv)


def band(extra=0.0):
    ol = g.outline()

    def ring(w, z0):
        tall = 40 - z0
        return (bd.extrude(bd.offset(ol, 1.0).moved(bd.Location((0, 0, z0))), tall)
                - bd.extrude(bd.offset(ol, -w - extra).moved(bd.Location((0, 0, z0))), tall))

    out = ring(BAND_W, BAND_Z)
    for (x0, x1, y0, y1), w, z0 in BAND_ZONES:
        out = out + (ring(w, z0) & (bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, 25) * bd.Box(x1 - x0, y1 - y0, 40)))
    return out


def usb_notch():
    xs, zt = NOTCH_X - NOTCH_R, NOTCH_SPRING + NOTCH_R
    with bd.BuildSketch(bd.Plane.XZ) as sk:
        with bd.BuildLine():
            bd.Line((-NOTCH_X, NOTCH_Z0), (-NOTCH_X, NOTCH_SPRING))
            bd.RadiusArc((-NOTCH_X, NOTCH_SPRING), (-xs, zt), NOTCH_R)
            bd.Line((-xs, zt), (xs, zt))
            bd.RadiusArc((xs, zt), (NOTCH_X, NOTCH_SPRING), NOTCH_R)
            bd.Line((NOTCH_X, NOTCH_SPRING), (NOTCH_X, NOTCH_Z0))
            bd.Line((NOTCH_X, NOTCH_Z0), (-NOTCH_X, NOTCH_Z0))
        bd.make_face()
    return bd.Pos(0, g.FRONT_Y + 2.75, 0) * bd.extrude(sk.sketch, g.FRONT_Y + 2.75 - NOTCH_Y0)


def front_hole():
    length = 50.0 - HOLE_CONE_Y
    cone = bd.Cone(HOLE_R, HOLE_R + length * math.tan(math.radians(HOLE_CONE_DEG)), length,
                   align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    bore = bd.Pos(0, 0, -1) * bd.Cylinder(HOLE_R, 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    return bd.Pos(HOLE_X, HOLE_CONE_Y, HOLE_Z) * bd.Rot(-90, 0, 0) * (cone + bore)


def symmetric(x0, x1, y0, y1):
    return not any(((a0 < x1 and x0 < a1) or (a0 < -x0 and -x1 < a1)) and b0 < y1 and y0 < b1 for a0, a1, b0, b1 in ASYMMETRIC)


def solids_of(r):
    if isinstance(r, (list, tuple)):
        return [s for p in r for s in solids_of(p)]
    return [] if r is None else list(r.solids())


def on_face(f, surf):
    from OCP.GeomAPI import GeomAPI_ProjectPointOnSurf
    from OCP.BRep import BRep_Tool
    from OCP.gp import gp_Pnt
    p = f.position_at(0.5, 0.5)
    return GeomAPI_ProjectPointOnSurf(gp_Pnt(*p), BRep_Tool.Surface_s(surf.wrapped)).LowerDistance() < 1e-4


def regrow(part, bface, env, fill=None):
    below = bd.Compound(solids_of(part.split(bface, keep=bd.Keep.BOTTOM)))
    faces = [f for a in solids_of(part.split(bface, keep=bd.Keep.TOP)) for f in a.faces() if on_face(f, bface)]
    new = below
    if faces:
        new = new + (bd.Compound([bd.extrude(f, amount=15, dir=(0, 0, 1)) for f in faces]) & env)
    if fill is not None and fill.solids():
        new = new + fill
    return new, len(faces)


def glue(parts):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
    from OCP.BOPAlgo import BOPAlgo_GlueEnum
    from OCP.collections import List_TopoDS_Shape
    args, tools = List_TopoDS_Shape(), List_TopoDS_Shape()
    args.Append(parts[0].wrapped)
    for p in parts[1:]:
        tools.Append(p.wrapped)
    fuse = BRepAlgoAPI_Fuse()
    fuse.SetArguments(args)
    fuse.SetTools(tools)
    fuse.SetGlue(BOPAlgo_GlueEnum.BOPAlgo_GlueShift)
    fuse.SetNonDestructive(True)
    fuse.SetRunParallel(False)
    fuse.Build()
    return bd.Shape.cast(fuse.Shape())



def clean(shape):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Check
    return BRepAlgoAPI_Check(shape.wrapped, True, True).IsValid()


def fix(shape):
    from OCP.ShapeFix import ShapeFix_Shape
    f = ShapeFix_Shape(shape.wrapped)
    f.Perform()
    return bd.Shape.cast(f.Shape())


def tiles(main):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Splitter
    from OCP.collections import List_TopoDS_Shape
    volume = main.volume
    args, tools = List_TopoDS_Shape(), List_TopoDS_Shape()
    args.Append(main.wrapped)
    for x in TILES_X[1:-1]:
        tools.Append(bd.Face.make_rect(130, 40, bd.Plane(origin=(x, 0, 21), x_dir=(0, 1, 0), z_dir=(1, 0, 0))).wrapped)
    for y in TILES_Y[1:-1]:
        tools.Append(bd.Face.make_rect(110, 40, bd.Plane(origin=(0, y, 21), x_dir=(1, 0, 0), z_dir=(0, 1, 0))).wrapped)
    sp = BRepAlgoAPI_Splitter()
    sp.SetNonDestructive(True)
    sp.SetArguments(args)
    sp.SetTools(tools)
    sp.Build()
    pieces = bd.Shape.cast(sp.Shape()).solids()
    total = sum(p.volume for p in pieces)
    log(f"frame split into {len(pieces)} pieces, {total:.2f} of {volume:.2f} mm3, {sum(not p.is_valid for p in pieces)} invalid")
    out = {}
    for p in pieces:
        c = p.center()
        key = (sum(c.X > x for x in TILES_X[1:-1]), sum(c.Y > y for y in TILES_Y[1:-1]))
        out.setdefault(key, []).append(p)
    return out


def regrow_frame(main, bface, env):
    fill = (band(FILL_OVERLAP) & env) - usb_notch() - front_hole()
    out = {}
    for (i, j), pieces in sorted(tiles(main).items()):
        x0, x1, y0, y1 = TILES_X[i], TILES_X[i + 1], TILES_Y[j], TILES_Y[j + 1]
        box = bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, 21) * bd.Box(x1 - x0, y1 - y0, 30)
        part = bd.Compound(pieces)
        vol = part.volume
        part = fix(rib_junction.rebuild(part, box))
        part = fix(part - band())
        new, n = regrow(part, bface, env & box, fill & box)
        new = fix(new)
        ok = n > 0 and new.is_valid and clean(new)
        log(f"frame tile x {x0}..{x1} y {y0}..{y1}: {vol:.2f} -> {new.volume:.2f} mm3, {n} B faces, {len(new.solids())} solid(s), ok {ok}")
        out[(i, j)] = new if ok else None
    for (i, j), new in out.items():
        if new is None:
            mirror = (len(TILES_X) - 2 - i, j)
            assert out[mirror] is not None and symmetric(TILES_X[i], TILES_X[i + 1], TILES_Y[j], TILES_Y[j + 1]), (i, j)
            out[(i, j)] = out[mirror].mirror(bd.Plane.YZ)
            log(f"tile {(i, j)} failed; using the mirror of tile {mirror}")
    return glue(list(out.values()))


def swap(src, dst, cache=None):
    old = sorted(bd.import_step(src).solids(), key=lambda s: -s.volume)
    log(f"{len(old)} solids read")
    digest = hashlib.md5(Path(src).read_bytes()).hexdigest()
    data = np.load(cache) if cache and Path(cache).exists() else None
    if data is not None and "src" in data.files and str(data["src"]) == digest:
        xs, ys, top, bot = (data[k] for k in ("xs", "ys", "top", "bot"))
    else:
        xs, ys, top, bot = sample(bd.Compound(old))
        if cache:
            np.savez(cache, xs=xs, ys=ys, top=top, bot=bot, src=digest)
    log("old skin sampled")
    bface = plate_bottom(xs, ys, top, bot)
    env = g.envelope()
    out = solids_of(regrow_frame(old[0], bface, env))
    log(f"frame: {old[0].volume:.1f} -> {sum(q.volume for q in out):.1f} mm3, {len(out)} solid(s)")
    buttons, ok = {}, {}
    for k, s in enumerate(old[1:], 1):
        buttons[k], n = regrow(s, bface, env)
        ok[k] = clean(buttons[k])
        log(f"button {k}: {s.volume:.1f} -> {buttons[k].volume:.1f} mm3, {n} B faces, {len(buttons[k].solids())} solid(s), clean {ok[k]}")
    for k in buttons:
        if not ok[k]:
            c = old[k].center()
            partner = min(buttons, key=lambda j: (old[j].center() - bd.Vector(-c.X, c.Y, c.Z)).length)
            assert ok[partner] and abs(old[partner].volume - old[k].volume) < 2.0, (k, partner)
            assert (old[partner].center() - bd.Vector(-c.X, c.Y, c.Z)).length < 0.05, (k, partner)
            buttons[k] = buttons[partner].mirror(bd.Plane.YZ)
            log(f"button {k}: self-intersecting; using the mirror of button {partner}")
        out += solids_of(buttons[k])
    assert len(out) == len(old), (len(out), len(old))
    bd.export_step(bd.Compound(out), dst)
    log("written", dst)


if __name__ == "__main__":
    swap(*sys.argv[1:4])
