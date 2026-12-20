"""Build the FDM bottom tray for the stock efog cover (ref/original/FDM_shell.3mf), one per sensor:
uv run --project .agents/skills/am shell/fdm_bottom.py [paw3395 | pmw3610 ...].

The stock tray keeps its floor, holes, wheel corners, rear keys, front posts and blocks; its BTU cups with their
motherboard posts, sensor mounts, side walls, ribs and ball-opening flange give way to bottom.py's.
"""
import sys
from pathlib import Path

import am
from am import CrossSection as Section, Manifold

from bottom import (BOARDS, FLOOR, MB_HOLES, MB_POST_R, battery_rim, box, btu_cuts, btu_seats, pilots, post, rails,
                    sensor_mounts)

STOCK = Path(__file__).resolve().parents[1] / "ref/original/FDM_bottom.3mf"
REPLACED_Y = (-45, 20)
FILLED = ((-18.69, 9.11), (18.49, 9.34), (0.02, -31.26), (-18.88, -19.94), (11.38, -27.53),
          (-25.83, -24.10), (25.83, -24.10))


def holds(part, point):
    x, y = point
    _, _, z0, _, _, z1 = part.bounding_box()
    return not (part ^ Manifold.cube([.02, .02, z1-z0+2]).translate([x-.01, y-.01, z0-1])).is_empty()


def tray():
    stock = am.load(STOCK)["FDM_bottom_0"]
    x0, y0, base, x1, y1, top = stock.bounding_box()
    floor = stock ^ box(x0-1, x1+1, y0-1, y1+1, base-1, FLOOR)
    solid = floor.project().extrude(FLOOR-base).translate([0, 0, base])
    inner = floor.project().offset(-.05).extrude(FLOOR-base-.02).translate([0, 0, base+.01])
    fill = [r.project().offset(.05) for r in (inner - floor).decompose() if any(holds(r, p) for p in FILLED)]
    fill = solid ^ Section.batch_boolean(fill, am.OpType.Add).extrude(FLOOR-base+2).translate([0, 0, base-1])
    features = (stock - box(x0-1, x1+1, y0-1, y1+1, base-1, FLOOR+.01)).decompose()
    kept = [f for f in features if not REPLACED_Y[0] <= f.bounding_box()[1] <= REPLACED_Y[1]]
    plan = Manifold.batch_boolean(kept, am.OpType.Add).project().offset(.05)
    return floor + fill + (stock ^ plan.extrude(top-FLOOR+1).translate([0, 0, FLOOR-.01]))


def shell(name):
    case = tray()
    base = case.bounding_box()[2]
    posts = Manifold.batch_boolean([post(center, MB_POST_R) for center in MB_HOLES[1:]], am.OpType.Add) - battery_rim()
    case = case + posts + rails() + btu_seats(name) - btu_cuts() - pilots()
    return sensor_mounts(case, name).trim_by_plane([0, 0, 1], base)


if __name__ == "__main__":
    for name in sys.argv[1:] or BOARDS:
        case = shell(name)
        assert case.status().name == "NoError" and len(case.decompose()) == 1
        am.export({f"fdm_bottom_{name}": case}, Path(__file__).with_name(f"fdm_bottom_{name}.3mf"))
