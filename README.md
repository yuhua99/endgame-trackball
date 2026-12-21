# Endgame Split

A split top/bottom shell and scroll wheels for the efog Endgame trackball. Reuses every stock PCB, FPC and screw.

## Differences from stock
- Top and bottom halves meet at a horizontal seam instead of the top wrapping over the bottom.
- PAW3395 or PMW3610: one bottom each, both sensors aimed at the ball centre (`tools/ball_table.md`).
- Thicker scroll wheels with a printed hex shaft, turning in PA12 plain bearings.
- Fits our own BTU (`btu/`) in place of the Rexroth units.

## Print
| Part | File | How |
|---|---|---|
| Top shell | `shell/top.3mf` | MJF PA12, heat-set inserts M2×3.5×2.5 |
| Bottom shell | `shell/bottom_<sensor>.3mf` | MJF PA12, screws tap straight in |
| Scroll wheel | `wheel/wheel.3mf` | MJF PA12, print two |
| BTU (optional) | `btu/ryecat_btu_top.3mf`, `btu/ryecat_btu_bottom.3mf` | Resin; `btu/ball_counter.3mf` counts its 1 mm balls |

FDM option: `shell/fdm_bottom_<sensor>.3mf` with the stock FDM cover `ref/original/FDM_shell.3mf` as the top; no inserts.

## Rebuild
```
uv run --project .agents/skills/am shell/bottom.py
uv run --project .agents/skills/am --with shapely shell/top.py
uv run --project .agents/skills/am wheel/wheel.py
uv run --project .agents/skills/am tools/check_assembly.py
```
