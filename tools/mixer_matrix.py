"""Firmware mixer matrices for both sensors: uv run --project .agents/skills/am tools/mixer_matrix.py

The two DTS blocks per sensor are alternatives; the current position-only mixer supports neither.
Inputs are driver dx, dy with the axis signs per side (SIGNS) inferred from the red ball log with the stock PMW3610
boards; the PAW3395 uses the same signs, unverified. Each optical axis meets the ball at its south-facing normal -axis.
Sum both matrix outputs and divide by 1024. Rows are top motion right, down,
and (3x2 only) counterclockwise twist in equivalent equatorial counts.
The 2x2 pair averages independent estimates assuming zero twist.
The 3x2 pair splits one joint least-squares estimate across both sensors.
"""
import numpy as np

import layout
from sensor_board import BOARDS

SCALE = 1024
SIGNS = {"L": (1, -1), "R": (-1, 1)}


def projections(name):
    rotation_axes = np.eye(3)[[1, 0, 2]]
    for side, (_, axis) in layout.optical(name).items():
        yield (layout.pose(name, side)[:, :2]*SIGNS[side]).T @ np.cross(rotation_axes, -axis).T


def emit(label, matrices):
    print(f"/* {label}, row-major, scale {SCALE} */")
    for i, matrix in enumerate(matrices, 1):
        values = np.rint(matrix.flatten()*SCALE).astype(int)
        cells = " ".join(f"({v})" if v < 0 else str(v) for v in values)
        print(f"sensor{i}-matrix = <{cells}>;")


if __name__ == "__main__":
    for name in BOARDS:
        pair = list(projections(name))
        emit(f"{name} 2x2 pointer", [np.linalg.inv(p[:, :2])/2 for p in pair])
        emit(f"{name} 3x2 pointer + twist", np.hsplit(np.linalg.pinv(np.vstack(pair)), 2))
