"""C-Hinge-14. Each pair shares a direction; roots give x, y, signed run and start offset."""
import am
import numpy as np

from top_blank import box, cylinder

BASE = 16.63
WIDTH = 1.0
THICK = .7
POST_R = 1.0
PAIRS = [
    ((.13, 1), (5.8, 19.95, 18.1, -.45), (12.8, 41.6, -17.3, -.45)),
    ((.046, 1), (20.79, 14.94, 18.4, -1.56), (24.28, 41.55, -18.4, -.45)),
    ((.52, 1), (30.25, -6.4, 15.3, 0), (42.95, 13.3, -16.7, -.45)),
    ((1, .80), (22, 13.8, 17.32, .92), (42.95, 27.95, -17.1, -.45)),
    ((-.375, -1), (30.58, -7.4, 17.5, 0), (28.92, -38.18, -16.2, -.45)),
    ((.142, 1), (41.21, -7.15, -24.6, -.45), (34.58, -39.33, 24.7, -1.35)),
    ((1, 0), (0, -35.96, 21.52, .25), (30.1, -42.54, -23.46, -.45)),
    ((1, 0), (0, -44.55, 22.9, .25), (30.98, -46.57, -24.05, -.45)),
]


def hinges(frame, buttons):
    leaves, plan = {}, {}
    for i, (direction, first, second) in enumerate(PAIRS):
        for j, (x, y, run, start) in enumerate((first, second)):
            delta = np.array(direction) * run
            length = np.linalg.norm(delta)
            axis = delta / length
            tip = np.array([x, y]) + delta
            angle = np.degrees(np.arctan2(delta[1], delta[0]))
            beam = box(start, length, -WIDTH/2, WIDTH/2, 0, THICK)
            beam = beam.rotate([0, 0, angle]).translate([x, y, BASE])
            surface = am.line(buttons, x=tip[0], y=tip[1])[-1][1]
            post = cylinder(*tip, POST_R, BASE, surface-.85)
            joint = (beam ^ frame).translate([-x, -y, 0]).rotate([0, 0, -angle])
            assert joint.volume() > 0 and len(joint.decompose()) == 1
            assert (post ^ buttons).volume() > 0
            free = length - joint.bounding_box()[3] - POST_R
            assert free >= 12
            leaf = beam + post
            for side, sign in (("R", 1), ("L", -1)):
                name = f"{2*i+j}{side}"
                leaves[name] = leaf if sign == 1 else leaf.mirror([1, 0, 0])
                plan[name] = {
                    "btn": f"{i//2}{side}",
                    "eb": ((tip - axis*POST_R)*[sign, 1]).tolist(),
                    "ef": ((tip - axis*(POST_R+free))*[sign, 1]).tolist(),
                    "free": free,
                }
    return leaves, plan
