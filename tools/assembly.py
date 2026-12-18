"""Every part of the assembled trackball in place, for interference checks and figures.

Run from the repo root; import with `sys.path` holding tools/ (a script in tools/ has it).
"""
import sys
from pathlib import Path

import am
from am import Manifold

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / d) for d in ("sensor", "btu")]
from board import PCB_TOP, pose
from ku_b8 import placed

CURVE_SHAFT_R = 1.8
SWITCHES = ("9", "20", "28", "35", "63", "65", "66", "70")
# stock encoder board per rear corner: scroll axis and turn of the board about it (not mirrored)
ENCODERS = {"R": ((31.93, -40.38), -90), "L": ((-31.93, -40.38), -180)}

SENSORS = ("paw3395", "pmw3610")
SOURCES = (*(f"shell/bottom_clean_{s}.3mf" for s in SENSORS), "shell/top_curve.3mf", "wheel/wheel_curve.3mf",
           *(f"sensor/{s}.3mf" for s in SENSORS))


def merge(ms):
    return Manifold.batch_boolean(list(ms), am.OpType.Add)


def load(sensor):
    """{unit: {name: Manifold}} with this sensor (SENSORS) and its bottom shell; a unit is parts fixed to each other.

    Names: bottom, top; mb (board), sw<label> (the 8 D2LS switches), mb_<label> (other motherboard parts);
    <sensor>L/R (sensor PCB and lens) with <sensor>chipL/R (the chip and chip-side parts, cut off 0.01 above the PCB's
    chip side); btu0-2 (KU-B8 units in their cups, BTU_ANGLES order);
    pcb, enc (EC05E) and fpc (FPC connector) of the stock encoder board with an R or L suffix, flat on the floor at
    z -0.2; wheelR/wheelL (scroll wheel) on each axis, turned with the board so its hex lies in the EC05E hex hole.
    """
    units = {
        "bottom": {"bottom": am.load(f"shell/bottom_clean_{sensor}.3mf")[f"bottom_clean_{sensor}"]},
        "top": {"top": am.load("shell/top_curve.3mf")["top_curve_0"]},
        "mb": {},
        "sensor": {},
        "btu": {f"btu{i}": m for i, m in enumerate(placed())},
    }
    for k, m in am.load("ref/endgame_motherboard_3d.3mf").items():
        i = k.rsplit("_", 1)[1]
        units["mb"]["mb" if i == "0" else f"sw{i}" if i in SWITCHES else f"mb_{i}"] = m
    for label, m in am.load(f"sensor/{sensor}.3mf").items():
        world = pose(sensor, label[-1])
        n = world[:, 2]
        d = n @ world @ [0, 0, -PCB_TOP-.01, 1]
        units["sensor"][label] = m.trim_by_plane(list(n), d)
        units["sensor"][f"{label[:-1]}chip{label[-1]}"] = m.trim_by_plane(list(-n), -d)
    board = dict(zip(("pcb", "enc", "fpc"), am.load("ref/encoders_upgrade_3d.3mf").values()))
    wheel = am.load("wheel/wheel_curve.3mf")["wheel_0"]
    for side, ((x, y), turn) in ENCODERS.items():
        units[f"enc{side}"] = {f"{n}{side}": m.rotate([0, 0, turn]).translate([x, y, -0.2]) for n, m in board.items()}
        units[f"wheel{side}"] = {f"wheel{side}": wheel.rotate([0, 0, turn]).translate([x, y, 0])}
    return units
