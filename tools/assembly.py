"""Every part of the assembled trackball in place, for interference checks and figures.

Run from the repo root; import with `sys.path` holding tools/ (a script in tools/ has it).
"""
import am
from am import Manifold

CURVE_SHAFT_R = 1.8
SWITCHES = ("9", "20", "28", "35", "63", "65", "66", "70")
# stock encoder board per rear corner: scroll axis and turn of the board about it (not mirrored)
ENCODERS = {"R": ((31.93, -40.38), -90), "L": ((-31.93, -40.38), -180)}


def merge(ms):
    return Manifold.batch_boolean(list(ms), am.OpType.Add)


def shell_sources(curve):
    top = "top_curve" if curve else "top_case"
    wheel = "wheel_curve" if curve else "wheel"
    return "shell/bottom_case.3mf", f"shell/{top}.3mf", f"wheel/{wheel}.3mf"


def load(*, curve=False):
    """{unit: {name: Manifold}}; a unit is parts fixed to each other (a board and what is soldered on it).

    Names: bottom, top; mb (board), sw<label> (the 8 D2LS switches), mb_<label> (other motherboard parts);
    sensorL/sensorR (PCB), chipL/chipR, sensor_<label> (other sensor-board parts); pcb, enc (EC05E) and fpc
    (FPC connector) of the stock encoder board with an R or L suffix, flat on the floor at z -0.2; wheelR/wheelL
    (scroll wheel) on each axis, turned with the board so its hex lies in the EC05E hex hole.
    """
    bottom_path, top_path, wheel_path = shell_sources(curve)
    units = {
        "bottom": {"bottom": am.load(bottom_path)["bottom_case_0"]},
        "top": {"top": am.load(top_path)["top_curve_0" if curve else "top_case_0"]},
        "mb": {},
        "sensor": {},
    }
    for k, m in am.load("ref/endgame_motherboard_3d.3mf").items():
        i = k.rsplit("_", 1)[1]
        units["mb"]["mb" if i == "0" else f"sw{i}" if i in SWITCHES else f"mb_{i}"] = m
    names = {"0": "sensorL", "1": "chipL", "12": "sensorR", "13": "chipR"}
    for k, m in am.load("ref/paw3395_sensor_boards_3d.3mf").items():
        i = k.rsplit("_", 1)[1]
        units["sensor"][names.get(i, f"sensor_{i}")] = m
    board = dict(zip(("pcb", "enc", "fpc"), am.load("ref/encoders_upgrade_3d.3mf").values()))
    wheel = am.load(wheel_path)["wheel_0"]
    for side, ((x, y), turn) in ENCODERS.items():
        units[f"enc{side}"] = {f"{n}{side}": m.rotate([0, 0, turn]).translate([x, y, -0.2]) for n, m in board.items()}
        units[f"wheel{side}"] = {f"wheel{side}": wheel.rotate([0, 0, turn]).translate([x, y, 0])}
    return units
