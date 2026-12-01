# AGENTS.md

Fork of the efog Endgame trackball: replace the stock encoder with side rollers (one per side wall), driven by a TTC 5.1 mm mouse encoder (`spec.md`) on a new daughter PCB.

## Layout
- `ref/original/` — stock efog shells (`FDM_shell.step` top, `FDM_bottom.step` bottom). Read-only reference.
- `../endgame-trackball-hardware/` — stock KiCad (separate repo, read-only). Motherboard is rev7 (`trackball.kicad_pcb` in that repo is rev10; outline and encoder FPC are close enough to use as reference); stock encoder board `encoders-upgrade/encoders_upgrade.kicad_pcb` (EC05E encoder + 8P 0.5 mm FPC).
- Our outputs: `shell/` (`top_side_roller.step`, `bottom_side_roller.step`), `roller/side_roller_d14.step`, `pcb/` (`ttc_encoder_daughter.kicad_*` with its project libraries).
- `btu/ryecat-btu_endless4k_6_1.step` — one-piece BTU for JLC3DP SLA (Imagine Black): Ø6 Si3N4 main ball on endless 1 mm ball recirculation, three snap claws release the main ball. `btu/ryecat-btu_ball_tool_fdm.step` / `.stl` — FDM three-finger tool that pulls the main ball out between the claws.
- `btu/ryecat-btu_ball_counter.step` / `.stl` — SLA resin counting plate for the 1 mm balls: front 50 | 15, back 40 | 20 inverted-cone pockets (top Ø2.0, floor Ø1.1, 1.15 deep, 3 mm pitch). Fill, scrape flat with a card, block the region you skip, pour. Both faces once = 125. The v4k cavity packs about 137 balls (hex limit about 150).
- `ref/paw3395_sensor_boards_3d.step` — both PAW3395 sensor boards on the bottom-shell mounts. The board outline comes from `paw3395-upgrade/paw3395-bb.kicad_pcb`, with the screw holes on its Cmts.User circles. The chip is from SkreeCustomKeyboards/PAW3395-Board `3395 JST-SH.step` (CERN-OHL-S). The lens is moddoMOUSE-3D `Misc/STEP/Sensor_Lens_L0AE.STEP` (no license stated). SMD parts and the FPC connector are boxes.
- `ref/efog_bottom_assembled_*.jpg` — photos of an assembled stock bottom (rev7 board, stock encoders): the two PAW3395 sensor boards, BTUs and FPC routing to the motherboard as built. Sensor and FPC connection match our design.
- `todo.md` — open work. Read before starting; tick items when done.
- `CODING_STANDARDS.md` — design rules from the user's decisions. Tell every reviewer of a geometry or PCB change to read it and apply it.
- `spec.md` — dimensions of the parts we buy or reuse (encoder, fasteners, FPC connector, self-tap hole). Read before modelling a fit, a hole, or a footprint.

## Scope
- Change: top/bottom shell, roller, encoder daughter PCB.
- Keep: motherboard, stock floor openings, Z=10.00 mm shell split, everything not touched by the roller.
- One roller + one daughter PCB per side (left and right). Both sides use the same PCB design (no mirrored variant).
- Scroll only; no middle click, so the FPC switch pins stay unused.
- The daughter PCB connects to the motherboard through the stock 8P 0.5 mm FPC and its pinout.

## Manufacturing
- Shells and rollers: JLCPCB MJF nylon (PA12). Size walls, clearances, and press fits for MJF, not FDM.
- Roller is one MJF part (`roller/side_roller_d14.step`): Ø14 grooved drum, Ø4 stub journals at both ends, printed hex shaft into the encoder. Printed hex is intentional: no off-the-shelf metal 1.7 mm hex shaft exists.
- Daughter PCB: JLCPCB, 1.6 mm. Trim all encoder pins and lugs to ≤ 0.6 mm behind the PCB after soldering; the shell wall behind the PCB only has shallow channels for them.
- Assembly: push the roller's hex onto the encoder first, then press PCB and roller into the bottom shell as one unit: the PCB slides down between two solid end stops, and both journals snap into press-in U seats whose flexing outer-side wall carries the lip; the roller's hex holds the PCB down. The top shell holds nothing: its buttons sit above this area and must stay free.
- Hardware (reuse stock parts only): heat-set insert M2×3.5×2.5, M2×4 ISO7380 screw, magnet Ø4×2.

## Workflow
- CAD: use the `cad` skill. PCB: use the `pcb` skill.
- KiCad is 9.0 (`CAD_KICAD_CLI=/usr/bin/kicad-cli`) for DRC, ERC, zone refill, and exports. cad's nightly (needed for `kicad_pcb.edit`) does not run here (glibc 2.35 < 2.36), so edit `.kicad_pcb` / `.kicad_sch` as text and keep them in KiCad 9 format.
- Measure fits against `ref/original/` and `ref/endgame_motherboard_3d.step`; report clearances in mm.
- Probe STEP geometry with `.agents/tools/probe.py` before writing a one-off script: sections, line intervals, nearby faces, distance and overlap, free travel, diff, symmetry. Several queries share one load; run it with `-h` for usage.
- Commit each finished step without asking. Messages use Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`).
- CAD scripts: OCCT is single-core. Time one pass before looping booleans, checks, or defeatures; run anything over 1 min in the background under `timeout 600`, logging progress with `flush=True`.
- Fix faulty geometry at the modelling step that made it (extend tools past coplanar faces, set a fuzzy value); run `BRepAlgoAPI_Check` once, at the end.
