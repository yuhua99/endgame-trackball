# TODO

Open work. Finished items, with the user's decisions, are in `docs/log.md`.

- Top-shell buttons on single 0.8 mm leaves: the double-leaf hinges and their structures are removed from `shell/top_case.3mf`, so the buttons are loose and `tools/check_assembly.py` reports the top case as 9 bodies until the leaves are built (user accepted committing this step with that report); `shell/flexures/` still holds the removed hinges. Next: build the leaves and the button-end posts, replace `shell/flexures/`, adapt the check's double-leaf assumptions, clear the bottom-button leaf's clash with the frame near (4.6, −47.7).


## Accepted exceptions

The user accepted these; reviewers leave them. Accepted assembly clashes are in `ACCEPTED` in `tools/check_assembly.py`.
- Bottom shell, right side: the stock compartment block in front of the encoder board is shortened so the board can be fitted.
- Front wall: the reset tongue is on the left only, at the switch; nothing mirrors it on the right (user: as the stock).
- Encoder-board M2 screws: the outer pan head almost touches the FPC connector, at the stock hole position.
