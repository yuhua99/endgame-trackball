"""Compare the exported bottom shell with the working assembly, in mm."""
import sys
from pathlib import Path

import am
import numpy as np

from assembly import load

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shell"))
from bottom_clean import BASE, FRONT_GROOVE, MB_HOLES, REAR_GROOVE
from top_blank import SPLIT

FLOOR_X, FLOOR_Y, SECTION_Y = 37, 0, 20.1
WALL_Z = 2.1


def dimensions(part):
    x0, y0, z0, x1, y1, z1 = part.bounding_box()
    floor, = am.line(part, x=FLOOR_X, y=FLOOR_Y)
    spans = am.line(part, y=SECTION_Y, z=WALL_Z)
    left, right = spans[0], spans[-1]
    return np.array([x1-x0, y1-y0, z1-z0, floor[1]-floor[0],
                     left[1]-left[0], right[1]-right[0]])


def floor_features(part, centers):
    for cx, y in centers:
        spans = am.line(part, y=y+.01, z=BASE+.01)
        for x in (-cx, cx):
            i, = [i for i, (a, b) in enumerate(spans) if a < x < b]
            a, b = spans[i]
            assert 0 < i < len(spans)-1 and 11 < b-a < 13, (x, y, spans)
            outer = spans[i+1][0]-spans[i-1][1]
            base = am.line(part, x=x, y=y)[0][0]
            bottom = am.line(part, x=(a+spans[i-1][1])/2, y=y)[0][0]
            print("ring center, OD, ID, depth", np.round([(a+b)/2, y, outer, b-a, bottom-base], 3))
    for z in (BASE+.01, -1.61, -.21):
        holes = []
        for p in part.slice(z).to_polygons():
            lo, hi = p.min(0), p.max(0)
            center = (lo+hi)/2
            if (27 < hi[0]-lo[0] < 55
                    or np.linalg.norm(center-[0, -41]) < 3
                    or np.linalg.norm([abs(center[0])-26, center[1]-15]) < 3):
                holes.append(np.r_[center, hi-lo])
        print(f"z={z} center and span", np.round(holes, 3))
    for x in (0.01, 20, 23.74):
        rim = am.line(part, x=x, z=-.21)[-2:]
        print("battery rim", x, np.round([rim[0][1], rim[1][0]], 3))
    for x, y in ((.01, 32), (24.2, 35.25), (26, 32), (24, -40.2)):
        a, b = am.line(part, x=x, y=y)[0]
        print("floor", x, y, "underside, thickness", np.round([a, b-a], 3))


if __name__ == "__main__":
    units = load()
    old = am.load("shell/bottom_case.3mf")["bottom_case_0"]
    new = am.load("shell/bottom_clean.3mf")["bottom_clean"]
    assert new.status().name == "NoError" and len(new.decompose()) == 1
    stock = am.load("ref/original/FDM_bottom.3mf")["FDM_bottom_0"]
    for label, part in [("stock", stock), ("current", old), ("clean", new)]:
        print(label)
        stock_centers = ((30.38491, 35.25), (30, -40.2))
        floor_features(part, (FRONT_GROOVE, REAR_GROOVE) if label == "clean" else stock_centers)
    board = units["mb"]["mb"]
    for label, part in [("stock", stock), ("current", old), ("clean", new)]:
        for x, y in MB_HOLES:
            top = am.line(part, x=x+.01, y=y-2.3)[-1][1]
            spans = am.line(part, y=y+.01, z=10)
            bore = [c-b for (_, b), (c, _) in zip(spans, spans[1:]) if b < x < c]
            print(label, "mb seat", (x, y), "top", round(top, 3), "pilot span", np.round(bore, 3))
        walls = [s for s in am.line(part, y=4.01, z=12.4) if abs(s[0]) < 36]
        print(label, "locators", np.round(walls, 3), "board", np.round(am.line(board, y=4.01, z=12.4), 3))
        print(label, "board gap", am.dist(part, board, 1))
    print("width, length, overall height, floor, left wall, right wall")
    print("current", dimensions(old).round(4))
    print("clean  ", dimensions(new).round(4))
    for z in (-2.39, -2.35, -2, -1.5, .1, 1):
        before = old.slice(z).hull()
        after = new.slice(z).hull()
        print(f"z={z}: outline added {(after-before).area():.4f} mm²,"
              f" removed {(before-after).area():.4f} mm²")
    top = units["top"]["top"]
    for label, part in [("current", old), ("clean", new)]:
        print(label, "top overlap (mm³)", (part ^ top).volume())
        lip = part.trim_by_plane([0, 0, 1], SPLIT+.01)
        print(label, "above split to top (gap, overlap)", am.dist(lip, top, 1))
        for side in ("L", "R"):
            wheel = units[f"wheel{side}"][f"wheel{side}"]
            print(label, side, "wheel (gap, overlap)", am.dist(part, wheel, 1))
    for unit in ("mb", "sensor", "encL", "encR"):
        for name, part in units[unit].items():
            overlap = (new ^ part).volume()
            if overlap > 1e-6:
                print(name, "overlap mm³ current, clean", (old ^ part).volume(), overlap)
    am.dfm(new)
