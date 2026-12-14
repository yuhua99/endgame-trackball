"""Parametric bottom shell. Run with uv run --project .agents/skills/am shell/bottom_clean.py."""
from pathlib import Path

import am
import numpy as np
from am import Manifold

from top_blank import SPLIT, WALL, outline

FLOOR = -.2
BASE = FLOOR - 2.2
EDGE_R = 1.2
BEVEL = .6


def shell():
    levels = [(EDGE_R*(1-np.sin(a)), BASE+EDGE_R*(1-np.cos(a)))
              for a in np.linspace(0, np.pi/2, 25)]
    levels.extend([(0, SPLIT-BEVEL), (BEVEL, SPLIT)])
    rings = []
    for inset, z in levels:
        edge = outline(inset).to_polygons()[0]
        rings.append(np.c_[edge, np.full(len(edge), z)])
    outside = Manifold.hull_points(np.vstack(rings))
    cavity = outline(WALL).extrude(SPLIT-FLOOR+.01).translate([0, 0, FLOOR])
    return outside - cavity


if __name__ == "__main__":
    case = shell()
    assert case.status().name == "NoError" and len(case.decompose()) == 1
    am.export({"bottom_clean": case}, Path(__file__).with_suffix(".3mf"))
