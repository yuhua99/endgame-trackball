"""Scroll wheel: the solid M-profile wheel (wheel_base.3mf) with six twisted windows through its web.

Run from the repo root: uv run --project .agents/skills/am wheel/wheel.py
"""
import math
import sys
from pathlib import Path
import am
from am import CrossSection, JoinType

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from assembly import CURVE_SHAFT_R

Z0, Z1 = 6.6, 11.2
R_IN, R_OUT = 3.9, 9.75
N, W, SWEEP, TWIST = 6, 1.6, 50, 25
F = 0.6
FLAT_R, FLAT_T = 5.5, 0.6
CONE_TOP_R = 4.0
C = 0.3
HUB_R, HUB_Z = 3.0, 4.4
SHAFT_R, SHAFT_Z = 2.5, 17.0


def blade():
    n = 40
    pts = []
    for i in range(n + 1):
        t = i / n
        r = R_IN - 0.5 + t * (R_OUT + 1 - R_IN + 0.5)
        a = math.radians(SWEEP * t * t)
        pts.append((r * math.cos(a), r * math.sin(a)))
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        (x0, y0), (x1, y1) = pts[max(i - 1, 0)], pts[min(i + 1, n)]
        L = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / L * W / 2, (x1 - x0) / L * W / 2
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    return CrossSection([right + left[::-1]])


def windows():
    blades = CrossSection.batch_boolean([blade().rotate(360 / N * i) for i in range(N)], am.OpType.Add)
    win = (CrossSection.circle(R_OUT) - blades).offset(-F, JoinType.Round).offset(F, JoinType.Round)
    cut = win.extrude(Z1 - Z0 + 0.02, n_divisions=40, twist_degrees=TWIST).translate([0, 0, Z0 - 0.01])
    hub = CrossSection([[(0, Z0 - 0.02), (FLAT_R, Z0 - 0.02), (FLAT_R, Z0 + FLAT_T), (CONE_TOP_R, Z1), (CONE_TOP_R, Z1 + 0.02), (0, Z1 + 0.02)]]).revolve()
    return cut - hub


def chamfers():
    bottom = CrossSection([[(HUB_R - C - 0.01, HUB_Z - 0.01), (HUB_R + 0.01, HUB_Z - 0.01), (HUB_R + 0.01, HUB_Z + C + 0.01)]])
    top = CrossSection([[(SHAFT_R - C - 0.01, SHAFT_Z + 0.01), (SHAFT_R + 0.01, SHAFT_Z - C - 0.01), (SHAFT_R + 0.01, SHAFT_Z + 0.01)]])
    return bottom.revolve() + top.revolve()


def curve_wheel(wheel):
    r = CURVE_SHAFT_R
    profile = [(r, Z1), (SHAFT_R+.5, Z1), (SHAFT_R+.5, SHAFT_Z+1), (0, SHAFT_Z+1),
               (0, SHAFT_Z), (r-C, SHAFT_Z), (r, SHAFT_Z-C)]
    return wheel - CrossSection([profile]).revolve(360)


if __name__ == "__main__":
    base = am.load("wheel/wheel_base.3mf")["wheel_0"]
    wheel = base - windows() - chamfers()
    for name, part in [("wheel", wheel), ("wheel_curve", curve_wheel(wheel))]:
        assert part.status().name == "NoError" and len(part.decompose()) == 1
        am.export({"wheel_0": part}, f"wheel/{name}.3mf")
