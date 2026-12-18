"""PAW3395DM-T6QU on efog's paw3395-bb board: uv run --project .agents/skills/am sensor/paw3395.py.

Chip: the stock board's package model (efog's KiCad uses PMW3360.step); it matches the PAW3395 datasheet: top 9.81
above the navigation surface, lead frame 0.70 under it, 16.20 x 9.10 body, 10.90 at the lead shoulders, 1.52 past pin 1.
"""
import am
from board import build

am.export(build("paw3395"), "sensor/paw3395.3mf")
