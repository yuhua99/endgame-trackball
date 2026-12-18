# TODO

Open work. Finished items, with the user's decisions, are in `docs/log.md`.

- New C before ordering: check the 0.7 leaf-thickness and 0.5 key-slot DFM warnings and wheel powder removal.
- Sensor boards re-aimed (user): tilt 46° from the ball's south pole, 105° apart, mirrored about the yz plane, both boards' KiCad y = 0 end toward the rear BTU; each optical axis through the centre of a 53.5 mm ball (`ball_centre` in `btu/ku_b8.py`), lens plane 2.40 from it; one bottom shell per sensor, each aimed at its own optical centre. Finished steps are in `docs/log.md`; open:
  - FPC route and length: each board's FPC end now faces away from the motherboard's rear sensor connectors; the route and the FPC length are open (stock FPC length unknown).
  - Mixer: restore `stash@{0}` (`sensor/mixer_matrix.py`), read the new placement and ball centre, both sensors, recompute the firmware matrices.

## Accepted exceptions

The user accepted these; reviewers leave them. Accepted assembly clashes are in `ACCEPTED` in `tools/check_assembly.py`.
- Front wall: the reset tongue is on the left only, at the switch; nothing mirrors it on the right (user: as the stock).
- Encoder-board M2 screws: the outer pan head almost touches the FPC connector, at the stock hole position.
- Clean bottom: where a motherboard post meets a BTU seat (front pair, rear), the post's top chamfer (`SEAT_CHAMFER`) runs into the seat's flat top and stops; left as is (user: fine under the board).
