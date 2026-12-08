# Part specs

Dimensions of the parts we buy or reuse, with sources. Model geometry (positions, clearances) lives in the meshes and KiCad files, not here; Motherboard 3D lists where its mesh differs from the real board.

## Encoder board: stock efog `encoders-upgrade`
One per rear bottom corner, reused as is: `../endgame-trackball-hardware/encoders-upgrade/encoders_upgrade.kicad_pcb`.
- Board 24 × 9 × 1.6, R4 corners; KiCad board origin (134.774599, 96.202701). The EC05E footprint at (149.4128, 99.90109) is the scroll axis.
- 2 × M2 holes Ø2.1 at board-local (3.73, 2.57) and (20.9, 6.15) (KiCad u right, v down), 17.54 apart. Board window under the EC05E about 4.2 × 4.0.
- FPC connector JS AFH34-S08FIA-1H (8P 0.5 mm, stock pinout) at board-local (5.22, 6.72), turned 180°.
- In the trackball the board lies flat on the floor (z −0.2) with the scroll axis at (±31.93, −40.38), the centre of the R13.22 rear corners; the board is turned about the axis, not mirrored: left −180°, right −90° (`ENCODERS` in `tools/assembly.py`).
- `ref/encoders_upgrade_3d.3mf` is ahead of its STEP: `kicad-cli pcb export step --board-only --user-origin 149.4128x99.90109mm` gives the 24.1 × 9.1 bounding box as the outline (the Edge.Cuts has a 0.013 gap on the top edge), 1.51 thick and no M2 holes. The mesh has the Edge.Cuts outline, 1.6 thickness, the M2 holes, and outline boxes for the EC05E (5.9 × 6.2 × 2.7 body, lugs 7.6 × 2.6, hex bore 1.75 across flats) and the FPC connector (8.4 × 4.2 × 1.0). Its origin is the axis, y = −KiCad y.

## Encoder: Alps EC05E1220401
Source: Alps EC05E catalog drawings `ref/alps_ec05e_dimensions.png`, `ref/alps_ec05e_mounting.png`.
- Body 5.7 wide (7.6 over the lugs), 2.5 / 3.7 from the axis, 2.7 above the PCB.
- Hex shaft hole, 2.7 long: entry face 1.73 +0.05/0 across flats, far face 1.72 +0.03/−0.02.

## Motherboard switches: Omron D2LS-21
The 8 button switches on the motherboard (blue plunger, black cover in `ref/efog_bottom_assembled_angle.jpg`). The KiCad footprint is `SW-SMD_TC-5608-Y`, the same pad pattern. Source: Omron datasheet B122-E1, drawing in `ref/omron_d2ls_drawing.png`.
- Body 8.6 × 4.8, top 3.0 above the PCB (0.05 standoff); terminals 11.2 tip to tip, 1.4 wide.
- Plunger 1.0 (along the body) × 1.7, centre 3.16 from one body end: 1.14 off the footprint origin toward pad 1 (where the stock nubs sit), on the line of the two Ø1.1 locating holes.
- Free position (FP) 3.5 ± 0.2 and operating position (OP) 3.2 ± 0.2 above the PCB; overtravel ≥ 0.1, movement differential ≤ 0.12; operating force 0.6 ± 0.2 N.
- `ref/endgame_motherboard_3d.3mf` carries this outline (body, plunger at FP, terminals) in the 8 switch labels (`SWITCHES` in `tools/assembly.py`; see Motherboard 3D).

## Motherboard 3D
`ref/endgame_motherboard_3d.3mf` differs from the board we have:
- It is drawn from the rev10 KiCad; our board is rev7. The clashes this causes are under Accepted exceptions in `todo.md`.
- The `.3mf` is the source: its switches are the D2LS-21 model (`eccc697`), while the STEP beside it still has the 5.6 × 5.6 × 2.5 placeholder boxes. Converting the STEP again would overwrite the switches.
- Its two rear corners (−Y) are cut to the KiCad outline, R16 about (±16.5, −26.5); the STEP still has R4 corners reaching (±32.5, −42.5).

## Fasteners and magnets
Stock efog hardware, reused.
- Heat-set insert M2×3.5×2.5: OD 3.5, length 2.5.
- Magnet Ø4×2.

## M2 self-tap hole
Trilobe hole for an M2 screw tapping directly into MJF PA12, copied from the BTU-base screw holes in `shell/bottom_case.3mf` (e.g. at X −23.7, Y 16.0): inscribed Ø1.4, outer Ø2.2. Reuse this profile wherever a screw taps into the shell.
