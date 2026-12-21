"""Rexroth KU-B8-OFK ball transfer unit (spec.md):
uv run --project .agents/skills/am ref/rexroth.py writes ref/rexroth.3mf: one unit, mounting face at z 0, the ball up +z.
"""
from pathlib import Path

import am
from am import CrossSection as Section, Manifold

DW, D, D1 = 7.938, 12.6, 17.0
H_BALL, H, A, B = 4.8, 11.2, 1.9, 3.2
LIP = (4.4, 3.5)  # cover lip radius at the flange top and at its own top, scaled from the catalogue drawing
CENTRE = H_BALL - DW/2


def unit():
    body = Section([[(0, H_BALL-H), (D/2, H_BALL-H), (D/2, 0), (D1/2, 0), (D1/2, A), (LIP[0], A), (LIP[1], B),
                     (0, B)]]).revolve(360)
    return body + Manifold.sphere(DW/2).translate([0, 0, CENTRE])


if __name__ == "__main__":
    part = unit()
    assert part.status().name == "NoError" and len(part.decompose()) == 1
    am.export({"rexroth": part}, Path(__file__).with_suffix(".3mf"))
