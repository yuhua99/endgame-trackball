# TODO

Open work. Finished items, with their measurements and the user's decisions, are in `docs/log.md`.

- [ ] Top-shell flexures: MJF test print of the 0.6 mm leaves and the button posts before ordering the shell.
- [ ] Rear corners, bottom and top shell: wall openings for the wheel, floor M2 holes and axis clearance hole, 24 × 9 board pocket, shell bridge (lower bearing), top-shell bearing post z 15.3–18.2 with a neck up to the outer frame band (user chose this over z 13.6, which hits hinges 0/1 and mb_73).
- [ ] Wheel opening clearance (wheel to the cut shell faces: radial at the window ends and inner walls, rim top to the top shell, rim bottom to the bottom shell; figure `tmp/figures/s3gap_sheet.png`): 0.3 / 0.4 / 0.5, to be discussed with the user.
- [ ] M-profile scroll wheel, hex 1.60 / 1.65 / 1.70 test versions; dfm, clearances and interference.
- [ ] User to decide: both sensor PCB edges reach 0.08–0.09 into the motherboard underside, as with the stock shell. `ACCEPTED` holds them until then.

## Accepted exceptions

The user accepted these; reviewers leave them. Assembly clashes also sit in `ACCEPTED` in `tools/check_assembly.py` with their measured limits.
- Top-shell ball-cup rib through the motherboard 3D and on its ENC.R connector, as with the stock shell: the 3D is rev10, our board rev7.
- Top-button nubs 0.2 into the plungers of switches `_35` / `_63`: stock preload, kept.
- Hinges 2/3: the frame post lies along the 1.25 mm diagonal rib, 1.86 long.
- Hinges 16/17: the upper leaf fuses 0.06 into the front-wall lip.
- Hinges 12/13: the upper leaf meets the side of the frame block at its end.
