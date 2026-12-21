"""Our layout of the parts we reuse (ref/): the KU-B8 units in the bottom's three cups, the ball they carry, and the
sensor boards aimed at the ball.

The cups' axes, tilted BTU_TILT at the azimuths BTU_ANGLES, meet at (0, BALL_Y, BALL_Z); the flange underside, the
unit's mounting face, sits on the cup rim at BTU_RIM along the cup axis.
Sensors (user): each board's optical axis runs through the centre of an AIM mm ball resting on the KU-B8 units, its
optical centre on the lens plane LENS_PLANE from that ball; the axes TILT from the ball's south pole, the boards
SPREAD apart about the rear unit's azimuth, mirrored about the yz plane, each board's KiCad y = 0 end toward the rear unit.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ref"))
from rexroth import CENTRE, DW, unit
from sensor_board import LENS_PLANE, centre

BALL_Y, BALL_Z = -6.9, 27.1
BTU_TILT = 50
BTU_FRONT = 450/11
BTU_ANGLES = (BTU_FRONT, 180-BTU_FRONT, -90)
BTU_RIM = 31.04
TILT, SPREAD, AIM = 46, 105, 53.5


def on_btu_axis(part, angle):
    return part.rotate([0, -BTU_TILT, angle]).translate([0, BALL_Y, BALL_Z])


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


def pose(name, side):
    """3 x 4 matrix from the board's local coordinates (KiCad x, y; z minus the height) to the world."""
    sign = -1 if side == "L" else 1
    phi, tilt = np.radians(BTU_ANGLES[2] + sign*SPREAD/2), np.radians(TILT)
    out = np.array([np.sin(tilt)*np.cos(phi), np.sin(tilt)*np.sin(phi), -np.cos(tilt)])
    ey = sign*np.array([-np.sin(phi), np.cos(phi), 0])
    rot = np.c_[np.cross(ey, -out), ey, -out]
    return np.c_[rot, ball_centre(AIM) + out*AIM/2 - rot @ np.r_[centre(name), 0]]


def optical(name):
    """{side: (optical centre on the lens reference plane, unit optical axis toward the ball)}; the centre from PixArt's PCB drawing."""
    out = {}
    for s in "LR":
        world = pose(name, s)
        out[s] = world @ np.r_[centre(name), -LENS_PLANE, 1], world[:, 2]
    return out
