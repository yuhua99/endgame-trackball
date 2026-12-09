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

## Motherboard switches: Omron D2LS-21
The 8 button switches on the motherboard (blue plunger, black cover in `ref/efog_bottom_assembled_angle.jpg`). The KiCad footprint is `SW-SMD_TC-5608-Y`, the same pad pattern. Source: Omron datasheet B122-E1, drawing in `ref/omron_d2ls_drawing.png`.
- Body 8.6 × 4.8, top 3.0 above the PCB (0.05 standoff); terminals 11.2 tip to tip, 1.4 wide.
- Plunger 1.0 (along the body) × 1.7, centre 3.16 from one body end: 1.14 off the footprint origin toward pad 1, on the line of the two Ø1.1 locating holes.
- Free position (FP) 3.5 ± 0.2 and operating position (OP) 3.2 ± 0.2 above the PCB; overtravel ≥ 0.1, movement differential ≤ 0.12; operating force 0.6 ± 0.2 N.

## Motherboard 3D
`ref/endgame_motherboard_3d.3mf` differs from the board we have:
- It is drawn from the rev10 KiCad; our board is rev7. The clashes this causes are in `ACCEPTED` in `tools/check_assembly.py`.
- The `.3mf` is the source: its switches are the D2LS-21 model (`eccc697`) and its rear corners are cut to the KiCad outline (`01ac7c7`); the STEP beside it has neither. Converting the STEP again would undo both.

## Fasteners and magnets
Stock efog hardware, reused.
- Heat-set insert M2×3.5×2.5: OD 3.5, length 2.5.
- Magnet Ø4×2.

## M2 self-tap hole
Trilobe hole for an M2 screw tapping directly into MJF PA12, the profile of the BTU-base screw holes in `shell/bottom_case.3mf`: inscribed Ø1.4, outer Ø2.2. Reuse this profile wherever a screw taps into the shell.
