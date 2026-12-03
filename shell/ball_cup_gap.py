"""Rebuild the -X ball-cup wall beside the bottom-left button (x -19.9..-11.2, y -30.8..-23.5) from its +X mirror.

The 6186b59 refit left faces there that OCCT meshes with a 0.21 mm hole at (-14.5, -28.1, 13.2), so every
STL of the top shell was open; the +X side has the same geometry (probe sym) and meshes closed.
Usage: cad run shell/ball_cup_gap.py IN.step OUT.step
"""
import sys
import time
from pathlib import Path

import build123d as bd
from OCP.BRepAlgoAPI import BRepAlgoAPI_Check

sys.path.insert(0, str(Path(__file__).parent / "skin" / "g1"))
from rib_junction import boolean

K_X, K_Y, K_Z = (-19.9, -11.2), (-30.8, -23.5), (11.6, 14.4)
T0 = time.time()


def log(*a):
    print(f"{time.time() - T0:7.1f}s", *a, flush=True)


def box(xs):
    return bd.Pos(sum(xs) / 2, sum(K_Y) / 2, sum(K_Z) / 2) * bd.Box(xs[1] - xs[0], K_Y[1] - K_Y[0], K_Z[1] - K_Z[0])


def rebuild(frame):
    mirrored = boolean("common", frame, box((-K_X[1], -K_X[0]))).mirror(bd.Plane.YZ)
    out = boolean("fuse", boolean("cut", frame, box(K_X)), mirrored)
    log(f"frame: {frame.volume:.4f} -> {out.volume:.4f} mm3, {len(out.solids())} solid(s)")
    assert len(out.solids()) == 1
    return out.solids()[0]


def main(src, dst):
    solids = list(bd.import_step(src).solids())
    log(f"{len(solids)} solids read")
    i = max(range(len(solids)), key=lambda k: solids[k].volume)
    solids[i] = rebuild(solids[i])
    assert BRepAlgoAPI_Check(solids[i].wrapped, True, True).IsValid()
    log("BRepAlgoAPI_Check: valid")
    bd.export_step(bd.Compound(solids), dst)
    log("written", dst)


if __name__ == "__main__":
    main(*sys.argv[1:3])
