"""PMW3610DM-SUDU on efog's pmw3610_bb board: uv run --project .agents/skills/am sensor/pmw3610.py.

Chip: PMW3610 in board.py, from the PMW3610DM-SUDU outline drawing: top 9.05 above the navigation surface, the lead
frame on the LM18-LSI posts at 8.35.
"""
import am
from board import build

am.export(build("pmw3610"), "sensor/pmw3610.3mf")
