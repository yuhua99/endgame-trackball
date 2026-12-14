"""Build the bottom shell with uv run --project .agents/skills/am shell/bottom_clean.py."""
from pathlib import Path

import am
import numpy as np
from am import CrossSection as Section, Manifold

from top_blank import AX, AY, HALF, REAR_R, SPLIT, WALL, cylinder, outline, pair, rect

FLOOR = -.2
BASE = FLOOR - 2.2
BOTTOM_ROUND = 1.2
SPLIT_BEVEL = .6
FIT = .205
LIP = .8
LIP_HEIGHT = 1.5
WALL_THICKNESS = WALL + FIT + LIP

FRONT_SCREW = (38.75, 39.8)
REAR_SCREW = (16.91, -48.9)
FRONT_SEAT_R = 3.2
REAR_POST_R = 3.5
WINDOW_Z = 2.9
WINDOW_RUN = 5.9552
WINDOW_ROUND = 1.5
WINDOW_BEVEL = .4
WHEEL_CLEAR = 13.7


def skin():
    levels = [(BOTTOM_ROUND*(1-np.sin(a)), BASE+BOTTOM_ROUND*(1-np.cos(a)))
              for a in np.linspace(0, np.pi/2, 25)]
    levels.extend([(0, SPLIT-SPLIT_BEVEL), (SPLIT_BEVEL, SPLIT)])
    rings = []
    for inset, z in levels:
        edge = outline(inset).to_polygons()[0]
        rings.append(np.c_[edge, np.full(len(edge), z)])
    return Manifold.hull_points(np.vstack(rings))


def seats(center, radius):
    x, y = center
    circle = Section.circle(radius, 180)
    return circle.translate([x, y]) + circle.translate([-x, y])


def wall_profiles():
    rim = outline(WALL+FIT) - seats(FRONT_SCREW, FRONT_SEAT_R+FIT)
    rim = rim.offset(-1.5).offset(1.5)
    inside = rim.offset(-LIP)
    cavity = inside - seats(REAR_SCREW, REAR_POST_R)
    cavity = cavity.offset(-.8).offset(.8)

    front = rect(-HALF, AY+9.85, 2*HALF, 2*HALF)
    rear = AY-REAR_R
    half_run = REAR_SCREW[0]-REAR_POST_R
    back = rect(-half_run, rear, 2*half_run, WALL_THICKNESS+1)
    lip = (rim - inside) ^ (front + back)
    end_round = LIP/2-.01
    return cavity, lip.offset(-end_round).offset(end_round)


def screw_holes():
    shoulder = SPLIT-2
    counterbores = seats(FRONT_SCREW, 2.2) + seats(REAR_SCREW, 2.2)
    through = seats(FRONT_SCREW, 1.15) + seats(REAR_SCREW, 1.15)
    return (counterbores.extrude(shoulder-BASE+.01).translate([0, 0, BASE-.01])
            + through.extrude(SPLIT-shoulder+.01).translate([0, 0, shoulder]))


def wheel_window():
    r, c = WINDOW_ROUND, WINDOW_BEVEL
    profile = rect(-r, WINDOW_Z+r, WINDOW_RUN, SPLIT-WINDOW_Z).offset(r)
    layers = []
    for depth in (-.1, c):
        edge = profile.offset(c-depth).to_polygons()[0]
        layers.append(np.c_[np.full(len(edge), REAR_R-depth), edge])
    chamfer = Manifold.hull_points(np.vstack(layers))
    side = profile.extrude(WALL_THICKNESS+1).rotate([90, 0, 90])
    side = side.translate([REAR_R-WALL_THICKNESS-1, 0, 0]) + chamfer
    corner = Section([[(0, WINDOW_Z), (REAR_R-c, WINDOW_Z),
                       (REAR_R+1, WINDOW_Z-c-1), (REAR_R+1, SPLIT+1),
                       (0, SPLIT+1)]]).revolve(circular_segments=360, revolve_degrees=90)
    slot = side + side.mirror([1, 1, 0]) + corner.rotate([0, 0, -90])
    clearance = cylinder(0, 0, WHEEL_CLEAR, WINDOW_Z, SPLIT+1)
    return (slot + clearance).translate([AX, AY, 0])


def shell():
    cavity, lip = wall_profiles()
    inside = cavity.extrude(SPLIT-FLOOR+.01).translate([0, 0, FLOOR])
    tongue = lip.extrude(LIP_HEIGHT).translate([0, 0, SPLIT])
    return (skin() - inside + tongue) - screw_holes() - pair(wheel_window())


if __name__ == "__main__":
    case = shell()
    assert case.status().name == "NoError" and len(case.decompose()) == 1
    am.export({"bottom_clean": case}, Path(__file__).with_suffix(".3mf"))
