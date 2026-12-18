"""Sensor board and chip as one body per side, placed where tools/assembly.py puts the stock boards.

The PCB is drawn from its KiCad board in ../endgame-trackball-hardware (BOARDS, mm from the outline's corner, y down,
seen from the chip side): outline, chip cutout and screw holes at the stackup thickness; solder fills the 16 lead
holes. It is fitted to the stock board's screw holes, outline and cutout, its chip side on the stock board's chip side.
Heights are above the navigation surface (the ball), from PixArt's assembly drawings: PCB_TOP is the PCB's chip side,
LENS_PLANE the lens reference plane. The lens (LENSES) is joined to the chip; it does not move the optical centre.
"""
import sys
from pathlib import Path

import am
import numpy as np
from am import CrossSection as Section, Manifold

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from assembly import SENSOR_PARTS, sensor_parts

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
PINS = np.array([(0, 1.78*i) for i in range(8)] + [(10.7, 13.35-1.78*i) for i in range(8)])
BOARDS = {
    "paw3395": dict(kicad="paw3395-upgrade/paw3395-bb", thickness=1.6, hole=2.125,
                    holes=((2.5928, 24.8922), (12.4226, 2.5655)), pin1=(1.705, 7.8217), cutout=(1.05, -2.464, 9.65, 14.18),
                    optical=(5.35, 5.66)),
    "pmw3610": dict(kicad="separate-sensor-board/pmw3610_bb", thickness=1.6054, hole=2.25,
                    holes=((2.5849, 24.9263), (12.4147, 2.5996)), pin1=(1.6971, 7.8558), cutout=(1.05, -2.413, 9.65, 14.18),
                    optical=(5.35, 3.18)),
}


def frame(axes, origin):
    return np.c_[axes, origin]


def inverse(world):
    return np.linalg.inv(np.vstack([world, [0, 0, 0, 1]]))[:3]


def box(x, y, z0, z1):
    return Manifold.cube([x, y, z1-z0], center=True).translate([0, 0, (z0+z1)/2])


def centroid(p):
    cross = p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]
    return np.array([(p[:, 0]+np.roll(p[:, 0], -1)) @ cross, (p[:, 1]+np.roll(p[:, 1], -1)) @ cross])/(3*cross.sum())


def cutout(board):
    return np.add(board["cutout"], [*board["pin1"]]*2)


def fit(pcb, lens_ref, board):
    """(world, z): KiCad board coordinates at the stock PCB's mid-plane to the world, z to the ball; z(h) is the local z of height h."""
    v = pcb.to_mesh().vert_properties[:, :3].astype(float)
    c = v.mean(0)
    vec = np.linalg.eigh(np.cov((v-c).T))[1]
    n = vec[:, 0]*np.sign((np.mean(np.reshape(lens_ref.bounding_box(), (2, 3)), 0)-c) @ vec[:, 0])
    rough = frame(np.c_[vec[:, 2], np.cross(n, vec[:, 2]), n], c)
    local = pcb.transform(inverse(rough))
    loops = [np.asarray(p) for p in local.slice(0).to_polygons()]
    holes = [centroid(p) for p in loops if np.ptp(p, 0).max() < 3]
    stock = np.array([*holes, centroid(max(loops, key=lambda p: np.ptp(p[:, 0])))])
    window = next(centroid(p) for p in loops if 3 < np.ptp(p, 0).max() < 20)
    x0, y0, x1, y1 = cutout(board)
    best = None
    for order in ((0, 1), (1, 0)):
        kicad = np.array([*np.array(board["holes"])[list(order)], (WIDTH/2, LENGTH/2)])
        a, b = kicad-kicad.mean(0), stock-stock.mean(0)
        u, _, vt = np.linalg.svd(a.T @ b)
        r = (u @ np.diag([1, np.sign(np.linalg.det(u @ vt))]) @ vt).T
        place = lambda q: (np.asarray(q)-kicad.mean(0)) @ r.T+stock.mean(0)
        miss = np.linalg.norm(place([(x0+x1)/2, (y0+y1)/2])-window)
        if best is None or miss < best[2]:
            best = (r, np.abs(place(kicad)-stock).max(), miss, kicad)
    r, residual, _, kicad = best
    assert residual < .05, residual
    t = local.bounding_box()[5]
    place = np.eye(3)
    place[:2, :2] = r
    return rough @ np.vstack([frame(place, [*(stock.mean(0)-kicad.mean(0) @ r.T), 0]), [0, 0, 0, 1]]), lambda h: PCB_TOP-t-h


def pmw3610(pins, z):
    block = lambda x0, x1, y0, y1, h0, h1: box(x1-x0, y1-y0, z(h1), z(h0)).translate([(x0+x1)/2, (y0+y1)/2, 0])
    width, length, tip, top = LEAD
    body = [block(*b).translate([*pins[0], 0]) for b in PMW3610]
    leads = [block(-width/2, width/2, -length/2, length/2, tip, top).translate([*p, 0]) for p in pins]
    shoulders = [block(min(0, d), max(0, d), -length/2, length/2, top-width, top).translate([*p, 0])
                 for p, d in zip(pins, [.8]*8+[-.8]*8)]
    return Manifold.batch_boolean(body+leads+shoulders, am.OpType.Add)


def lens(name, z):
    boxes, posts, d = LENSES[name]
    ox, oy = np.add(BOARDS[name]["optical"], BOARDS[name]["pin1"])
    top = boxes[-1][-1]
    body = [box(x1-x0, y1-y0, z(h1), z(h0)).translate([ox+(x0+x1)/2, oy+(y0+y1)/2, 0]) for x0, x1, y0, y1, h0, h1 in boxes]
    pins = [Manifold.cylinder(1.75, d/2, d/2, 32).translate([ox+x, oy+y, z(top+1.75)]) for x, y in posts]
    return Manifold.batch_boolean(body+pins, am.OpType.Add)


def side(parts, name):
    pcb, chip, lens_ref = parts[:3]
    board = BOARDS[name]
    world, z = fit(pcb, lens_ref, board)
    x0, y0, x1, y1 = cutout(board)
    outline = Section.square([WIDTH-2*CORNER, LENGTH-2*CORNER]).translate([CORNER, CORNER]).offset(CORNER)
    cuts = [Section.circle(board["hole"]/2).translate(h) for h in board["holes"]] + [Section.square([x1-x0, y1-y0]).translate([x0, y0])]
    pcb = (outline-Section.batch_boolean(cuts, am.OpType.Add)).extrude(board["thickness"]).translate([0, 0, z(PCB_TOP)])
    if name == "paw3395":
        whole = (pcb + lens(name, z)).transform(world) + chip
        return Manifold.compose([c for c in whole.decompose() if c.volume() > 0])  # the lens seals the model's blind pin-1 hole
    return (pcb + pmw3610(PINS+board["pin1"], z) + lens(name, z)).transform(world)


def optical(name):
    """{side: (optical centre on the lens reference plane, unit optical axis toward the ball)}; the centre from PixArt's PCB drawing."""
    out = {}
    parts = sensor_parts()
    for s, p in zip("LR", (parts[:SENSOR_PARTS], parts[SENSOR_PARTS:])):
        world, z = fit(p[0], p[2], BOARDS[name])
        out[s] = world @ np.r_[np.add(BOARDS[name]["optical"], BOARDS[name]["pin1"]), z(LENS_PLANE), 1], world[:, 2]
    return out


def build(name):
    parts = sensor_parts()
    return {name + s: side(p, name) for s, p in zip("LR", (parts[:SENSOR_PARTS], parts[SENSOR_PARTS:]))}
