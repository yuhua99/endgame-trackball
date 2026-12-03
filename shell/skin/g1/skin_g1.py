import math
import numpy as np
import build123d as bd
from cad import model

BALL = (0.0, -6.9)
RING_R, RING_Z = 28.0, 24.2
SLOPE, CURV = 0.25, 0.004
LIFT_DEG, LIFT_SOFT = 1.0, 8.0
LIFT_FADE = (3.0, 12.0)
FRAME_Z, FRAME_BLEND = 20.9, 12.0
EDGE_R = 4.0
LIP_BEZIER = [(26.677938, 19.3004), (26.963257, 20.76419), (27.429534, 22.227981), (27.854034, 23.691771)]
LIP_ROUND = 0.3
Z_BOTTOM, Z_TOP = 10.0, 32.0

FRONT_Y, BACK_Y, SIDE_X = 48.25, -53.6, 45.15
FRONT_R, FRONT_C = 15.0, (30.15, 33.25)
BACK_R, BACK_C = 20.0, (25.15, -33.6)

DOMAIN = (-48.0, 48.0, -57.0, 51.0)
POLES = (23, 26)
FIT_STEP, FIT_MARGIN, FIT_R_MIN, FIT_SMOOTH = 1.0, 1.0, 20.0, 1e-3
CHECK_STEP, MAX_ERR = 0.25, 0.05


def outline():
    m = math.sqrt(0.5)
    fx, fy = FRONT_C
    bx, by = BACK_C
    with bd.BuildSketch() as sk:
        with bd.BuildLine():
            bd.Line((-fx, FRONT_Y), (fx, FRONT_Y))
            bd.ThreePointArc((fx, FRONT_Y), (fx + FRONT_R * m, fy + FRONT_R * m), (SIDE_X, fy))
            bd.Line((SIDE_X, fy), (SIDE_X, by))
            bd.ThreePointArc((SIDE_X, by), (bx + BACK_R * m, by - BACK_R * m), (bx, BACK_Y))
            bd.Line((bx, BACK_Y), (-bx, BACK_Y))
            bd.ThreePointArc((-bx, BACK_Y), (-bx - BACK_R * m, by - BACK_R * m), (-SIDE_X, by))
            bd.Line((-SIDE_X, by), (-SIDE_X, fy))
            bd.ThreePointArc((-SIDE_X, fy), (-fx - FRONT_R * m, fy + FRONT_R * m), (-fx, FRONT_Y))
        bd.make_face()
    return sk.sketch


def dist_in(x, y):
    ax = np.abs(x)
    d = np.minimum.reduce([SIDE_X - ax, FRONT_Y - y, y - BACK_Y])
    fc = (ax > FRONT_C[0]) & (y > FRONT_C[1])
    d = np.where(fc, FRONT_R - np.hypot(ax - FRONT_C[0], y - FRONT_C[1]), d)
    bc = (ax > BACK_C[0]) & (y < BACK_C[1])
    return np.where(bc, BACK_R - np.hypot(ax - BACK_C[0], y - BACK_C[1]), d)


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def skin_z(x, y):
    # Outer branch only: inside RING_R the skin lies in the ball opening, whose lip is drawn separately.
    dr = np.hypot(x - BALL[0], y - BALL[1]) - RING_R
    ring = RING_Z - SLOPE * dr + CURV * dr * dr
    d = dist_in(x, y)
    lift = math.tan(math.radians(LIFT_DEG)) * LIFT_SOFT * np.log1p(np.exp((y - BALL[1]) / LIFT_SOFT))
    lift *= smoothstep((d - LIFT_FADE[0]) / (LIFT_FADE[1] - LIFT_FADE[0]))
    return FRAME_Z + (ring + lift - FRAME_Z) * smoothstep(d / FRAME_BLEND)


def basis(t, n, lo, hi, p=3):
    k = np.concatenate([[lo] * p, np.linspace(lo, hi, n - p + 1), [hi] * p])
    t = np.clip(t, lo, hi - 1e-9)
    B = np.stack([((k[i] <= t) & (t < k[i + 1])).astype(float) for i in range(len(k) - 1)], 1)
    for q in range(1, p + 1):
        B = np.stack([
            ((t - k[i]) / (k[i + q] - k[i]) * B[:, i] if k[i + q] > k[i] else 0 * t)
            + ((k[i + q + 1] - t) / (k[i + q + 1] - k[i + 1]) * B[:, i + 1] if k[i + q + 1] > k[i + 1] else 0 * t)
            for i in range(len(k) - 1 - q)], 1)
    return B, k


def bases(x, y, poles=POLES):
    (nu, nv), (xl, xh, yl, yh) = poles, DOMAIN
    return basis(x, nu, xl, xh), basis(y, nv, yl, yh)


def grid(step):
    xl, xh, yl, yh = DOMAIN
    gx, gy = np.meshgrid(np.arange(xl, xh + 1e-6, step), np.arange(yl, yh + 1e-6, step))
    return gx.ravel(), gy.ravel()


def smoothing_rows(poles=POLES):
    nu, nv = poles
    idx = np.arange(nu * nv).reshape(nu, nv)
    rows = []
    for a, b, c in [(idx[:, :-2], idx[:, 1:-1], idx[:, 2:]), (idx[:-2], idx[1:-1], idx[2:])]:
        for i, j, k in zip(a.ravel(), b.ravel(), c.ravel()):
            r = np.zeros(nu * nv)
            r[[i, j, k]] = 1, -2, 1
            rows.append(r)
    return np.array(rows)


def fit():
    x, y = grid(FIT_STEP)
    use = (dist_in(x, y) >= -FIT_MARGIN) & (np.hypot(x - BALL[0], y - BALL[1]) >= FIT_R_MIN)
    (Bu, ku), (Bv, kv) = bases(x[use], y[use])
    A = np.einsum("ri,rj->rij", Bu, Bv).reshape(len(Bu), -1)
    D = smoothing_rows()
    c = np.linalg.lstsq(np.vstack([A, FIT_SMOOTH * D]), np.concatenate([skin_z(x[use], y[use]), np.zeros(len(D))]), rcond=None)[0]
    x, y = grid(CHECK_STEP)
    keep = (dist_in(x, y) >= 0) & (np.hypot(x - BALL[0], y - BALL[1]) >= RING_R)
    (Bu, _), (Bv, _) = bases(x[keep], y[keep])
    err = np.abs(np.einsum("ri,ij,rj->r", Bu, c.reshape(POLES), Bv) - skin_z(x[keep], y[keep]))
    print(f"G1 fit {POLES[0]}x{POLES[1]} poles: max err {err.max():.3f} mm, rms {np.sqrt(np.mean(err ** 2)):.4f} mm", flush=True)
    assert err.max() < MAX_ERR, err.max()
    return c.reshape(POLES), ku, kv


def bspline_face(c, ku, kv):
    from OCP.Geom import Geom_BSplineSurface
    from OCP.collections import Array2_gp_Pnt, Array1_double, Array1_int
    from OCP.gp import gp_Pnt
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
    nu, nv = c.shape
    gu = [sum(ku[i + 1:i + 4]) / 3 for i in range(nu)]
    gv = [sum(kv[j + 1:j + 4]) / 3 for j in range(nv)]
    P = Array2_gp_Pnt(1, nu, 1, nv)
    for i in range(nu):
        for j in range(nv):
            P.SetValue(i + 1, j + 1, gp_Pnt(gu[i], gv[j], float(c[i, j])))

    def knots(k):
        u, m = np.unique(k, return_counts=True)
        K, M = Array1_double(1, len(u)), Array1_int(1, len(u))
        for n in range(len(u)):
            K.SetValue(n + 1, float(u[n]))
            M.SetValue(n + 1, int(m[n]))
        return K, M

    (Ku, Mu), (Kv, Mv) = knots(ku), knots(kv)
    return bd.Face(BRepBuilderAPI_MakeFace(Geom_BSplineSurface(P, Ku, Kv, Mu, Mv, 3, 3), 1e-7).Face())


def skin_face():
    from OCP.BRep import BRep_Tool
    from OCP.gp import gp_Pnt
    face = bspline_face(*fit())
    surf = BRep_Tool.Surface_s(face.wrapped)
    xs, ys = np.meshgrid(np.linspace(-40, 40, 9), np.linspace(-50, 45, 9))
    gap = max(surf.Value(float(u), float(v)).Distance(gp_Pnt(float(u), float(v), float(skin_z(np.array(u), np.array(v)))))
              for u, v in zip(xs.ravel(), ys.ravel()) if dist_in(np.array(u), np.array(v)) >= 0 and math.hypot(u - BALL[0], v - BALL[1]) >= RING_R)
    assert gap < MAX_ERR, gap
    return face


def ball_opening():
    (r0, z0), (r2, z2), (r3, z3) = LIP_BEZIER[0], LIP_BEZIER[2], LIP_BEZIER[3]
    rt = r3 + (r3 - r2) / (z3 - z2) * (Z_TOP - z3)
    p = lambda r, z: (BALL[0] + r, BALL[1], z)
    wire = bd.Wire([bd.Bezier(*[p(r, z) for r, z in LIP_BEZIER]), bd.Line(p(r3, z3), p(rt, Z_TOP)), bd.Line(p(rt, Z_TOP), p(0, Z_TOP)),
                    bd.Line(p(0, Z_TOP), p(0, z0)), bd.Line(p(0, z0), p(r0, z0))])
    return bd.revolve(bd.Face(wire), bd.Axis((BALL[0], BALL[1], 0), (0, 0, 1)))


def envelope():
    prism = bd.extrude(outline().moved(bd.Location((0, 0, Z_BOTTOM))), Z_TOP - Z_BOTTOM)
    face = skin_face()
    parts = prism.split(face, keep=bd.Keep.BOTH)
    env = min((s for p in parts for s in p.solids()), key=lambda s: s.center().Z)
    top = max((f for f in env.faces() if f.geom_type == bd.GeomType.BSPLINE), key=lambda f: f.area)
    env = env.fillet(EDGE_R, top.edges()) - ball_opening()
    lip_top = [e for e in env.edges() if e.bounding_box().min.Z > LIP_BEZIER[-1][1] + 0.1 and e.bounding_box().size.X > 2 * LIP_BEZIER[0][0]]
    assert len(lip_top) == 1, len(lip_top)
    return env.fillet(LIP_ROUND, lip_top)


@model
def skin_g1():
    env = envelope()
    env.label, env.color = "skin_g1", "#00897b"
    return env


if __name__ == "__main__":
    skin_g1()
