# Part specs

Dimensions of the parts we buy or reuse, with sources. Model geometry (positions, clearances) lives in the meshes and KiCad files, not here; Motherboard 3D lists where its mesh differs from the real board.

## Encoder: TTC 1035111112000
TTC (Huizhou Trantek) 103 series conventional encoder, through shaft (直通轴). Sold as "TTC 藍芯 5mm"; official installation height is 5.1 mm (TTC has no 5.0 mm part).
- 24 detents / 12 pulses, A/B two-phase, hex bore 1.74±0.02 mm, torque 14–26 gf·cm.
- Outline: `ref/ttc_103_drawing.png` (TTC, from https://www.ttc9.com/productdetails/34.html). "安装脚距 11.60" is the splayed lug-tip width, not the PCB hole spacing. Installation height = PCB surface to shaft center.
- TTC publishes no PCB layout. TTC 103 / E203, Alps EC10E and Kailh mouse encoders share one mounting pattern (drop-in interchangeable); use it:

```
signal pins  3 × Ø1.0 hole, pitch 2.5 (A, B, C)
lug holes    2 × 1.8 (X) × 2.1 (Y), centers at X = ±4.5
             lug row offset 2.0 from the signal pin row (toward the body)
```
  Sources: `ref/alps_ec10e_mounting_holes.png`, `ref/alps_ec10e_dimensions.png` (Alps EC10E catalog), `ref/kailh_cen975512r13_pcb_layout.png` (Kailh 5.5 mm spec, same numbers).
- Pinout: common C is an end pin, not the middle. Alps front view reads A B C. Working reference footprint (github.com/christrotter/mouse-encoder-pcb, tested with Alps/TTC/Kailh), top view: lugs at Y=+1, pins at Y=−1, A at X=−2.5, B at 0, C (GND) at X=+2.5. Swapping A/B only reverses scroll direction.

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

## Daughter PCB
- FR-4, 1.6 mm, JLCPCB.
- FPC connector: JS AFH34-S08FIA-1H, 8P 0.5 mm pitch (stock pinout).
