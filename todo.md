# TODO

Open work. Finished items, with their measurements and the user's decisions, are in `docs/log.md`.

- [ ] Top-shell flexures: MJF test print of the 0.6 mm leaves and the button posts before ordering the shell.
- [ ] Before fab: export Gerbers, drill files and PCB STEP for JLCPCB with kicad-cli, convert the STEP to `pcb/ttc_encoder_daughter_3d.3mf`, and run `tools/check_assembly.py`.
- [ ] User to decide: both sensor PCB edges reach 0.08–0.09 into the motherboard underside, as with the stock shell. `ACCEPTED` holds them until then.

## Accepted exceptions

The user accepted these; reviewers leave them. Assembly clashes also sit in `ACCEPTED` in `tools/check_assembly.py` with their measured limits.
- Top-shell ball-cup rib through the motherboard 3D and on its ENC.R connector, as with the stock shell: the 3D is rev10, our board rev7.
- Top-button nubs 0.2 into the plungers of switches `_35` / `_63`: stock preload, kept.
- Hex shaft through the encoder rotor: the 3D draws the bore round; the real bore is hex.
- Hinges 2/3: the frame post lies along the 1.25 mm diagonal rib, 1.86 long.
- Hinges 16/17: the upper leaf fuses 0.06 into the front-wall lip.
- Hinges 12/13: the upper leaf meets the side of the frame block at its end.
