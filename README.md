# Endgame Split

A split top/bottom shell and scroll wheels for the efog Endgame trackball. Reuses every stock PCB, FPC and screw.

## Differences from stock
- Top and bottom halves meet at a horizontal seam instead of the top wrapping over the bottom.
- PAW3395 or PMW3610: one bottom each, both sensors aimed at the ball centre (`tools/ball_table.md`).
- Thicker scroll wheels with a printed hex shaft, turning in PA12 plain bearings.
- Fits our own BTU (`btu/`) in place of the Rexroth units.

## Print
MJF PA12, except:
- `shell/fdm_bottom_<sensor>.3mf`: FDM, with the stock FDM cover `ref/original/FDM_shell.3mf` as the top.
- `btu/`: SLA, with 1 mm and 6 mm balls.
