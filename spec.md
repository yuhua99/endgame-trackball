# Part specs

Dimensions of the parts we buy or reuse, with sources. Model geometry (positions, clearances) lives in the meshes, the KiCad files and `tools/assembly.py`, not here; Motherboard 3D lists where its mesh differs from the real board.

## Encoder board: stock efog `encoders-upgrade`
One per rear bottom corner, reused as is: `../endgame-trackball-hardware/encoders-upgrade/encoders_upgrade.kicad_pcb`.
- Board 24 × 9 × 1.6, R4 corners; KiCad board origin (134.774599, 96.202701). The EC05E footprint at (149.4128, 99.90109) is the scroll axis.
- 2 × M2 holes Ø2.1 at board-local (3.73, 2.57) and (20.9, 6.15) (KiCad u right, v down), 17.54 apart. Board window under the EC05E about 4.2 × 4.0.
- FPC connector JS AFH34-S08FIA-1H (8P 0.5 mm, stock pinout) at board-local (5.22, 6.72), turned 180°.
- `ref/encoders_upgrade_3d.3mf` is the source, ahead of its STEP: the `kicad-cli pcb export step --board-only` STEP has the bounding box as its outline (the Edge.Cuts has a 0.013 gap), 1.51 thickness and no M2 holes. The `.3mf` has the Edge.Cuts outline, 1.6 thickness, the M2 holes, and the EC05E and FPC connector as outline boxes (EC05E hex bore 1.75 across flats); its origin is the axis, y = −KiCad y.

## Encoder: Alps EC05E1220401
Source: Alps EC05E catalog drawings `ref/alps_ec05e_dimensions.png`, `ref/alps_ec05e_mounting.png`.
- Body 5.7 wide (7.6 over the lugs), 2.5 / 3.7 from the axis, 2.7 above the PCB.
- Hex shaft hole, 2.7 long: entry face 1.73 +0.05/0 across flats, far face 1.72 +0.03/−0.02.

## Ball transfer units: Rexroth KU-B8-OFK
Three carry the ball; modelled in `btu/ku_b8.py`. Bosch Rexroth R0530 108 10, sheet steel housing, no felt seal. Source: Bosch Rexroth catalogue R999000498 (2016-07), p. 12–13.
- Load ball dw 7.938; housing D 12.6 ±0.055; flange D1 17.0.
- Heights from the mounting face (the flange underside): ball top h 4.8 ±0.15, flange top a 1.9, cover lip top b 3.2. H 11.2 runs from the ball top to the housing bottom, so the housing ends 6.4 below the mounting face. The ball centre is h − dw/2 = 0.83 above the mounting face.
- The cover lip diameter is not dimensioned.
- Press-fit bore in 2 mm sheet steel: 12.57 +0.03.
- Load capacity C 130 N, C0 250 N.

## Motherboard switches: Omron D2LS-21
The 8 button switches on the motherboard (blue plunger, black cover in `ref/efog_bottom_assembled_angle.jpg`). The KiCad footprint is `SW-SMD_TC-5608-Y`, the same pad pattern. Source: Omron datasheet B122-E1, drawing in `ref/omron_d2ls_drawing.png`.
- Body 8.6 × 4.8, top 3.0 above the PCB (0.05 standoff); terminals 11.2 tip to tip, 1.4 wide.
- Plunger 1.0 (along the body) × 1.7, centre 3.16 from one body end: 1.14 off the footprint origin toward pad 1, on the line of the two Ø1.1 locating holes.
- Free position (FP) 3.5 ± 0.2 and operating position (OP) 3.2 ± 0.2 above the PCB; overtravel ≥ 0.1, movement differential ≤ 0.12; operating force 0.6 ± 0.2 N.

## Reset switch: XKB TS-1010-C-A
SW9 beside the USB-C, pushed sideways toward the front wall. Footprint `KEY-SMD_TX-1010-X-X` at (45.039326, 38.376839) in `../endgame-trackball-hardware/trackball.kicad_pcb` (rev10), not turned; the actuator points to KiCad −y (the front). Source: XKB drawing TS-1010-C-A (LCSC C692458, https://www.lcsc.com/datasheet/C692458.pdf) and the XKB TS-1010 series page (https://www.helloxkb.com/Home/Goods/goodsInfo/id/25.html).
- Body 4.70 ± 0.10 wide, 2.3 deep, 1.8 above the PCB (series page). Actuator 1.70 wide, 0.80 thick; its tip 3.50 ± 0.05 from the body back and 2.15 from the line of the two Ø0.5 locating pins (footprint y −0.32), so at footprint y −2.47.
- The actuator's height above the PCB is not dimensioned.
- Travel 0.15 ± 0.05; operating force 2.6 N (260 gf).

## Motherboard 3D
`ref/endgame_motherboard_3d.3mf` differs from the board we have:
- It is drawn from the rev10 KiCad; our board is rev7. The clashes this causes are in `ACCEPTED` in `tools/check_assembly.py`.
- Its reset switch SW9 (`mb_44` in `tools/assembly.py`) is a 4.5 × 4.5 box, not the TS-1010 shape.
- The `.3mf` is the source: its switches are the D2LS-21 model (`eccc697`) and its rear corners are cut to the KiCad outline (`01ac7c7`); the STEP beside it has neither. Converting the STEP again would undo both.

## Fasteners and magnets
Stock efog hardware, reused.
- Heat-set insert M2×3.5×2.5: OD 3.5, length 2.5.
- Magnet Ø4×2.

## M2 self-tap hole
Trilobe hole for an M2 screw tapping directly into MJF PA12, the profile of `trilobe()` in `shell/bottom_clean.py`: inscribed Ø1.4, outer Ø2.2. Reuse this profile wherever a screw taps into the shell.
