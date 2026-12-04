"""Every part of the assembled trackball in place, for interference checks and figures.

Run from the repo root; import with `sys.path` holding tools/ (a script in tools/ has it).
"""
import am
from am import Manifold

SWITCHES = ("9", "20", "28", "35", "63", "65", "66", "70")


def left(m):
    """The left-side copy of a right-side daughter PCB part or roller."""
    return m.rotate([0, 180, 0]).translate([0, 0, 14.4])


def merge(ms):
    return Manifold.batch_boolean(list(ms), am.OpType.Add)


def load():
    """{unit: {name: Manifold}}; a unit is parts fixed to each other (a board and what is soldered on it).

    Names: bottom, top; mb (board), sw<label> (the 8 D2LS switches), mb_<label> (other motherboard parts);
    sensorL/sensorR (PCB), chipL/chipR, sensor_<label> (other sensor-board parts); pcb, fpc, enc (body and
    pins), rotor and roller with an R or L suffix.
    """
    units = {
        "bottom": {"bottom": am.load("shell/bottom_case.3mf")["bottom_case_0"]},
        "top": {"top": am.load("shell/top_case.3mf")["top_case_0"]},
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
    d = list(am.load("pcb/ttc_encoder_daughter_3d.3mf").values())
    daughter = {"pcb": d[0], "fpc": d[1], "enc": merge([d[2]] + d[4:]), "rotor": d[3]}
    roller = am.load("roller/roller.3mf")["roller_0"]
    for side, place in (("R", lambda m: m), ("L", left)):
        units[f"daughter{side}"] = {f"{n}{side}": place(m) for n, m in daughter.items()}
        units[f"roller{side}"] = {f"roller{side}": place(roller)}
    return units
