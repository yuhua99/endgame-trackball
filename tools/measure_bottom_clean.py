"""Compare the exported bottom shell with the working assembly, in mm."""
import am
import numpy as np

from assembly import load

FLOOR_X, SECTION_Y = 34.1, 20.1
WALL_Z = 2.1


def dimensions(part):
    x0, y0, z0, x1, y1, z1 = part.bounding_box()
    floor, = am.line(part, x=FLOOR_X, y=SECTION_Y)
    left, right = am.line(part, y=SECTION_Y, z=WALL_Z)
    return np.array([x1-x0, y1-y0, z1-z0, floor[1]-floor[0],
                     left[1]-left[0], right[1]-right[0]])


if __name__ == "__main__":
    old = load()["bottom"]["bottom"]
    new = am.load("shell/bottom_clean.3mf")["bottom_clean"]
    assert new.status().name == "NoError" and len(new.decompose()) == 1
    print("width, length, overall height, floor, left wall, right wall")
    print("current", dimensions(old).round(4))
    print("clean  ", dimensions(new).round(4))
    for z in (-2.39, -2.35, -2, -1.5, .1, 1):
        before = old.slice(z).hull()
        after = new.slice(z).hull()
        print(f"z={z}: outline added {(after-before).area():.4f} mm²,"
              f" removed {(before-after).area():.4f} mm²")
    am.dfm(new)
