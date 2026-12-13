"""Generate the button design blank: uv run --project .agents/skills/am --with shapely shell/top_blank.py"""
from pathlib import Path

import am
import numpy as np
from am import Manifold

from top_case import flatten_sides

SHELL = Path(__file__).parent
TOP = 20.3
UNDERSIDE = 18.3
RIM = 1.6


def blank(frame):
    sides = Manifold.cube([84, 9, 7], True).translate([0, -8, 17])
    lower = frame.trim_by_plane([0, 0, -1], -UNDERSIDE) - sides
    wall, _, left, right, *_ = sorted(lower.decompose(), key=lambda b: -b.volume())
    wall -= Manifold.cube([8, 5, 2], True).translate([0, 38.45, 18])

    outline = frame.slice(16.9).hull().simplify(.001)

    def layer(inset, z):
        edge = outline.offset(-inset).to_polygons()[0]
        return np.c_[edge, np.full(len(edge), z)]

    skirt = Manifold.hull_points(np.vstack([layer(.04, 16.5), layer(0, UNDERSIDE)]))
    skirt -= outline.offset(-1.2).extrude(4).translate([0, 0, 16])
    deck = outline.extrude(TOP - RIM - UNDERSIDE).translate([0, 0, UNDERSIDE])
    layers = [layer(RIM * (1 - np.cos(a)), TOP - RIM + RIM * np.sin(a))
              for a in np.linspace(0, np.pi / 2, 25)]
    lid = Manifold.hull_points(np.vstack(layers))
    usb = Manifold.cube([16, 5, 2.3]).translate([-8, 46, 16.4]) - frame
    cover = (skirt + deck + lid) - usb

    core = Manifold.cylinder(TOP - 16.8, 27.05, circular_segments=360).translate([0, -6.9, 16.8])
    bore = max((core - frame).decompose(), key=lambda b: b.volume())
    ring = Manifold.cylinder(UNDERSIDE - 16.8, 27.55, circular_segments=360).translate([0, -6.9, 16.8])
    return Manifold.batch_boolean([wall, left, right, cover, ring], am.OpType.Add) - bore


if __name__ == "__main__":
    base = am.load(SHELL / "top_case_base.3mf")["top_case_0"]
    frame = max(base.decompose(), key=lambda b: b.volume())
    case = blank(flatten_sides(frame))
    assert case.status().name == "NoError" and len(case.decompose()) == 1
    am.export({"blank": case}, SHELL / "top_blank.3mf")
