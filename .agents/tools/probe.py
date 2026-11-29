"""Query a STEP file: sections, line intervals, nearby faces, distance, free travel, diff, symmetry.

usage: probe.py STEP [QUERY ...] [--box x0,x1,y0,y1,z0,z1] [--mirror]

queries (quote each one):
  'sec z=8.5'                 section outline (also x= / y=): ordered edges, arcs with centre and radius
  'line x=37.4 z=8.5'         solid intervals along the free axis
  'faces 40,-22,7 r=3'        faces within r: type, area, bbox, plane normal / cylinder axis and radius
  'dist OTHER.step'           min distance and overlap per child of OTHER
  'travel PART.step dir=+z'   free travel of PART (a+b.step joins parts) until it overlaps STEP; max=3
  'diff OLD.step'             solids added / removed versus OLD
  'sym'                       faces that differ between STEP and its mirror about X=0 (use --box on the +X side)
--box crops STEP (and OTHER/PART/OLD) before every query. --mirror reruns each query on the -X side
mirrored onto +X, so the same coordinates describe both sides.
"""
import sys
import time
from collections import Counter
import build123d as bd
from OCP.BRepAdaptor import BRepAdaptor_Surface, BRepAdaptor_Curve
from OCP.BRepTools import BRepTools_WireExplorer
from OCP.TopAbs import TopAbs_REVERSED
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder, GeomAbs_Cone, GeomAbs_Torus, GeomAbs_Line, GeomAbs_Circle

T0 = time.time()
AX = {"x": 0, "y": 1, "z": 2}


def r2(v):
    return round(v, 3)


def box(b):
    x0, x1, y0, y1, z0, z1 = b
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * bd.Box(x1 - x0, y1 - y0, z1 - z0)


def load(path, crop, mirror):
    s = bd.import_step(path)
    if mirror:
        s = s.mirror(bd.Plane.YZ)
    return s & crop if crop is not None else s


def kv(args):
    return {k: v for k, v in (a.split("=", 1) for a in args if "=" in a)}


def bbox(s):
    b = s.bounding_box()
    return f"x{r2(b.min.X)}..{r2(b.max.X)} y{r2(b.min.Y)}..{r2(b.max.Y)} z{r2(b.min.Z)}..{r2(b.max.Z)}"


def cut(a, b):
    op = BRepAlgoAPI_Cut()
    op.SetFuzzyValue(1e-4)
    return a._bool_op([a], [b], op)


def solids(s):
    return [q for q in (s.solids() if s else []) if abs(q.volume) > 1e-4]


def q_sec(s, args, ctx):
    (a, v), = kv(args).items()
    v = float(v)
    pl = {"x": bd.Plane.YZ, "y": bd.Plane.XZ, "z": bd.Plane.XY}[a].offset(v if a != "y" else -v)
    keep = [i for i in range(3) if i != AX[a]]
    p2 = lambda p: "(" + ",".join(str(r2(p[i])) for i in keep) + ")"
    sec = s & pl
    for f in (sec.faces() if sec else []):
        print(f"  face area {r2(f.area)} holes {len(f.inner_wires())}")
        ex = BRepTools_WireExplorer(f.outer_wire().wrapped)
        while ex.More():
            c = BRepAdaptor_Curve(ex.Current())
            p0, p1 = c.Value(c.FirstParameter()), c.Value(c.LastParameter())
            P0, P1 = (p0.X(), p0.Y(), p0.Z()), (p1.X(), p1.Y(), p1.Z())
            if ex.Current().Orientation() == TopAbs_REVERSED:
                P0, P1 = P1, P0
            if c.GetType() == GeomAbs_Circle:
                ci = c.Circle().Location()
                print(f"    arc {p2(P0)}->{p2(P1)} c{p2((ci.X(), ci.Y(), ci.Z()))} r{r2(c.Circle().Radius())}")
            elif c.GetType() == GeomAbs_Line:
                print(f"    line {p2(P0)}->{p2(P1)}")
            else:
                print(f"    curve {p2(P0)}->{p2(P1)}")
            ex.Next()


def q_line(s, args, ctx):
    fixed = {AX[k]: float(v) for k, v in kv(args).items()}
    free = ({0, 1, 2} - set(fixed)).pop()
    b = s.bounding_box()
    lo, hi = (b.min.X, b.min.Y, b.min.Z)[free] - 1, (b.max.X, b.max.Y, b.max.Z)[free] + 1
    lims = [None] * 6
    for i in range(3):
        lims[2 * i:2 * i + 2] = (lo, hi) if i == free else (fixed[i] - 0.005, fixed[i] + 0.005)
    cut = s & box(lims)
    segs = sorted((r2(tuple(q.bounding_box().min)[free]), r2(tuple(q.bounding_box().max)[free])) for q in (cut.solids() if cut else []))
    print(f"  solid along {'xyz'[free]}: {segs}")


def q_faces(s, args, ctx):
    pt = bd.Vector(*map(float, args[0].split(",")))
    rad = float(kv(args).get("r", 2))
    for i, f in enumerate(s.faces()):
        d = f.distance_to(pt)
        if d > rad:
            continue
        a = BRepAdaptor_Surface(f.wrapped)
        t, extra = a.GetType(), ""
        if t == GeomAbs_Plane:
            n = f.normal_at()
            extra = f"plane n({r2(n.X)},{r2(n.Y)},{r2(n.Z)})"
        elif t in (GeomAbs_Cylinder, GeomAbs_Cone):
            g = a.Cylinder() if t == GeomAbs_Cylinder else a.Cone()
            l, dv = g.Axis().Location(), g.Axis().Direction()
            rr = g.Radius() if t == GeomAbs_Cylinder else g.RefRadius()
            extra = f"{'cyl' if t == GeomAbs_Cylinder else 'cone'} r{r2(rr)} at({r2(l.X())},{r2(l.Y())},{r2(l.Z())}) dir({r2(dv.X())},{r2(dv.Y())},{r2(dv.Z())})"
        elif t == GeomAbs_Torus:
            g = a.Torus(); l = g.Location()
            extra = f"torus R{r2(g.MajorRadius())} r{r2(g.MinorRadius())} at({r2(l.X())},{r2(l.Y())},{r2(l.Z())})"
        else:
            extra = f.geom_type.name.lower()
        print(f"  #{i} d{r2(d)} area {r2(f.area)} {bbox(f)} {extra}")


def parts_of(path, ctx):
    whole = bd.import_step(path)
    if ctx["mirror"]:
        whole = whole.mirror(bd.Plane.YZ)
    return [(c.label or "part", c) for c in whole.children] or [("part", whole)]


def q_dist(s, args, ctx):
    for path in args:
        for lab, p in parts_of(path, ctx):
            h = s & p
            hs = solids(h)
            ov = sum(abs(q.volume) for q in hs)
            print(f"  {lab}: dist {r2(s.distance_to(p))} overlap {round(ov, 4)}" + (f" at {bbox(bd.Compound(children=[bd.Pos(0, 0, 0) * q for q in hs]))}" if hs else ""))


def q_travel(s, args, ctx):
    o = kv(args)
    d = o.get("dir", "+z")
    sign, axis = (-1 if d[0] == "-" else 1), AX[d[-1]]
    vec = [0, 0, 0]
    vec[axis] = sign
    parts = []
    for path in args[0].split("+"):
        parts += [p for _, p in parts_of(path, ctx)]
    part = bd.Compound(children=[bd.Pos(0, 0, 0) * p for p in parts])
    mv = lambda t: bd.Pos(*(t * c for c in vec)) * part
    hit = lambda t: sum(abs(q.volume) for q in solids(s & mv(t))) > 1e-3
    lo, hi = 0.0, float(o.get("max", 3))
    if hit(lo):
        print("  already overlapping at 0")
        return
    if not hit(hi):
        print(f"  no contact within {hi}")
        return
    while hi - lo > 0.01:
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if hit(mid) else (mid, hi)
    hs = solids(s & mv(hi))
    print(f"  free travel {d}: {r2(lo)}, first contact at {bbox(bd.Compound(children=[bd.Pos(0, 0, 0) * q for q in hs]))}")


def q_diff(s, args, ctx):
    old = load(args[0], ctx["crop"], ctx["mirror"])
    for name, x in (("added", cut(s, old)), ("removed", cut(old, s))):
        qs = solids(x)
        print(f"  {name} {round(sum(abs(q.volume) for q in qs), 4)}")
        for q in qs:
            print(f"    vol {round(abs(q.volume), 4)} {bbox(q)}")


def q_sym(s, args, ctx):
    m = bd.import_step(ctx["path"]).mirror(bd.Plane.YZ)
    m = m & ctx["crop"] if ctx["crop"] is not None else m
    key = lambda f: (f.geom_type.name, round(f.area, 2)) + tuple(round(v, 2) for v in (*f.bounding_box().min, *f.bounding_box().max))
    a, b = Counter(key(f) for f in s.faces()), Counter(key(f) for f in m.faces())
    for name, x in (("+X only", a - b), ("-X only (mirrored)", b - a)):
        print(f"  {name}: {sum(x.values())} faces")
        for k in sorted(x)[:15]:
            print(f"    {k[0].lower()} area {k[1]} x{k[2]}..{k[5]} y{k[3]}..{k[6]} z{k[4]}..{k[7]}")


Q = {"sec": q_sec, "line": q_line, "faces": q_faces, "dist": q_dist, "travel": q_travel, "diff": q_diff, "sym": q_sym}


def main():
    argv = sys.argv[1:]
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return
    crop, mirror, queries = None, False, []
    path = argv.pop(0)
    while argv:
        a = argv.pop(0)
        if a == "--box":
            crop = box(list(map(float, argv.pop(0).split(","))))
        elif a == "--mirror":
            mirror = True
        else:
            queries.append(a.split())
    for side in ([False, True] if mirror else [False]):
        ctx = {"crop": crop, "mirror": side, "path": path}
        s = load(path, crop, side)
        print(f"== {path.split('/')[-1]}{' [-X side, mirrored]' if side else ''} ({time.time() - T0:.1f}s)", flush=True)
        for q in queries:
            if side and q[0] == "sym":
                continue
            print(f"> {' '.join(q)}", flush=True)
            Q[q[0]](s, q[1:], ctx)


main()
