"""PAW3395DM-T6QU board with its L0AE-LSI1 lens: uv run --project .agents/skills/am sensor/paw3395.py.

Chip: 16.20 x 9.10 body, top 9.81 above the navigation surface (PAW3395 datasheet).
Lens: no public drawing; the box is the assembled solution size 16.80 x 10.90, from the lens
reference plane up to the PCB.
"""
import am
from board import build

am.export(build("paw3395", (16.20, 9.10, 9.81), (16.80, 10.90, None)), "sensor/paw3395.3mf")
