"""Rexroth KU-B8-OFK ball transfer unit (spec.md) in the bottom's three cups, and the ball the units carry.

The cups' axes, tilted BTU_TILT at the azimuths BTU_ANGLES, meet at (0, BALL_Y, BALL_Z); the flange underside, the
unit's mounting face, sits on the cup rim at BTU_RIM along the cup axis.
uv run --project .agents/skills/am btu/ku_b8.py writes btu/ku_b8.3mf: one unit, mounting face at z 0, the ball up +z.
"""
from pathlib import Path

import am
import numpy as np
from am import CrossSection as Section, Manifold

BALL_Y, BALL_Z = -6.9, 27.1
BTU_TILT = 50
BTU_FRONT = 450/11
BTU_ANGLES = (BTU_FRONT, 180-BTU_FRONT, -90)
BTU_RIM = 31.04
DW, D, D1 = 7.938, 12.6, 17.0
H_BALL, H, A, B = 4.8, 11.2, 1.9, 3.2
LIP = (4.4, 3.5)  # cover lip radius at the flange top and at its own top, scaled from the catalogue drawing
CENTRE = H_BALL - DW/2


def on_btu_axis(part, angle):
    return part.rotate([0, -BTU_TILT, angle]).translate([0, BALL_Y, BALL_Z])


def unit():
    body = Section([[(0, H_BALL-H), (D/2, H_BALL-H), (D/2, 0), (D1/2, 0), (D1/2, A), (LIP[0], A), (LIP[1], B),
                     (0, B)]]).revolve(360)
    return body + Manifold.sphere(DW/2).translate([0, 0, CENTRE])


def placed():
    """The three units in their cups."""
    return [on_btu_axis(unit().translate([0, 0, -BTU_RIM]), a) for a in BTU_ANGLES]


def load_ball(angle):
    """Centre of the load ball of the unit at this azimuth."""
    t, a, depth = np.radians(BTU_TILT), np.radians(angle), BTU_RIM - CENTRE
    return np.array([0, BALL_Y, BALL_Z]) + depth*np.array([np.sin(t)*np.cos(a), np.sin(t)*np.sin(a), -np.cos(t)])


def ball_centre(diameter):
    """Centre of a ball of this diameter on the three load balls; the cup axes meet on the vertical through it."""
    p = load_ball(BTU_ANGLES[0])
    reach = np.hypot(p[0], p[1] - BALL_Y)
    return np.array([0, BALL_Y, p[2] + np.sqrt(((diameter+DW)/2)**2 - reach**2)])


if __name__ == "__main__":
    part = unit()
    assert part.status().name == "NoError" and len(part.decompose()) == 1
    am.export({"ku_b8": part}, Path(__file__).with_suffix(".3mf"))
