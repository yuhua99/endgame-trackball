# /// script
# dependencies = ["numpy", "scipy"]
# ///
"""Hang the 8 top-shell buttons on their flexures: cad run shell/flexures/build.py OUT.step

Input is the G1 shell before the flexures (frame + 8 loose buttons, with the ball-cup fix; commit SRC_COMMIT), the 24 hinges
in hinges.brep (laid out in plan.json, build data in hinges.json) and the top/side-up stop block in
stop_block.brep. The side-up buttons lose their underside cross bar and the 0.0004 mm pad under it
(the -X button is the mirror of the +X one); the frame loses the old top/side-up stop and the
bottom-corner locating pin and gains the two new stops. Whole-frame booleans fail on this shell, so
the frame is edited per tile (swap_skin.tiles()); each hinge is split at mid-span, its button half
fused into the button and its frame half into the frame tiles, and everything is glued.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
import numpy as np
import build123d as bd

HERE = Path(__file__).parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE.parent / "skin" / "g1"))
import swap_skin as ss
from swap_skin import log

SRC_COMMIT = "331e734"
BAR_WALL_Y = (13.727, 17.977)
BAR_WALL_X = (24.533, 26.08)
BAR_PAD = (23.7, 40.2, 14.8, 16.9)
OLD_STOP_C, OLD_STOP_U = (24.17, 22.92), (0.34, 0.94)
OLD_STOP = ((25.11, 21.45), (25.8, 23.34), (25.57, 23.6), (23.32, 24.43), (22.52, 22.22), (24.77, 21.4))
CORNER_C, CORNER_U = (27.2, -37.2), (0.778, -0.628)
PIN_C, PIN_R, PIN_Z0 = (30.2, -40.4), 2.75, 14.0
Z_STOP_PLANE, Z_PIN_PLANE = 18.9004, 19.3004
TX, TY = ss.TILES_X, ss.TILES_Y


def source_shell():
    data = subprocess.run(["git", "-C", str(REPO), "show", f"{SRC_COMMIT}:shell/top_case.step"], check=True, capture_output=True).stdout
    with tempfile.NamedTemporaryFile(suffix=".step") as f:
        f.write(data)
        f.flush()
        return sorted(bd.import_step(f.name).solids(), key=lambda s: -s.volume)


def bop(kind, a, tools):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
    from OCP.collections import List_TopoDS_Shape
    op = {"cut": BRepAlgoAPI_Cut, "fuse": BRepAlgoAPI_Fuse}[kind]()
    la, lt = List_TopoDS_Shape(), List_TopoDS_Shape()
    la.Append(a.wrapped)
    for t in tools:
        lt.Append(t.wrapped)
    op.SetArguments(la)
    op.SetTools(lt)
    op.SetFuzzyValue(1e-4)
    op.SetNonDestructive(True)
    op.Build()
    assert op.IsDone(), kind
    return bd.Compound(op.Shape())


def unify(x):
    from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
    u = ShapeUpgrade_UnifySameDomain(x.wrapped, True, True, False)
    u.Build()
    return bd.Compound(u.Shape()).solids()[0]


def prism(pts, z0, z1):
    f = bd.Face(bd.Wire.make_polygon(pts, close=True))
    f = f if f.normal_at().Z > 0 else -f
    return bd.extrude(bd.Pos(0, 0, z0) * f, amount=z1 - z0)


def bar_tool(b):
    from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
    from OCP.ShapeFix import ShapeFix_Shape

    def wall(y):
        return [f for f in b.faces() if f.geom_type == bd.GeomType.PLANE and abs(f.bounding_box().min.Y - y) < 1e-3
                and f.bounding_box().max.Y - f.bounding_box().min.Y < 1e-4 and f.area > 5][0]

    def curve(f):
        return [e for e in f.edges() if e.geom_type == bd.GeomType.BSPLINE][0]

    def loop(e, y):
        p0, p1 = e.position_at(0), e.position_at(1)
        hi, lo = (p0, p1) if p0.Z > p1.Z else (p1, p0)
        a, c = bd.Vector(hi.X, y, 19.0), bd.Vector(lo.X, y, 19.0)
        if p0.Z < p1.Z:
            e = bd.Edge(e.wrapped.Reversed())
        return bd.Wire([e, bd.Edge.make_line(lo, c), bd.Edge.make_line(c, a), bd.Edge.make_line(a, hi)])

    (y1, y2), (x1, x2) = BAR_WALL_Y, BAR_WALL_X
    e1, e2 = curve(wall(y1)), curve(wall(y2))
    e1 = bd.Pos(-0.05 * (x2 - x1) / (y2 - y1), -0.05, 0) * e1
    ts = BRepOffsetAPI_ThruSections(True, True)
    ts.AddWire(loop(e1, y1 - 0.05).wrapped)
    ts.AddWire(loop(e2, y2).wrapped)
    ts.CheckCompatibility(False)
    ts.Build()
    fix = ShapeFix_Shape(ts.Shape())
    fix.SetPrecision(1e-6)
    fix.Perform()
    px0, px1, py0, py1 = BAR_PAD
    pad = bd.Pos((px0 + px1) / 2, (py0 + py1) / 2, (19.0 + Z_PIN_PLANE) / 2) * bd.Box(px1 - px0, py1 - py0, Z_PIN_PLANE - 19.0)
    t = bop("fuse", bd.Compound(fix.Shape()).solids()[0], [pad]).solids()
    assert len(t) == 1
    return t[0]


def frame_tools():
    u = np.array(OLD_STOP_U) / np.linalg.norm(OLD_STOP_U)
    n = np.array([u[1], -u[0]])
    c0 = np.array(OLD_STOP_C)
    old = np.array(OLD_STOP)
    ou, ow = (old - c0) @ u, (old - c0) @ n
    u0, u1, w0, w1 = min(ou.min() - 0.1, -2.3), max(ou.max() + 0.1, 2.3), ow.min() - 0.1, ow.max() + 0.1
    P = lambda uu, ww: bd.Vector(*(c0 + u * uu + n * ww), 0)
    old_stop = prism([P(u0, w0), P(u1, w0), P(u1, w1), P(u0, w1)], 16.8, Z_STOP_PLANE)
    u2 = np.array(CORNER_U) / np.linalg.norm(CORNER_U)
    n2 = np.array([u2[1], -u2[0]])
    c2 = np.array(CORNER_C)
    Q = lambda uu, ww: bd.Vector(*(c2 + u2 * uu + n2 * ww), 0)
    corner = bop("fuse", prism([Q(-1.6, -3.3), Q(1.6, -3.3), Q(1.0, 1.85), Q(-1.0, 1.85)], 16.9, 18.2),
                 [prism([Q(-0.8, -1.2), Q(0.8, -1.2), Q(0.8, -0.17), Q(-0.8, -0.17)], 17.9, 19.31)]).solids()[0]
    pin = bd.Pos(*PIN_C, (PIN_Z0 + Z_PIN_PLANE) / 2) * bd.Cylinder(PIN_R, Z_PIN_PLANE - PIN_Z0)
    cut, add = [old_stop, pin], [bd.import_brep(str(HERE / "stop_block.brep")).solids()[0], corner]
    return cut + [c.mirror(bd.Plane.YZ) for c in cut], add + [a.mirror(bd.Plane.YZ) for a in add]


def tile_of(s):
    c = s.center()
    return sum(c.X > x for x in TX[1:-1]), sum(c.Y > y for y in TY[1:-1])


def split(shape, faces):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Splitter
    from OCP.collections import List_TopoDS_Shape
    args, tools = List_TopoDS_Shape(), List_TopoDS_Shape()
    args.Append(shape.wrapped)
    for f in faces:
        tools.Append(f.wrapped)
    sp = BRepAlgoAPI_Splitter()
    sp.SetNonDestructive(True)
    sp.SetArguments(args)
    sp.SetTools(tools)
    sp.Build()
    return bd.Shape.cast(sp.Shape()).solids()


SEAMS = [bd.Face.make_rect(130, 40, bd.Plane(origin=(x, 0, 21), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) for x in TX[1:-1]] + \
        [bd.Face.make_rect(110, 40, bd.Plane(origin=(0, y, 21), x_dir=(1, 0, 0), z_dir=(0, 1, 0))) for y in TY[1:-1]]


def by_tile(objs):
    out = {}
    for o in objs:
        ps = split(o, SEAMS)
        assert abs(sum(p.volume for p in ps) - o.volume) < 1e-3 * max(1, o.volume)
        for p in ps:
            out.setdefault(tile_of(p), []).append(p)
    return out


def halves(h, p):
    eb, ef = np.array(p["eb"]), np.array(p["ef"])
    a = (ef - eb) / np.linalg.norm(ef - eb)
    m = (eb + ef) / 2
    ps = split(h, [bd.Face.make_rect(20, 30, bd.Plane(origin=(*m, 16), x_dir=(-a[1], a[0], 0), z_dir=(*a, 0)))])
    side = lambda q: (np.array([q.center().X, q.center().Y]) - m) @ a
    btn, frame = [q for q in ps if side(q) < 0], [q for q in ps if side(q) > 0]
    assert len(btn) == 1 and frame
    return btn[0], frame


def build(dst):
    sh = source_shell()
    fr, btns = sh[0], sh[1:]
    side_up = [b for b in btns if b.bounding_box().max.Y > 30 and abs(b.center().X) > 20]
    iR, iL = (btns.index(b) for b in sorted(side_up, key=lambda b: -b.center().X))
    r = bop("cut", unify(btns[iR]), [bar_tool(btns[iR])]).solids()
    assert len(r) == 1
    btns[iR] = unify(r[0])
    assert btns[iR].is_valid and ss.clean(btns[iR])
    btns[iL] = btns[iR].mirror(bd.Plane.YZ)
    log("side-up cross bar removed")
    cut, add = frame_tools()
    plan = json.loads((HERE / "plan.json").read_text())
    hinges = bd.import_brep(str(HERE / "hinges.brep")).solids()
    on_btn, on_frame = {}, []
    for h, p in zip(hinges, plan):
        hb, hf = halves(h, p)
        on_frame += hf
        on_btn.setdefault(min(range(len(btns)), key=lambda i: (hb.center() - btns[i].center()).length), []).append(hb)
    for i, hs in on_btn.items():
        nb = bop("fuse", btns[i], hs).solids()
        assert len(nb) == 1 and nb[0].is_valid and ss.clean(nb[0]), i
        btns[i] = nb[0]
    log("hinge button halves fused")
    adds, cuts = by_tile(on_frame), by_tile(cut)
    for a in add:
        adds.setdefault(tile_of(a), []).append(a)
    out = {}
    for key, pieces in sorted(ss.tiles(fr).items()):
        t = bd.Compound(pieces)
        try:
            if key in cuts:
                t = bop("cut", t, cuts[key])
            if key in adds:
                t = bop("fuse", t, adds[key])
            ok = all(s.is_valid for s in t.solids()) and ss.clean(t)
        except Exception as e:
            log("tile", key, e)
            ok = False
        log("tile", key, "ok", ok)
        out[key] = t if ok else None
    for (i, j), t in list(out.items()):
        if t is None:
            m = (len(TX) - 2 - i, j)
            assert out[m] is not None and ss.symmetric(TX[i], TX[i + 1], TY[j], TY[j + 1]), (i, j)
            out[(i, j)] = out[m].mirror(bd.Plane.YZ)
            log("tile", (i, j), "uses the mirror of", m)
    sol = ss.glue(list(out.values()) + btns).solids()
    log("glued", [round(s.volume, 3) for s in sol])
    main = max(sol, key=lambda s: s.volume)
    assert all(s.volume < 0.2 for s in sol if s is not main)
    from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
    from OCP.IFSelect import IFSelect_RetDone
    w = STEPControl_Writer()
    w.Transfer(main.wrapped, STEPControl_AsIs)
    assert w.Write(dst) == IFSelect_RetDone
    r = bd.import_step(dst).solids()
    log("written", dst, len(r), "solid(s)", [round(s.volume, 2) for s in r], [s.is_valid for s in r], [len(s.faces()) for s in r])


if __name__ == "__main__":
    build(sys.argv[1])
