"""Parametric bottom shell. Run with uv run --project .agents/skills/am shell/bottom_clean.py."""
from pathlib import Path

import am
import numpy as np
from am import CrossSection as Section, Manifold

from top_blank import AX, AY, HALF, REAR_R, SPLIT, WALL, cylinder, outline, pair, rect

FLOOR = -.2
BASE = FLOOR - 2.2
EDGE_R = 1.2
BEVEL = .6
FRONT_SCREW = (38.75, 39.8)
REAR_SCREW = (16.91, -48.9)
POST_R = 3.5
LIP = .8
FIT = .205
SIDE_WALL = WALL + FIT + LIP
WINDOW_Z = 2.9
WHEEL_CLEAR = 13.7


def screw_hole(x, y):
    shoulder = SPLIT-2
    return (cylinder(x, y, 2.2, BASE-.01, shoulder)
            + cylinder(x, y, 1.15, shoulder, SPLIT+.01))


def front_joint():
    x, y = FRONT_SCREW
    keep = outline(WALL+FIT)
    for side in (-1, 1):
        keep -= Section.circle(3.4).translate([side*x, y])
    keep = keep.offset(-1.5).offset(1.5)
    inside = keep.offset(-LIP)
    span = rect(-HALF, AY+9.85, 2*HALF, 100)
    tongue = (keep - inside) ^ span
    return inside, tongue


def rear_joint():
    x, y = REAR_SCREW
    radius = POST_R+FIT+LIP/2

    def arc(start, end):
        angles = np.radians(np.linspace(start, end, int(end-start)+1))
        points = np.column_stack([np.cos(angles), np.sin(angles)])
        outside = (radius+LIP/2)*points
        band = np.vstack([outside, (radius-LIP/2)*points[::-1]])
        curve = Section([band])
        for point in (points[0], points[-1]):
            curve += Section.circle(LIP/2).translate(radius*point)
        return curve.translate([x, y])

    inner = arc(78, 214)
    outer = arc(-42, -19)
    base = Section.batch_hull([Section.circle(POST_R).translate([x, y]), inner, outer])
    tongue = inner + outer + rect(0, y-2.25-LIP/2, x-3.4, LIP)
    tongue += rect(x+3.05, y-2.74-LIP/2, 2.3, LIP)
    tongue += Section.circle(LIP/2).translate([x+5.35, y-2.74])
    return base + base.mirror([1, 0]), tongue + tongue.mirror([1, 0])


def wheel_window():
    end, radius, bevel = 5.9552, 1.5, .4
    profile = rect(-1, WINDOW_Z+radius, end+1-radius, SPLIT-WINDOW_Z).offset(radius)
    layers = [profile.extrude(.001).translate([0, 0, bevel-.001]),
              profile.offset(bevel+.1).extrude(.001).translate([0, 0, -.101])]
    side = profile.extrude(SIDE_WALL+1) + Manifold.batch_hull(layers)
    side = side.rotate([90, 0, 90]).mirror([1, 0, 0]).translate([REAR_R, 0, 0])
    corner = Section([[(0, WINDOW_Z), (REAR_R-bevel, WINDOW_Z),
                       (REAR_R+1, WINDOW_Z-bevel-1), (REAR_R+1, SPLIT+1),
                       (0, SPLIT+1)]]).revolve(circular_segments=360, revolve_degrees=90).rotate([0, 0, -90])
    clearance = cylinder(0, 0, WHEEL_CLEAR, WINDOW_Z, SPLIT+1)
    return (corner + side + side.mirror([1, 1, 0]) + clearance).translate([AX, AY, 0])


def shell():
    levels = [(EDGE_R*(1-np.sin(a)), BASE+EDGE_R*(1-np.cos(a)))
              for a in np.linspace(0, np.pi/2, 25)]
    levels.extend([(0, SPLIT-BEVEL), (BEVEL, SPLIT)])
    rings = []
    for inset, z in levels:
        edge = outline(inset).to_polygons()[0]
        rings.append(np.c_[edge, np.full(len(edge), z)])
    outside = Manifold.hull_points(np.vstack(rings))
    inside, front_lip = front_joint()
    rear_posts, rear_lip = rear_joint()
    cavity_profile = (inside - rear_posts).offset(-.8).offset(.8)
    cavity = cavity_profile.extrude(SPLIT-FLOOR+.01).translate([0, 0, FLOOR])
    tongue = (front_lip + rear_lip).extrude(1.5).translate([0, 0, SPLIT])
    holes = pair(screw_hole(*FRONT_SCREW) + screw_hole(*REAR_SCREW))
    return outside - cavity + tongue - holes - pair(wheel_window())


if __name__ == "__main__":
    case = shell()
    assert case.status().name == "NoError" and len(case.decompose()) == 1
    am.export({"bottom_clean": case}, Path(__file__).with_suffix(".3mf"))
