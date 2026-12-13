# TODO

Open work. Finished items, with the user's decisions, are in `docs/log.md`.

- Before ordering the top shell, resolve the inherited thin-wall and narrow-gap DFM errors and check powder removal around the new leaves. The assembly check models guided travel, not off-centre force or fatigue life.


## Accepted exceptions

The user accepted these; reviewers leave them. Accepted assembly clashes are in `ACCEPTED` in `tools/check_assembly.py`.
- Bottom shell, right side: the stock compartment block in front of the encoder board is shortened so the board can be fitted.
- Front wall: the reset tongue is on the left only, at the switch; nothing mirrors it on the right (user: as the stock).
- Encoder-board M2 screws: the outer pan head almost touches the FPC connector, at the stock hole position.
