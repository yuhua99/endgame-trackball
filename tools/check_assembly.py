"""Interference check of the assembled trackball (tools/assembly.py).

Reports every pair of parts from different units closer than GAP mm that ACCEPTED does not cover, and every
label of a source mesh that does not read back as one body (am.load raises on one that is not NoError), every top-shell hinge
closer than 0.5 to a part below it, or 0.3 with its button pressed by TRAVEL, and every hinge reaching
below the lowest switch nub. Check all eight nubs for 0.2 preload. Exit status 1 on any finding.
--curve uses shell/curve_flexures/ instead of shell/flexures/, checks both wheels lifted 0.2 and measures
wheel clearance to the moving leaves; the fixed roots are checked as part of the top shell.

    uv run --project .agents/skills/am tools/check_assembly.py [--curve]
"""
import argparse
import itertools
import json
import sys

import am
import numpy as np
from assembly import SWITCHES, load, merge, shell_sources

GAP = 0.6
TOL = 0.01
TRAVEL = 0.3  # button travel until the nub, preloaded 0.2 on the plunger, sits on the switch body

# (part, part): (gap at least mm, overlap at most mm3, why); {s} stands for both sides, R and L.
ACCEPTED = {
    ("bottom", "top"): (0, 0, "the shells meet at the split"),
    ("bottom", "mb"): (0, 0, "motherboard on its supports"),
    ("bottom", "sensor{s}"): (0.0057, 0, "sensor PCB on its seat"),
    ("bottom", "pcb{s}"): (0, 0, "stock encoder board flat on the floor"),
    ("bottom", "enc{s}"): (0.3, 0, "shell bridge (lower wheel bearing) over the EC05E"),
    ("bottom", "wheel{s}"): (0, 0, "wheel web rests on the shell bridge (thrust face); hub runs in its bore"),
    ("top", "wheel{s}"): (0.1, 0, "upper shaft runs in the bearing-post hole"),
    ("mb", "wheel{s}"): (0.4, 0, "wheel runs under the motherboard"),
    ("enc{s}", "wheel{s}"): (0.025, 0, "hex shaft in the EC05E hex hole"),
    ("bottom", "chip{s}"): (0.31, 0, "PAW3395 chip over its recess"),
    ("bottom", "sensor_3"): (0.3586, 0, "sensor-board part over the recess; the stock bottom overlaps it"),
    ("bottom", "sensor_9"): (0.4187, 0, "sensor-board part over the recess; the stock bottom overlaps it"),
    ("bottom", "sensor_15"): (0.2437, 0, "sensor-board part over the recess; the stock bottom overlaps it"),
    ("bottom", "sensor_17"): (0.5846, 0, "sensor-board part; stock the same"),
    ("bottom", "sensor_21"): (0.2295, 0, "sensor-board part; stock the same"),
    **{("top", f"sw{i}"): (0, 0.34, "nub 0.2 into the plunger: every button preloaded 0.2, user decision")
       for i in (9, 20, 28, 35, 63, 66)},
    **{("top", f"sw{i}"): (0, 0.2275, "side-low nub, narrower than the plunger, 0.2 into it: preload, user decision")
       for i in (65, 70)},
    ("top", "mb_44"): (0.52, 0, "reset-tongue pad 0.3 from the TS-1010 actuator tip; mb_44 is a box deeper than the real switch"),
    ("mb", "sensorL"): (0, 0.0442, "sensor PCB edge 0.08-0.09 into the motherboard underside; stock the same, accepted"),
    ("mb", "sensorR"): (0, 0.0219, "sensor PCB edge 0.08-0.09 into the motherboard underside; stock the same, accepted"),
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
    parser = argparse.ArgumentParser()
    parser.add_argument("--curve", action="store_true", help="use the new C shell, flexures and wheels")
    curve = parser.parse_args().curve
    folder = "shell/curve_flexures" if curve else "shell/flexures"
    units = load(curve=curve)
    hinges = am.load(f"{folder}/hinges.3mf")
    bad = 0
    for parts in (hinges, *(am.load(path) for path in shell_sources(curve))):
        for label, m in parts.items():
            if len(m.decompose()) != 1:
                print(f"read-back {label}: {len(m.decompose())} bodies")
                bad += 1
    limits = ACCEPTED.copy()
    if curve:
        for s in SWITCHES:
            limits["top", f"sw{s}"] = (0, .34, "full plunger face preloaded 0.2 by the round C nub")
    seen = set()
    for a, b, gap, overlap in pairs(units):
        key = (a, b) if (a, b) in limits else (b, a)
        seen.add(key)
        ok = limits.get(key)
        if not ok or gap < ok[0] - TOL or overlap > ok[1] + TOL:
            print(f"{a} - {b}: gap {gap:.3f}, overlap {overlap:.4f} mm3" + (f" (accepted {ok[0]} / {ok[1]})" if ok else ""))
            bad += 1
    for a, b in limits.keys() - seen:
        print(f"stale: {a} - {b} is now {GAP} or more apart; drop it from ACCEPTED")
        bad += 1
    if curve:
        for name in ("wheelR", "wheelL"):
            units[name][name] = units[name][name].translate([0, 0, .2])
        for a, b, gap, overlap in pairs(units):
            if not (a.startswith("wheel") or b.startswith("wheel")):
                continue
            if overlap > 1e-6 or ("mb" in (a, b) and gap < .2 - TOL):
                print(f"lifted {a} - {b}: gap {gap:.3f}, overlap {overlap:.6f} mm3")
                bad += 1
    below = {u: merge(parts.values()) for u, parts in units.items() if u != "top"}
    tips = []
    for s in SWITCHES:
        switch = units["mb"][f"sw{s}"]
        tip = nub_tip(units["top"]["top"], switch)
        tips.append(tip)
        preload = switch.bounding_box()[5] - tip
        if abs(preload - .2) > TOL:
            print(f"sw{s}: preload {preload:.3f} (expected 0.2)")
            bad += 1
    nub = min(tips)
    with open(f"{folder}/plan.json") as source:
        plan = json.load(source)
    if curve and (len(hinges) != 32 or hinges.keys() != plan.keys()):
        raise ValueError("expected 32 matching C hinges and plans")
    for k, hinge in hinges.items():
        p = plan[k] if curve else plan[int(k.rsplit("_", 1)[1])]
        if hinge.bounding_box()[2] < nub - TOL:
            print(f"{k} {p['btn']}: reaches z {hinge.bounding_box()[2]:.3f}, below the nubs at {nub:.3f}")
            bad += 1
        pressed = press(hinge, p, TRAVEL)
        if curve:
            # The fixed root in the bearing is checked with the shell, not as a moving leaf.
            normal = np.r_[np.subtract(p["eb"], p["ef"]) / p["free"], 0]
            plane = normal[:2] @ p["ef"]
            moving = hinge.trim_by_plane(normal, plane)
            lowered = pressed.trim_by_plane(normal, plane)
        for u, m in below.items():
            a, b = (moving, lowered) if curve and u.startswith("wheel") else (hinge, pressed)
            static, low = am.dist(a, m, 1)[0], am.dist(b, m, 1)[0]
            if static < 0.5 - TOL or low < 0.3 - TOL:
                print(f"{k} {p['btn']} - {u}: static {static:.3f} (>= 0.5), pressed {low:.3f} (>= 0.3)")
                bad += 1
    print(f"{bad} reported")
    sys.exit(bad > 0)


if __name__ == "__main__":
    main()
