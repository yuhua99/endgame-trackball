# TODO

Open work. Finished items, with the user's decisions, are in `docs/log.md`.

- New C before ordering: check the 0.7 leaf-thickness and 0.5 key-slot DFM warnings and wheel powder removal.
- Sensor boards re-aimed (user): tilt 46° from the ball's south pole, 105° apart, mirrored about the yz plane, both boards' KiCad y = 0 end toward the rear BTU; each optical axis through the centre of a 53.5 mm ball (`ball_centre` in `btu/ku_b8.py`), lens plane 2.40 from it; one bottom shell per sensor, each aimed at its own optical centre. Steps:
  1. `sensor/board.py`: the placement from these parameters instead of `fit()`; outline and holes from `BOARDS`; the chip-side parts from the KiCad boards as boxes (FPC connector 1.0 tall, 0603 0.8, 0402 0.4–0.5, 0201 0.3); the PAW3395 chip from the stock package model; rebuild `sensor/*.3mf`.
  2. `shell/bottom_clean.py`: `sensor_units()`, `SENSOR_HOLES` and `btu_relief()` from the new placement, a sensor flag, one shell per sensor. Move the BTU mount constants to a shared module so `board.py` and `bottom_clean.py` do not import each other.
  3. `tools/assembly.py`, `tools/check_assembly.py`: each shell with its own sensor, the chip cut from the new model; add the KU-B8 units (`placed()`).
  4. Clear the clashes: motherboard (PAW3395 about 0.40 at 46°, its lens flange estimated), floor pocket, wheels, whether the rear BTU window is still needed, FPC route and length.
  5. Docs: `docs/log.md`, AGENTS.md (layout; it says the sensor models have no lens, `board.py` joins one).
  6. Mixer: restore `stash@{0}` (`sensor/mixer_matrix.py`), read the new placement and ball centre, both sensors, recompute the firmware matrices.

## Accepted exceptions

The user accepted these; reviewers leave them. Accepted assembly clashes are in `ACCEPTED` in `tools/check_assembly.py`.
- Front wall: the reset tongue is on the left only, at the switch; nothing mirrors it on the right (user: as the stock).
- Encoder-board M2 screws: the outer pan head almost touches the FPC connector, at the stock hole position.
- Clean bottom: where a motherboard post meets a BTU seat (front pair, rear), the post's top chamfer (`SEAT_CHAMFER`) runs into the seat's flat top and stops; left as is (user: fine under the board).
