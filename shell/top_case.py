"""Generate the top case and the individual hinges used by check_assembly.py."""
import json
from pathlib import Path

import am
import numpy as np
from am import Manifold

SHELL = Path(__file__).parent
Z, WIDTH, THICKNESS, RADIUS = 16.95, 1.0, 0.7, 1.0

# Each pair: common direction, then (frame end, signed direction multiplier) twice.
PAIRS = {
    "top": [
        ((0.135, 1), ((4.4, 19.45), 17.75), ((13.5, 45.4), -21.75)),
        ((0.18, 1), ((16.9, 12.5), 19.75), ((25.5, 45.4), -21.54)),
    ],
    "side_up": [
        ((6, 17), ((31.7, -8), 0.9), ((42.6, 15.15), -1.1)),
        ((1, 0.5), ((22.6, 20.6), 15.6), ((43, 21.4), -15)),
    ],
    "side_low": [
        ((7.5, -16), ((30, -8), 0.92), ((42.7, -28), -1.025)),
        ((1, -0.3125), ((20, -24.6), 16), ((43, -35), -16.32)),
    ],
    "bottom": [
        ((0.9, 1), ((0.8, -49), 12), ((15, -29.5), -13.1)),
        ((1, -3.4), ((16.3, -28.25), 4.35), ((25.05, -49), -4.25)),
    ],
}


def leaf(frame, base, root, delta):
    length = np.linalg.norm(delta)
    axis = delta / length
    angle = np.degrees(np.arctan2(*delta[::-1]))
    beam = Manifold.cube([length, WIDTH, THICKNESS]).translate([0, -WIDTH / 2, Z])
    beam = beam.rotate([0, 0, angle]).translate([*root, 0])
    if root[0] > 42 and abs(axis[0]) < 0.5:
        # Close the acute slot at the side wall up to a 0.6 mm opening.
        normal = np.array([abs(axis[1]), -axis[0] * np.sign(axis[1])])
        depth = (root[0] + normal[0] * WIDTH / 2 - 41.4) / -axis[0]
        corner = root + depth * axis
        outer = corner + normal * ((42.1 - corner[0]) / normal[0])
        beam += Manifold.hull_points([[*xy, z] for xy in (root, corner, outer)
                                      for z in (Z, Z + THICKNESS)])
    tip = root + delta
    top = am.line(base, x=tip[0], y=tip[1])[-1][1] - 0.8
    post = Manifold.cylinder(top - Z, RADIUS).translate([*tip, Z])
    joint = beam ^ frame
    assert len(joint.decompose()) == 1 and (post ^ base).volume() > 0 and (post ^ frame).is_empty()
    depth = joint.translate([-root[0], -root[1], 0]).rotate([0, 0, -angle]).bounding_box()[3]
    eb = tip - RADIUS * axis
    ef = root + depth * axis
    free = length - RADIUS - depth
    assert free >= 12
    return beam + post, eb, ef, free


def main():
    base = am.load(SHELL / "top_case_base.3mf")["top_case_0"]
    frame = max(base.decompose(), key=lambda m: m.volume())
    hinges, plan = {}, []
    for name, pairs in PAIRS.items():
        for direction, first, second in pairs:
            for root, scale in (first, second):
                delta = np.array(direction) * scale
                shape, eb, ef, free = leaf(frame, base, root, delta)
                for side, sign in (("R", 1), ("L", -1)):
                    hinges[f"hinge_{len(plan)}"] = shape if sign == 1 else shape.mirror([1, 0, 0])
                    plan.append(dict(btn=name + side, eb=(eb * [sign, 1]).tolist(),
                                     ef=(ef * [sign, 1]).tolist(), free=free))
    case = Manifold.batch_boolean([base, *hinges.values()], am.OpType.Add)
    assert case.status().name == "NoError" and len(case.decompose()) == 1
    am.export({"top_case_0": case}, SHELL / "top_case.3mf")
    am.export(hinges, SHELL / "flexures/hinges.3mf")
    (SHELL / "flexures/plan.json").write_text(json.dumps(plan, indent=1) + "\n")


if __name__ == "__main__":
    main()
