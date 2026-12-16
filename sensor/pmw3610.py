"""PMW3610DM-SUDU board with its LM18-LSI lens: uv run --project .agents/skills/am sensor/pmw3610.py.

Chip: 16.20 x 9.10 body, top 9.05 above the navigation surface (PMW3610DM-SUDU datasheet).
Lens: 12.90 x 8.25 body, 4.20 high without its guide posts (LM18-LSI datasheet).
"""
import am
from board import build

am.export(build("pmw3610", (16.20, 9.10, 9.05), (12.90, 8.25, 4.20)), "sensor/pmw3610.3mf")
