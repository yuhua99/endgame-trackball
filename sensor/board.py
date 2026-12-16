"""Sensor board, chip and lens as one body per side, placed where tools/assembly.py puts the stock boards.

The PCB outline and screw holes come from the stock board in ref/paw3395_sensor_boards_3d.3mf, its chip cutout
filled; the chip and lens are boxes centred on the chip's 16 leads, at the heights of PixArt's assembly
drawings measured from the navigation surface (the ball).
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
LEAD, LEAD_OUT = .5, 1.0


def frame(axes, origin):
    return np.c_[axes, origin]


def inverse(world):
    return np.linalg.inv(np.vstack([world, [0, 0, 0, 1]]))[:3]


def box(length, width, z0, z1):
    return Manifold.cube([length, width, z1-z0], center=True).translate([0, 0, (z0+z1)/2])


def side(pcb, chip, lens_ref, chip_size, lens_size):
    v = pcb.to_mesh().vert_properties[:, :3].astype(float)
    c = v.mean(0)
    vec = np.linalg.eigh(np.cov((v-c).T))[1]
    n = vec[:, 0]*np.sign((np.mean(np.reshape(lens_ref.bounding_box(), (2, 3)), 0)-c) @ vec[:, 0])
    rough = frame(np.c_[vec[:, 2], np.cross(n, vec[:, 2]), n], c)
    t = pcb.transform(inverse(rough)).bounding_box()[5]
    tips = [np.array(p).mean(0) for p in chip.transform(inverse(rough)).slice(t+LEAD_OUT/2).to_polygons()]
    assert len(tips) == 16, len(tips)
    tips = np.array(tips)
    mid = tips.mean(0)
    row = tips[(tips-mid) @ np.linalg.eigh(np.cov((tips-mid).T))[1][:, 1] > 0]
    u = np.linalg.eigh(np.cov(row.T))[1][:, 1]
    world = rough @ np.vstack([frame(np.array([[u[0], -u[1], 0], [u[1], u[0], 0], [0, 0, 1]]), [*mid, 0]), [0, 0, 0, 1]])
    local = inverse(world)
    z = lambda h: PCB_TOP - t - h
    loops = sorted(pcb.transform(local).slice(0).to_polygons(), key=lambda p: np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]))
    board = Section(loops[1:]).extrude(2*t).translate([0, 0, -t])
    length, width, top = chip_size
    body = box(length, width, z(top), -t)
    lens_length, lens_width, lens_height = lens_size
    lens = box(lens_length, lens_width, t if lens_height is None else z(LENS_PLANE+lens_height), z(LENS_PLANE))
    leads = [box(LEAD, LEAD, -t, t+LEAD_OUT).translate([(p-mid) @ u, (p-mid) @ [-u[1], u[0]], 0]) for p in tips]
    return Manifold.batch_boolean([board, body, lens, *leads], am.OpType.Add).transform(world)


def build(name, chip_size, lens_size):
    parts = sensor_parts()
    return {name + s: side(p[0], p[1], p[2], chip_size, lens_size)
            for s, p in zip("LR", (parts[:SENSOR_PARTS], parts[SENSOR_PARTS:]))}
