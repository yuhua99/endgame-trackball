"""Interference check of the assembled trackball (tools/assembly.py).

Reports every pair of parts from different units closer than GAP mm that ACCEPTED does not cover, and every
label of a source mesh that does not read back as one body (am.load raises on one that is not NoError), every top-shell hinge
(shell/flexures/) closer than 0.5 to a part below it, or 0.3 with its button pressed by TRAVEL, and every hinge reaching
below the lowest switch nub. Exit status 1 when it reports anything.

    uv run --project .agents/skills/am tools/check_assembly.py
"""
import itertools
import json
import sys

import am
import numpy as np
from assembly import SWITCHES, load, merge

GAP = 0.6
TOL = 0.01
SOURCES = ("shell/bottom_case.3mf", "shell/top_case.3mf", "shell/flexures/hinges.3mf",
           "wheel/wheel_hex1.60.3mf", "wheel/wheel_hex1.65.3mf", "wheel/wheel_hex1.70.3mf")
TRAVEL = 0.3  # button travel until the nub, preloaded 0.2 on the plunger, sits on the switch body

# (part, part): (gap at least mm, overlap at most mm3, why); {s} stands for both sides, R and L.
ACCEPTED = {
    ("bottom", "top"): (0, 0, "shell split at Z 10"),
    ("bottom", "mb"): (0, 0, "motherboard on its supports"),
    ("bottom", "sensorL"): (0.0057, 0, "sensor PCB on its seat"),
    ("bottom", "sensorR"): (0, 0.1283, "sensor PCB on its seat; the stock bottom overlaps it 0.1405"),
    ("bottom", "pcb{s}"): (0, 0, "stock encoder board flat on the floor"),
    ("bottom", "enc{s}"): (0.3, 0, "shell bridge (lower wheel bearing) over the EC05E"),
    ("bottom", "wheel{s}"): (0, 0, "wheel web rests on the shell bridge (thrust face); hub 0.1 radial in its bore, 0.4 to the opening"),
    ("top", "wheel{s}"): (0.1, 0, "upper shaft in the bearing-post hole, 0.1 radial, 0.2 under its bottom"),
    ("mb", "wheel{s}"): (0.4, 0, "wheel top 0.4 under the motherboard"),
    ("enc{s}", "wheel{s}"): (0.05, 0, "hex 1.65 in the EC05E hole (1.75 in the 3D); hub end 0.3 over the body"),
    ("bottom", "chip{s}"): (0.31, 0, "PAW3395 chip end over the recess lowered in 07862d4"),
    ("bottom", "sensor_3"): (0.3586, 0, "sensor-board part over the recess; the stock bottom overlaps it"),
    ("bottom", "sensor_4"): (0.5692, 0, "sensor-board part; stock the same"),
    ("bottom", "sensor_9"): (0.4187, 0, "sensor-board part over the recess; the stock bottom overlaps it"),
    ("bottom", "sensor_14"): (0.4923, 0, "sensor-board part; stock the same"),
    ("bottom", "sensor_15"): (0.2437, 0, "sensor-board part over the recess; the stock bottom overlaps it"),
    ("bottom", "sensor_17"): (0.5846, 0, "sensor-board part; stock the same"),
    ("bottom", "sensor_21"): (0.2295, 0, "sensor-board part; stock 0.2295"),
    ("top", "mb"): (0, 2.5165, "ball-cup rib through the motherboard 3D: 3D is rev10, the board rev7; stock 2.89"),
    ("top", "mb_52"): (0, 0.6149, "ball-cup rib on the ENC.R connector: rev10 3D; stock 0.62"),
    **{("top", f"sw{i}"): (0, 0.34, "nub 0.2 into the plunger: every button preloaded 0.2, user decision")
       for i in (9, 20, 28, 35, 63, 66)},
    **{("top", f"sw{i}"): (0, 0.2275, "side-low nub, narrower than the plunger, 0.2 into it: preload, user decision")
       for i in (65, 70)},
    ("top", "mb_18"): (0.5875, 0, "stock the same"),
    ("mb", "sensorL"): (0, 0.0442, "sensor PCB edge 0.08-0.09 into the motherboard underside; stock the same, open"),
    ("mb", "sensorR"): (0, 0.0219, "sensor PCB edge 0.08-0.09 into the motherboard underside; stock the same, open"),
}
ACCEPTED = {tuple(n.format(s=s) for n in k): v for k, v in ACCEPTED.items() for s in "RL"}


def pairs(units):
    items = [(u, n, m, m.bounding_box()) for u, parts in units.items() for n, m in parts.items()]
    for (u1, n1, a, ba), (u2, n2, b, bb) in itertools.combinations(items, 2):
        if u1 != u2 and all(ba[i] - GAP <= bb[i + 3] and bb[i] - GAP <= ba[i + 3] for i in range(3)):
            gap, overlap = am.dist(a, b, search=GAP)
            if gap < GAP:
                yield n1, n2, gap, overlap


def press(hinge, p, travel):
    """The hinge with its button end lowered by travel, leaves bent as fixed-guided beams over p["free"]."""
    eb, ef = np.array(p["eb"]), np.array(p["ef"])
    a = (ef - eb) / np.linalg.norm(ef - eb)

    def f(v):
        xi = min(max(1 - ((v[0] - eb[0]) * a[0] + (v[1] - eb[1]) * a[1]) / p["free"], 0.0), 1.0)
        return [v[0], v[1], v[2] - travel * (3 * xi * xi - 2 * xi**3)]

    return hinge.refine_to_length(0.25).warp(f)


def nub_tip(top, switch):
    """Lowest top-shell point above the switch plunger (its topmost 0.1 mm)."""
    b = switch.trim_by_plane([0, 0, 1], switch.bounding_box()[5] - 0.1).bounding_box()
    return min(s[0] for s in am.line(top, x=(b[0] + b[3]) / 2, y=(b[1] + b[4]) / 2) if s[0] > b[5] - 1)


def main():
    bad = 0
    for path in SOURCES:
        for label, m in am.load(path).items():
            if len(m.decompose()) != 1:
                print(f"read-back {label}: {len(m.decompose())} bodies")
                bad += 1
    units = load()
    seen = set()
    for a, b, gap, overlap in pairs(units):
        key = (a, b) if (a, b) in ACCEPTED else (b, a)
        seen.add(key)
        ok = ACCEPTED.get(key)
        if not ok or gap < ok[0] - TOL or overlap > ok[1] + TOL:
            print(f"{a} - {b}: gap {gap:.3f}, overlap {overlap:.4f} mm3" + (f" (accepted {ok[0]} / {ok[1]})" if ok else ""))
            bad += 1
    for a, b in ACCEPTED.keys() - seen:
        print(f"stale: {a} - {b} is now {GAP} or more apart; drop it from ACCEPTED")
        bad += 1
    below = {u: merge(parts.values()) for u, parts in units.items() if u != "top"}
    nub = min(nub_tip(units["top"]["top"], units["mb"][f"sw{s}"]) for s in SWITCHES)
    plan = json.load(open("shell/flexures/plan.json"))
    for k, hinge in am.load("shell/flexures/hinges.3mf").items():
        p = plan[int(k.rsplit("_", 1)[1])]
        if hinge.bounding_box()[2] < nub - TOL:
            print(f"{k} {p['btn']}: reaches z {hinge.bounding_box()[2]:.3f}, below the nubs at {nub:.3f}")
            bad += 1
        pressed = press(hinge, p, TRAVEL)
        for u, m in below.items():
            static, low = am.dist(hinge, m, 1)[0], am.dist(pressed, m, 1)[0]
            if static < 0.5 - TOL or low < 0.3 - TOL:
                print(f"{k} {p['btn']} - {u}: static {static:.3f} (>= 0.5), pressed {low:.3f} (>= 0.3)")
                bad += 1
    print(f"{bad} reported")
    sys.exit(bad > 0)


if __name__ == "__main__":
    main()
