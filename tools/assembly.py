"""Every part of the assembled trackball in place, for interference checks and figures.

Run from the repo root; import with `sys.path` holding tools/ (a script in tools/ has it).
"""
from pathlib import Path

import am
import numpy as np
from am import Manifold

CURVE_SHAFT_R = 1.8
SWITCHES = ("9", "20", "28", "35", "63", "65", "66", "70")
# stock encoder board per rear corner: scroll axis and turn of the board about it (not mirrored)
ENCODERS = {"R": ((31.93, -40.38), -90), "L": ((-31.93, -40.38), -180)}
SENSOR_PARTS = 12
# right sensor board moved along its normal, away from the ball, to the left board's lens-to-ball distance
SENSOR_R_DROP = .089


def merge(ms):
    return Manifold.batch_boolean(list(ms), am.OpType.Add)


def sensor_parts():
    """The stock sensor boards' parts, left board first, the right board moved by SENSOR_R_DROP."""
    loaded = am.load(Path(__file__).resolve().parents[1] / "ref/paw3395_sensor_boards_3d.3mf")
    parts = [loaded[k] for k in sorted(loaded, key=lambda k: int(k.rsplit("_", 1)[1]))]
    v = parts[SENSOR_PARTS].to_mesh().vert_properties[:, :3].astype(float)
    n = np.linalg.eigh(np.cov(v.T))[1][:, 0]
    drop = -SENSOR_R_DROP*n*np.sign(n[2])
    return parts[:SENSOR_PARTS] + [p.translate(drop) for p in parts[SENSOR_PARTS:]]


SOURCES = ("shell/bottom_clean.3mf", "shell/top_curve.3mf", "wheel/wheel_curve.3mf")


def load():
    """{unit: {name: Manifold}}; a unit is parts fixed to each other (a board and what is soldered on it).

    Names: bottom, top; mb (board), sw<label> (the 8 D2LS switches), mb_<label> (other motherboard parts);
    sensorL/sensorR (PCB), chipL/chipR, sensor_<label> (other sensor-board parts); pcb, enc (EC05E) and fpc
    (FPC connector) of the stock encoder board with an R or L suffix, flat on the floor at z -0.2; wheelR/wheelL
    (scroll wheel) on each axis, turned with the board so its hex lies in the EC05E hex hole.
    """
    bottom_path, top_path, wheel_path = SOURCES
    units = {
        "bottom": {"bottom": am.load(bottom_path)["bottom_clean"]},
        "top": {"top": am.load(top_path)["top_curve_0"]},
        "mb": {},
        "sensor": {},
    }
    for k, m in am.load("ref/endgame_motherboard_3d.3mf").items():
        i = k.rsplit("_", 1)[1]
        units["mb"]["mb" if i == "0" else f"sw{i}" if i in SWITCHES else f"mb_{i}"] = m
    names = {"0": "sensorL", "1": "chipL", "12": "sensorR", "13": "chipR"}
    for i, m in enumerate(sensor_parts()):
        units["sensor"][names.get(str(i), f"sensor_{i}")] = m
    board = dict(zip(("pcb", "enc", "fpc"), am.load("ref/encoders_upgrade_3d.3mf").values()))
    wheel = am.load(wheel_path)["wheel_0"]
    for side, ((x, y), turn) in ENCODERS.items():
        units[f"enc{side}"] = {f"{n}{side}": m.rotate([0, 0, turn]).translate([x, y, -0.2]) for n, m in board.items()}
        units[f"wheel{side}"] = {f"wheel{side}": wheel.rotate([0, 0, turn]).translate([x, y, 0])}
    return units
