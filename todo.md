# TODO

Open work. Finished items, with the user's decisions, are in `docs/log.md`.

- Before ordering the top shell, check the remaining DFM warnings for thin walls, sharp edges and powder removal. Recheck the inherited narrow gaps directly; a clean sample does not rule them out. The assembly check models guided travel, not off-centre force or fatigue life.


- New C before ordering: check the 0.7 leaf-thickness and 0.5 key-slot DFM warnings and wheel powder removal.
- Clean bottom, right rear BTU seat: the right sensor board's corner passes through the cup wall 0.13 from the bore, so its slot leaves a framed mouth on the seat side, a lens slit in the bore and a 34.8-degree edge. Deferred (user). Rejected: removing the seat under the board's top plane (looked wrong), a slot whose cup end is a plane through the BTU axis (looked the same as now), a rounded envelope, a radial window and a vertical notch.

## Accepted exceptions

The user accepted these; reviewers leave them. Accepted assembly clashes are in `ACCEPTED` in `tools/check_assembly.py`.
- Bottom shell, right side: the stock compartment block in front of the encoder board is shortened so the board can be fitted.
- Front wall: the reset tongue is on the left only, at the switch; nothing mirrors it on the right (user: as the stock).
- Encoder-board M2 screws: the outer pan head almost touches the FPC connector, at the stock hole position.
- Clean bottom: where a motherboard post meets a BTU seat (front pair, rear), the post's C1 top chamfer runs into the seat's flat top and stops; left as is (user: fine under the board).
