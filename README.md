# Endgame Trackball replacement shell

A replacement shell for the efog Endgame trackball. It takes the stock PCBs as they are: motherboard, sensor boards, scroll-wheel encoder boards and their FPCs. Only the top shell, bottom shell and scroll wheels are new.

## Features
- Two sensor versions, PAW3395 and PMW3610, each with its own bottom shell.
- Sensors aimed at the ball centre: on the stock shell the optical axes miss the ball centre; here both sensor boards are placed so each axis passes through it. `sensor/ball_table.md` lists the sensor position and angles for each ball size.
- Takes Rexroth KU-B8 ball transfer units, or our own BTU (`btu/`), a drop-in replacement for the Rexroth units.
- Stock scroll wheels at the two rear corners, running in PA12 plain bearings in the shell instead of MR63ZZ ball bearings.
- Top-shell buttons on printed flexure hinges.
- FDM version: the stock efog FDM bottom tray with our BTU cups, sensor mounts and rails in place of its own, for the stock FDM cover. The stock tray's other parts (floor, holes, scroll-wheel corners, front motherboard posts) are kept as they are.

## Files
| File | Part |
|---|---|
| `shell/top.3mf` | Top shell |
| `shell/bottom_paw3395.3mf` | Bottom shell, PAW3395 |
| `shell/bottom_pmw3610.3mf` | Bottom shell, PMW3610 |
| `shell/fdm_bottom_paw3395.3mf` | FDM bottom tray, PAW3395 (stock FDM cover) |
| `shell/fdm_bottom_pmw3610.3mf` | FDM bottom tray, PMW3610 (stock FDM cover) |
| `wheel/wheel.3mf` | Scroll wheel (print two) |
| `btu/ryecat_btu_top.3mf`, `btu/ryecat_btu_bottom.3mf` | Our BTU |
| `btu/ball_counter.3mf` | Plate for counting the BTU's 1 mm balls |

## Printing and assembly
- Shells and wheels: MJF PA12 (JLCPCB).
- FDM version: print an FDM bottom tray and use the stock efog FDM cover (`ref/original/FDM_shell.3mf`) as the top. No heat-set inserts in the tray.
- Our BTU: resin print.
- Only the top shell takes heat-set inserts (M2×3.5×2.5); the bottom shell's screws tap straight into the plastic.
- All other hardware is the stock efog hardware.
