"""Rebuild the stock pad-to-rib junction on the ball cup's far side (x ±5.6, y 17.7, z 12.7).

The stock pad (an inclined face inside two r4 discs about Y) meets the rib's fillet groove through
fillet-on-fillet patches that self-intersect. Inside the box K the far-side wall is replaced by the
rib profile united with the pad profile clipped to the discs, less the ball-gap sphere; the pad
edges become sharp.
Surface values are read from shell/top_case.step.
"""
import math
import build123d as bd

PAD_X, PAD_Z, PAD_R = 1.283205, 13.428386, 4.0
PAD_PLANE = (17.714964, 10.922544, 0.160531 / 0.987031)
PAD_FILLET_C = (19.0, 12.675098)
RIB_Y, RIB_FILLET_C = 17.5, (18.5, 12.414078)
FILLET_R = 1.0
LIP_C, LIP_R = (17.903871, 14.1654), 0.85
K_X, K_Y, K_Z = 6.3, (17.3, 18.95), (10.0, 13.5)
BALL_GAP_C, BALL_GAP_R = (0.0, -6.899999, 24.5004), 27.18
Y_BACK, Z_TOP = 16.0, 13.9
FUZZ = 1e-5


def boolean(op, a, b):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
    from OCP.collections import List_TopoDS_Shape
    algo = {"cut": BRepAlgoAPI_Cut, "fuse": BRepAlgoAPI_Fuse, "common": BRepAlgoAPI_Common}[op]()
    args, tools = List_TopoDS_Shape(), List_TopoDS_Shape()
    args.Append(a.wrapped)
    tools.Append(b.wrapped)
    algo.SetArguments(args)
    algo.SetTools(tools)
    algo.SetFuzzyValue(FUZZ)
    algo.SetNonDestructive(True)
    algo.Build()
    return bd.Shape.cast(algo.Shape())


def arc(c, r, a, b):
    t = (math.atan2(a[1] - c[1], a[0] - c[0]) + math.atan2(b[1] - c[1], b[0] - c[0])) / 2
    return ("a", a, (c[0] + r * math.cos(t), c[1] + r * math.sin(t)), b)


def wall(bottom, fillet_c, zb):
    d = math.dist(fillet_c, LIP_C)
    t = tuple(fillet_c[i] + (LIP_C[i] - fillet_c[i]) * FILLET_R / d for i in (0, 1))
    top = (LIP_C[0] + math.sqrt(LIP_R ** 2 - (Z_TOP - LIP_C[1]) ** 2), Z_TOP)
    start = (fillet_c[0] - FILLET_R, fillet_c[1])
    segs = [("l", (Y_BACK, zb), bottom), ("l", bottom, start), arc(fillet_c, FILLET_R, start, t),
            arc(LIP_C, LIP_R, t, top), ("l", top, (Y_BACK, Z_TOP)), ("l", (Y_BACK, Z_TOP), (Y_BACK, zb))]
    with bd.BuildSketch(bd.Plane.YZ) as sk:
        with bd.BuildLine():
            for kind, *p in segs:
                bd.Line(*p) if kind == "l" else bd.ThreePointArc(*p)
        bd.make_face()
    return bd.extrude(sk.sketch, K_X + 1, both=True)


def inside():
    y0, z0, slope = PAD_PLANE
    zb = K_Z[0] - 0.5
    rib = wall((RIB_Y, zb), RIB_FILLET_C, zb)
    pad = wall((y0 + slope * (zb - z0), zb), PAD_FILLET_C, zb)
    discs = [bd.Pos(sx * PAD_X, 18, PAD_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(PAD_R, 6) for sx in (-1, 1)]
    return rib + (pad & (discs[0] + discs[1]))


def box():
    return bd.Pos(0, sum(K_Y) / 2, sum(K_Z) / 2) * bd.Box(2 * K_X, K_Y[1] - K_Y[0], K_Z[1] - K_Z[0])


def rebuild(main, clip=None):
    keep = inside()
    add = (box() & keep) - bd.Pos(*BALL_GAP_C) * bd.Sphere(BALL_GAP_R)
    if clip is not None:
        add = add & clip
        if add is None or not add.solids():
            return main
    out = boolean("cut", main, box())
    out = boolean("fuse", out, add)
    from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
    u = ShapeUpgrade_UnifySameDomain(out.wrapped, True, True, True)
    u.Build()
    out = bd.Shape.cast(u.Shape())
    print(f"rib junction: volume {main.volume:.3f} -> {out.volume:.3f} mm3, {len(out.solids())} solid(s)", flush=True)
    return out.solids()[0] if len(out.solids()) == 1 else out
