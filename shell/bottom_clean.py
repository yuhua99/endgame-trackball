"""Build the bottom shell with uv run --project .agents/skills/am shell/bottom_clean.py."""
from pathlib import Path

import am
import numpy as np
from am import CrossSection as Section, Manifold

from top_blank import AX, AY, FRONT, FRONT_R, HALF, REAR_R, SPLIT, WALL, cylinder, outline, pair, rect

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

BALL_Y, BALL_Z = -6.9, 27.1
OPENING_R, OPENING_BEVEL = 14, .8
BTU_TILT = 50
BTU_FRONT = 450/11
BTU_ANGLES = (BTU_FRONT, 180-BTU_FRONT, -90)
CHANNEL_R = 1.5
FRONT_GROOVE = (32, 32)
REAR_GROOVE = (30, -40.2)
GROOVE_R, GROOVE_WIDTH = 6.3, .6
BATTERY_DEPTH = 1.4
BATTERY_HALF_RUN, BATTERY_RUN = 23.5, 21.6
BATTERY_REAR, BATTERY_ROUND = 21.7328, 1.8
BOARD_POST = (23.737, 15.9828)
BOARD_POST_R = 3.75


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


def front_profile(inset):
    corner = np.array([HALF-FRONT_R, FRONT-FRONT_R])
    fillet = 1.5
    radius = FRONT_R-WALL-FIT
    seat = FRONT_SEAT_R+FIT
    delta = FRONT_SCREW-corner
    distance = np.linalg.norm(delta)
    a, b = radius-fillet, seat+fillet
    turn = np.arccos((a*a+distance*distance-b*b)/(2*a*distance))
    lo, hi = np.arctan2(delta[1], delta[0]) + np.array([-turn, turn])
    centers = corner + a*np.column_stack([np.cos([lo, hi]), np.sin([lo, hi])])
    dx, dy = (centers-FRONT_SCREW).T
    start, end = np.arctan2(dy, dx)

    def arc(center, r, first, last):
        steps = int(np.ceil(abs(last-first)/np.radians(1)))
        angles = np.linspace(first, last, steps+1)
        return center + r*np.column_stack([np.cos(angles), np.sin(angles)])

    edge = np.vstack([
        [HALF-WALL-FIT-inset, 0],
        arc(corner, radius-inset, 0, lo),
        arc(centers[0], fillet-inset, lo, start+np.pi)[1:],
        arc(FRONT_SCREW, seat+inset, start, end-2*np.pi)[1:],
        arc(centers[1], fillet-inset, end-np.pi, hi)[1:],
        arc(corner, radius-inset, hi, np.pi/2)[1:],
    ])
    return Section([np.vstack([edge, edge[::-1]*[-1, 1]])])


def wall_profiles():
    front = front_profile(LIP)
    front_lip = front_profile(0) - front

    rear = AY-REAR_R
    lower = rect(-HALF, rear, 2*HALF, -rear)
    inside = outline(WALL_THICKNESS)
    cavity = inside - seats(REAR_SCREW, REAR_POST_R)
    cavity = cavity.offset(-.8).offset(.8) ^ lower

    sides = rect(-HALF, AY+9.85, 2*HALF, 2*HALF)
    half_run = REAR_SCREW[0]-REAR_POST_R
    back = rect(-half_run, rear, 2*half_run, WALL_THICKNESS+1)
    lip = (outline(WALL+FIT) - inside) ^ (sides + back)
    end_round = LIP/2-.01
    lip = lip.offset(-end_round).offset(end_round) ^ lower
    return front + cavity, front_lip + lip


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


def on_btu_axis(part, angle):
    return part.rotate([0, -BTU_TILT, angle]).translate([0, BALL_Y, BALL_Z])


def floor_openings():
    r, c = OPENING_R, OPENING_BEVEL
    opening = Section([[(0, BASE-.01), (r+c+.01, BASE-.01), (r, BASE+c),
                        (r, FLOOR+.01), (0, FLOOR+.01)]]).revolve(360)
    cuts = opening.translate([0, BALL_Y, 0])
    tilt = np.radians(BTU_TILT)
    reach = CHANNEL_R*np.sin(tilt)+.01
    channel = cylinder(0, 0, CHANNEL_R, (BASE-BALL_Z-reach)/np.cos(tilt),
                       (FLOOR-BALL_Z+reach)/np.cos(tilt))
    for angle in BTU_ANGLES:
        cuts += on_btu_axis(channel, angle)
    return cuts


def grooves():
    def rings(center, depth, relief):
        annulus = seats(center, GROOVE_R) - seats(center, GROOVE_R-GROOVE_WIDTH)
        return (annulus-relief).extrude(depth+.01).translate([0, 0, BASE-.01])

    rear = Section.circle(2.5, 180)
    relief = rear.translate([-35.42903, -44.60705]) + rear.translate([28.85945, -46.95753])
    return rings(FRONT_GROOVE, .2, seats(FRONT_SCREW, 5)) + rings(REAR_GROOVE, .4, relief)


def board_feet():
    x = np.linspace(17.4, 21.8, 45)
    y = np.polyval([.014, -.1044, -.0144, 19.3691], x-20)
    root = Section([np.vstack([[x[0], BOARD_POST[1]], [x[-1], BOARD_POST[1]],
                               np.column_stack([x, y])[::-1]])])
    return seats(BOARD_POST, BOARD_POST_R) + root + root.mirror([1, 0])


def battery_pocket(cavity):
    core = rect(-BATTERY_HALF_RUN, BATTERY_REAR, 2*BATTERY_HALF_RUN, BATTERY_RUN)
    bottom = FLOOR-BATTERY_DEPTH
    rings = []
    for rise in (0, BATTERY_DEPTH+.01):
        edge = core.offset(BATTERY_ROUND+rise, am.JoinType.Round, circular_segments=180)
        points = edge.to_polygons()[0]
        rings.append(np.c_[points, np.full(len(points), bottom+rise)])
    limit = (cavity-board_feet()).extrude(BATTERY_DEPTH+.02).translate([0, 0, bottom-.01])
    return Manifold.hull_points(np.vstack(rings)) ^ limit


def shell():
    cavity, lip = wall_profiles()
    inside = cavity.extrude(SPLIT-FLOOR+.01).translate([0, 0, FLOOR])
    tongue = lip.extrude(LIP_HEIGHT).translate([0, 0, SPLIT])
    case = (skin() - inside + tongue) - screw_holes() - pair(wheel_window())
    return case - floor_openings() - grooves() - battery_pocket(cavity)


if __name__ == "__main__":
    case = shell()
    assert case.status().name == "NoError" and len(case.decompose()) == 1
    am.export({"bottom_clean": case}, Path(__file__).with_suffix(".3mf"))
