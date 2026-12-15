# TODO

Open work. Finished items, with the user's decisions, are in `docs/log.md`.

- Before ordering the top shell, check the remaining DFM warnings for thin walls, sharp edges and powder removal. Recheck the inherited narrow gaps directly; a clean sample does not rule them out. The assembly check models guided travel, not off-centre force or fatigue life.


- New C before ordering: check the 0.7 leaf-thickness and 0.5 key-slot DFM warnings and wheel powder removal.

## Accepted exceptions

The user accepted these; reviewers leave them. Accepted assembly clashes are in `ACCEPTED` in `tools/check_assembly.py`.
- Bottom shell, right side: the stock compartment block in front of the encoder board is shortened so the board can be fitted.
- Front wall: the reset tongue is on the left only, at the switch; nothing mirrors it on the right (user: as the stock).
- Encoder-board M2 screws: the outer pan head almost touches the FPC connector, at the stock hole position.
- Clean bottom: where a motherboard post meets a BTU seat (front pair, rear), the post's top chamfer (`SEAT_CHAMFER`) runs into the seat's flat top and stops; left as is (user: fine under the board).
