# TODO

Open work. Finished items, with their measurements and the user's decisions, are in `docs/log.md`.

- [ ] Top-shell flexures: MJF test print of the 0.6 mm leaves and the button posts before ordering the shell.
- [ ] Wheel opening clearance (wheel to the cut shell faces: radial at the window ends and inner walls, rim top to the top shell, rim bottom to the bottom shell; figure `tmp/figures/s3gap_sheet.png`): 0.3 / 0.4 / 0.5, to be discussed with the user.
- [ ] Scroll wheel grip: the outer face is plain for the hex and bearing test print (user); the stock wheel has ridges.

## Accepted exceptions

The user accepted these; reviewers leave them. Assembly clashes also sit in `ACCEPTED` in `tools/check_assembly.py` with their measured limits.
- Top-shell ball-cup rib through the motherboard 3D and on its ENC.R connector, as with the stock shell: the 3D is rev10, our board rev7.
- All 8 button nubs 0.2 into the switch plungers: preload 0.2, user decision (stock had it on the top buttons only).
- Both sensor PCB edges reach 0.08–0.09 into the motherboard underside (x≈−28, y≈−16; x≈27, y≈−18), as with the stock shell: the shell is not changed for it.
- Hinges 2/3: the frame post lies along the 1.25 mm diagonal rib, 1.86 long.
- Bottom shell, right side: the wheel cut takes a 1.4 deep scallop (13.7 mm³) off the outer side of the sensor-board seat at x 18.3–19.7, and the stock compartment block at x 33.5–43.3 ends 4.1 shorter (front face y −14.92) so the encoder board can be fitted.
