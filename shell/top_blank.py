"""Flat button-design blank. Run with uv run --project .agents/skills/am shell/top_blank.py."""
import sys
from pathlib import Path

import am
import numpy as np
from am import CrossSection as Section, JoinType, Manifold

SHELL = Path(__file__).resolve().parent
sys.path.insert(0, str(SHELL.parent / "tools"))
from assembly import ENCODERS

TOP, THICKNESS, SPLIT = 20.3, 2.0, 7.3
CEILING = TOP - THICKNESS
FRONT, FRONT_R = 48.25, 15
AX, AY = ENCODERS["R"][0]
REAR_R = 13.22
HALF = AX + REAR_R
WALL = 1.85
ROUND = JoinType.Round
PLUNGERS = [
    (14.4496, -39.3257), (-14.5217, -39.3130),
    (-29.3528, 7.8770), (-14.5217, 20.2730),
    (14.6996, 20.2778), (29.3006, -22.7233),
    (29.3032, 7.8832), (-29.3353, -22.7233),
]


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0, y0, z0])


def cylinder(x, y, r, z0, z1):
    return Manifold.cylinder(z1-z0, r, circular_segments=180).translate([x, y, z0])


def pair(part):
    return part + part.mirror([1, 0, 0])


def rect(x, y, w, h):
    return Section.square([w, h]).translate([x, y])


def along_y(section, y0, y1):
    return section.extrude(y1-y0).rotate([90, 0, 0]).translate([0, y1, 0])


def outline(inset):
    return Section.batch_hull([
        Section.circle(r-inset, 360).translate([s*x, y])
        for x, y, r in [(AX, AY, REAR_R), (HALF-FRONT_R, FRONT-FRONT_R, FRONT_R)]
        for s in (-1, 1)
    ])


def rear_lip_clearance():
    return along_y(rect(-26, 0, 52, 9.3), -52.25, -46)


def outside():
    radius = 1.6
    levels = [(.6, SPLIT), (0, SPLIT+.6)]
    levels.extend((radius*(1-np.cos(a)), TOP-radius+radius*np.sin(a))
                  for a in np.linspace(0, np.pi/2, 25))
    layers = []
    for inset, z in levels:
        edge = outline(inset).to_polygons()[0]
        layers.append(np.c_[edge, np.full(len(edge), z)])
    skin = Manifold.hull_points(np.vstack(layers))
    inner = outline(WALL).extrude(CEILING)
    return skin - inner - rear_lip_clearance()


def usb_opening():
    hole = rect(-5.7, 12.9, 11.4, 3.8).offset(1.5, ROUND)
    chamfer = Manifold.batch_hull([along_y(hole, FRONT-.4, FRONT-.399),
                                   along_y(hole.offset(.5, ROUND), FRONT+.1, FRONT+.2)])
    return along_y(hole, 44.2, FRONT+1) + chamfer


def reset(shell):
    x, z, root = -19.87, 12.4, -30
    head = Section.circle(3).translate([x, z])
    stick = rect(root-2, z-1.2, x-root+2, 2.4)
    tongue = (head + stick).offset(.5, ROUND).offset(-.5, ROUND)
    slot = (tongue.offset(.6, ROUND) - tongue) ^ rect(root, 0, 30, 25)
    for dz in (-1.5, 1.5):
        slot += Section.circle(.3).translate([root, z+dz])
    pocket = rect(root, 40, 15, FRONT-1.2-40).offset(-.5, ROUND).offset(.5, ROUND)
    recess = along_y(tongue.offset(.1, ROUND), 40, FRONT-1.2) ^ pocket.extrude(18)
    fillet = rect(2.95, 45.55, 1.55, 1.51) - Section.circle(1.5).translate([4.5, 45.55])
    neck = fillet.revolve(180).rotate([-90, 0, 0]).translate([x, 0, z])
    neck ^= box(root, x, 44, FRONT, z-1.2, z+1.2)
    pad = box(x-.85, x+.85, 43.33, 44.21, 13.2, 15)
    rim = rect(-2, -1, 4, 1.5).offset(-.3, ROUND).offset(.3, ROUND) ^ rect(0, -.1, 2, .7)
    boss = rim.revolve(180).rotate([-90, 0, 0]).translate([x, FRONT, z])
    return shell - along_y(slot, 42, 50) - recess + along_y(head, 44.2, FRONT-.1) + neck + pad + boss


def wheel_opening():
    # Straight run from each tangent point to the window end on the unchanged bottom shell.
    end = 5.9552
    run = REAR_R*np.pi/2
    profile = rect(1.5, 4.4, 2*end+run-3, 5.8).offset(1.5, ROUND)
    chamfer = Manifold.batch_hull([profile.extrude(.001).translate([0, 0, -.401]),
                                   profile.offset(.4, ROUND).extrude(1)])
    slot = profile.extrude(2.2).translate([0, 0, -2.2]) + chamfer

    def wrap(v):
        s, z, depth = v.T
        theta = np.clip(s-end, 0, run)/REAR_R
        x = AX + (REAR_R+depth)*np.sin(theta) + np.minimum(s-end, 0)
        y = AY - (REAR_R+depth)*np.cos(theta) + np.maximum(s-end-run, 0)
        return np.column_stack([x, y, z])

    return slot.refine_to_length(.25).warp_batch(wrap) + cylinder(AX, AY, 13.7, 0, 11.7)


FRONT_SEAT, REAR_SEAT = (38.75, 39.8, 3.2), (16.91, -48.9, 3.5)  # x, y, radius


def screw_seat(x, y, radius, top):
    post = cylinder(x, y, radius, SPLIT, top)
    lead = Manifold.cylinder(.5, 1.85, 1.6).translate([x, y, SPLIT-.1])
    return post - lead - cylinder(x, y, 1.6, SPLIT, 10.5)


def screw_seats(top, foot_top=None):
    front = screw_seat(*FRONT_SEAT, top)
    rear = screw_seat(*REAR_SEAT, top)
    if foot_top:
        rear += box(14.56, 19.26, -52.5, -51.3, SPLIT, foot_top)
    return pair(front + rear)


def plungers(top):
    return Manifold.batch_boolean([cylinder(x, y, 1.25, 16.5, top) for x, y in PLUNGERS], am.OpType.Add)


def ball_ring():
    wall = cylinder(0, -6.9, 27.55, 16.8, CEILING+.2)
    profile = [(0, 16), (26.065, 16), (26.065, 16.8), (26.39, 18),
               (26.62, 19), (26.91, TOP), (26.91, TOP+1), (0, TOP+1)]
    return wall, Section([profile]).revolve(480).translate([0, -6.9, 0])


def blank():
    shell = reset(outside() - usb_opening() - pair(wheel_opening()))
    bearing = cylinder(AX, AY, 4.1, 15.3, CEILING+.5) - cylinder(AX, AY, 2.6, 15, 17.2)
    ring, bore = ball_ring()
    return Manifold.batch_boolean([shell, screw_seats(CEILING+.5, 9.3), pair(bearing),
                                    ring, plungers(CEILING+.5)], am.OpType.Add) - bore


if __name__ == "__main__":
    case = blank()
    assert case.status().name == "NoError" and len(case.decompose()) == 1
    am.export({"blank": case}, SHELL / "top_blank.3mf")
