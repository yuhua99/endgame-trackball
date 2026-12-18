"""Rexroth KU-B8-OFK ball transfer unit (spec.md) in the clean bottom's three cups, and the ball the units carry.

The flange underside, the unit's mounting face, sits on the cup rim at BTU_RIM along the cup axis.
uv run --project .agents/skills/am btu/ku_b8.py writes btu/ku_b8.3mf: one unit, mounting face at z 0, the ball up +z.
"""
import sys
from pathlib import Path

import am
import numpy as np
from am import CrossSection as Section, Manifold

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / d) for d in ("shell", "tools")]
from bottom_clean import BALL_Y, BALL_Z, BTU_ANGLES, BTU_RIM, BTU_TILT, on_btu_axis

DW, D, D1 = 7.938, 12.6, 17.0
H_BALL, H, A, B = 4.8, 11.2, 1.9, 3.2
LIP = (4.4, 3.5)  # cover lip radius at the flange top and at its own top, scaled from the catalogue drawing
CENTRE = H_BALL - DW/2


def unit():
    body = Section([[(0, H_BALL-H), (D/2, H_BALL-H), (D/2, 0), (D1/2, 0), (D1/2, A), (LIP[0], A), (LIP[1], B),
                     (0, B)]]).revolve(360)
    return body + Manifold.sphere(DW/2).translate([0, 0, CENTRE])


def placed():
    """The three units in their cups."""
    return [on_btu_axis(unit().translate([0, 0, -BTU_RIM]), a) for a in BTU_ANGLES]


def ball_centre(diameter):
    """Centre of a ball of this diameter on the three load balls; the cup axes meet on the vertical through it."""
    t = np.radians(BTU_TILT)
    depth = BTU_RIM - CENTRE
    reach = depth*np.sin(t)
    return np.array([0, BALL_Y, BALL_Z - depth*np.cos(t) + np.sqrt(((diameter+DW)/2)**2 - reach**2)])


if __name__ == "__main__":
    part = unit()
    assert part.status().name == "NoError" and len(part.decompose()) == 1
    am.export({"ku_b8": part}, Path(__file__).with_suffix(".3mf"))
