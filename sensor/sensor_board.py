"""Sensor board, chip and chip-side parts as one body per side, placed by the sensor layout (pose):
uv run --project .agents/skills/am sensor/sensor_board.py writes sensor/paw3395.3mf and sensor/pmw3610.3mf.

The PCB is drawn from its KiCad board in ../endgame-trackball-hardware (BOARDS, mm from the outline's corner, y down,
seen from the chip side): outline, chip cutout and screw holes at the stackup thickness; solder fills the 16 lead
holes. Its chip-side parts (PARTS) are boxes on their footprints. Heights are above the navigation surface (the
ball), from PixArt's assembly drawings: PCB_TOP is the PCB's chip side, LENS_PLANE the lens reference plane; a board's
local z is minus the height. The lens (LENSES) is joined to the chip; it does not move the optical centre.

PAW3395DM-T6QU on efog's paw3395-bb board: the chip is the stock board's package model in these coordinates
(ref/paw3395_chip.3mf; efog's KiCad uses PMW3360.step); it matches the PAW3395 datasheet: top 9.81 above the navigation
surface, lead frame 0.70 under it, 16.20 x 9.10 body, 10.90 at the lead shoulders, 1.52 past pin 1.
PMW3610DM-SUDU on efog's pmw3610_bb board: the chip is PMW3610, from the PMW3610DM-SUDU outline drawing: top 9.05 above
the navigation surface, the lead frame on the LM18-LSI posts at 8.35.

Layout (user): each board's optical axis runs through the centre of an AIM mm ball resting on the KU-B8 units, its
optical centre on the lens plane LENS_PLANE from that ball; the axes TILT from the ball's south pole, the boards
SPREAD apart about the rear unit's azimuth, mirrored about the yz plane, each board's KiCad y = 0 end toward the rear unit.
"""
import sys
from pathlib import Path

import am
import numpy as np
from am import CrossSection as Section, Manifold

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "btu"))
from ku_b8 import BTU_ANGLES, ball_centre

TILT, SPREAD, AIM = 46, 105, 53.5
PCB_TOP = 7.40
LENS_PLANE = 2.40
WIDTH, LENGTH, CORNER = 15.0, 27.5, 2.5
# PMW3610DM-SUDU outline drawing, from pin 1 (x to the other row, y along the rows) and heights: lead frame 0.70 under the
# 9.05 top, its 10.12 tier down to the PCB, the tiers in the PCB cutout scaled from the drawing, leads 0.20 x 0.50.
PMW3610 = ((.79, 9.91, -1.54, 14.02, 8.35, 9.05), (.29, 10.41, -1.54, 14.67, 7.40, 8.35),
           (1.32, 9.38, -.36, 13.49, 7.04, 7.40), (2.02, 8.68, -.36, 13.49, 6.15, 7.04), (3.44, 7.26, 4.57, 8.57, 5.00, 6.15))
LEAD = (.2, .5, 4.59, 8.55)
# Lens boxes (x0, x1, y0, y1, h0, h1), its two guide posts, 1.75 tall on the lens top before heat staking, and their
# diameter; from the optical centre: x across the pin rows, y along them away from pin 1.
LENSES = {
    # LM18-LSI datasheet: 8.25 x 12.90 x 5.95 up to the lead frame, posts 6.55 x 10.29 apart, the optical centre on the
    # centreline 3.70 from the post at the pin-1 end; that post 1.60 from its end (scaled from the drawing).
    "pmw3610": (((-4.125, 4.125, -5.30, 7.60, 2.40, 8.35),), ((-3.275, -3.70), (3.275, 6.59)), .90),
    # L0AE-LSI1 has no public drawing: LM19-LSI (PMW3360 datasheet) trimmed to PixArt's assembled 10.90 x 16.80, the flange
    # up to 4.40, 0.40 under the lead tips, the body 8.25 wide (the stock lens model) and 16.4 long through the PCB cutout,
    # centred on it like the stock lens model, up to the lead frame at 9.11; the posts in the stock package model's guide
    # holes, 6.81 x 13.54 apart as LM19's 6.83 x 13.54.
    "paw3395": (((-5.45, 5.45, -8.20, 8.60, 2.40, 4.40), (-4.125, 4.125, -8.00, 8.40, 4.40, 9.11)),
                ((-3.32, -6.20), (3.49, 7.34)), .90),
}
# Chip-side parts as boxes in footprint coordinates (x0, x1, y0, y1, height): passives at their body sizes, the
# AFH34-S08FIA-1H FPC connector over its silkscreen and pads; BOARDS parts are (box, KiCad x, y, rotation).
PARTS = {"0201": (-.3, .3, -.15, .15, .3), "R0402": (-.5, .5, -.25, .25, .4), "C0402": (-.5, .5, -.25, .25, .5),
         "C0603": (-.8, .8, -.4, .4, .8), "FPC": (-3, 3, -1.91, 1.65, 1)}
PINS = np.array([(0, 1.78*i) for i in range(8)] + [(10.7, 13.35-1.78*i) for i in range(8)])
BOARDS = {
    "paw3395": dict(kicad="paw3395-upgrade/paw3395-bb", thickness=1.6, hole=2.125,
                    holes=((2.5928, 24.8922), (12.4226, 2.5655)), pin1=(1.705, 7.8217), cutout=(1.05, -2.464, 9.65, 14.18),
                    optical=(5.35, 5.66),
                    parts=(("C0603", 13.862, 6.582, 90), ("0201", 5.141, 22.649, 0), ("FPC", 10.162, 25.527, 180),
                           ("R0402", 13.874, 9.465, 90), ("0201", 2.491, 3.796, -90), ("0201", 3.927, 3.853, 180),
                           ("0201", 6.172, 23.765, 180), ("0201", 6.875, 22.655, 180), ("0201", 14.058, 12.611, 90))),
    "pmw3610": dict(kicad="separate-sensor-board/pmw3610_bb", thickness=1.6054, hole=2.25,
                    holes=((2.5849, 24.9263), (12.4147, 2.5996)), pin1=(1.6971, 7.8558), cutout=(1.05, -2.413, 9.65, 14.18),
                    optical=(5.35, 3.18),
                    parts=(("C0402", 14.139, 12.150, 90), ("0201", 6.191, 23.745, 90), ("C0402", 14.071, 23.921, 90),
                           ("0201", 14.192, 18.677, -90), ("FPC", 10.154, 25.561, 180), ("0201", 14.167, 14.919, -90),
                           ("0201", 14.197, 21.505, 90), ("0201", 14.139, 8.661, -90))),
}


def block(x0, x1, y0, y1, h0, h1):
    return Manifold.cube([x1-x0, y1-y0, h1-h0]).translate([x0, y0, -h1])


def cutout(board):
    return np.add(board["cutout"], [*board["pin1"]]*2)


def centre(name):
    """The optical centre in KiCad board coordinates."""
    return np.add(BOARDS[name]["optical"], BOARDS[name]["pin1"])


def pose(name, side):
    """3 x 4 matrix from the board's local coordinates (KiCad x, y; z minus the height) to the world."""
    sign = -1 if side == "L" else 1
    phi, tilt = np.radians(BTU_ANGLES[2] + sign*SPREAD/2), np.radians(TILT)
    out = np.array([np.sin(tilt)*np.cos(phi), np.sin(tilt)*np.sin(phi), -np.cos(tilt)])
    ey = sign*np.array([-np.sin(phi), np.cos(phi), 0])
    rot = np.c_[np.cross(ey, -out), ey, -out]
    return np.c_[rot, ball_centre(AIM) + out*AIM/2 - rot @ np.r_[centre(name), 0]]


def pmw3610(pins):
    width, length, tip, top = LEAD
    body = [block(*b).translate([*pins[0], 0]) for b in PMW3610]
    leads = [block(-width/2, width/2, -length/2, length/2, tip, top).translate([*p, 0]) for p in pins]
    shoulders = [block(min(0, d), max(0, d), -length/2, length/2, top-width, top).translate([*p, 0])
                 for p, d in zip(pins, [.8]*8+[-.8]*8)]
    return Manifold.batch_boolean(body+leads+shoulders, am.OpType.Add)


def lens(name):
    boxes, posts, d = LENSES[name]
    ox, oy = centre(name)
    top = boxes[-1][-1]
    body = [block(*b).translate([ox, oy, 0]) for b in boxes]
    pins = [Manifold.cylinder(1.75, d/2, d/2, 32).translate([ox+x, oy+y, -top-1.75]) for x, y in posts]
    return Manifold.batch_boolean(body+pins, am.OpType.Add)


def parts(name):
    boxes = []
    for kind, x, y, turn in BOARDS[name]["parts"]:
        x0, x1, y0, y1, height = PARTS[kind]
        plan = Section.square([x1-x0, y1-y0]).translate([x0, y0]).rotate(-turn).translate([x, y])
        boxes.append(plan.extrude(height+.01).translate([0, 0, -PCB_TOP-height]))
    return boxes


def edge_cuts():
    return Section.square([WIDTH-2*CORNER, LENGTH-2*CORNER]).translate([CORNER, CORNER]).offset(CORNER)


def body(name):
    """The board in its local coordinates."""
    board = BOARDS[name]
    x0, y0, x1, y1 = cutout(board)
    cuts = [Section.circle(board["hole"]/2).translate(h) for h in board["holes"]] + [Section.square([x1-x0, y1-y0]).translate([x0, y0])]
    pcb = (edge_cuts()-Section.batch_boolean(cuts, am.OpType.Add)).extrude(board["thickness"]).translate([0, 0, -PCB_TOP])
    chip = am.load(Path(__file__).resolve().parents[1] / "ref/paw3395_chip.3mf")["paw3395_chip"] if name == "paw3395" else pmw3610(PINS+board["pin1"])
    whole = Manifold.batch_boolean([pcb, chip, lens(name), *parts(name)], am.OpType.Add)
    return Manifold.compose([c for c in whole.decompose() if c.volume() > 0])  # the lens seals the package model's blind pin-1 hole


def optical(name):
    """{side: (optical centre on the lens reference plane, unit optical axis toward the ball)}; the centre from PixArt's PCB drawing."""
    out = {}
    for s in "LR":
        world = pose(name, s)
        out[s] = world @ np.r_[centre(name), -LENS_PLANE, 1], world[:, 2]
    return out


def build(name):
    part = body(name)
    return {name + s: part.transform(pose(name, s)) for s in "LR"}


if __name__ == "__main__":
    for name in BOARDS:
        am.export(build(name), Path(__file__).with_name(f"{name}.3mf"))
