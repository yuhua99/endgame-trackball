# AGENTS.md

Fork of the efog Endgame trackball: replace the stock encoder with side rollers (one per side wall), driven by a TTC 5.1 mm mouse encoder on a new daughter PCB.

## Layout
- `ref/` — read-only references: stock shells in `ref/original/`, motherboard and sensor-board 3D, datasheet images, photos of an assembled stock bottom.
- `../endgame-trackball-hardware/` — stock KiCad (separate repo, read-only). Our motherboard is rev7; its `trackball.kicad_pcb` is rev10, close enough for outline and encoder FPC.
- `todo.md` — open work. Read before starting; tick items when done.
- `CODING_STANDARDS.md` — design rules from the user's decisions. Tell every reviewer of a geometry or PCB change to read it and apply it.
- `spec.md` — dimensions of the parts we buy or reuse. Read before modelling a fit, a hole, or a footprint.

## Scope
- Change: top/bottom shell, roller, encoder daughter PCB.
- Keep: motherboard, stock floor openings, Z=10.00 mm shell split, everything not touched by the roller.
- One roller + one daughter PCB per side. Both sides use the same PCB design (no mirrored variant).
- Scroll only; no middle click, so the FPC switch pins stay unused.
- The daughter PCB connects to the motherboard through the stock 8P 0.5 mm FPC and its pinout.

## Manufacturing
- Shells and rollers: JLCPCB MJF nylon (PA12). Size walls, clearances, and press fits for MJF, not FDM.
- The roller's hex shaft is printed on purpose: no off-the-shelf 1.7 mm metal hex shaft exists.
- Hardware: reuse stock efog parts only.

## Workflow
- CAD: use the `cad` skill. PCB: use the `pcb` skill.
- KiCad is 9.0 (`CAD_KICAD_CLI=/usr/bin/kicad-cli`) for DRC, ERC, zone refill, and exports. cad's nightly (needed for `kicad_pcb.edit`) does not run here (glibc 2.35 < 2.36), so edit `.kicad_pcb` / `.kicad_sch` as text and keep them in KiCad 9 format.
- Measure fits against `ref/original/` and `ref/endgame_motherboard_3d.step`; report clearances in mm.
- Probe STEP geometry with `.agents/tools/probe.py` before writing a one-off script: sections, line intervals, nearby faces, distance and overlap, free travel, diff, symmetry. Several queries share one load; run it with `-h` for usage.
- Commit each finished step without asking. Messages use Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`).
- CAD scripts: OCCT is single-core. Time one pass before looping booleans, checks, or defeatures; run anything over 1 min in the background under `timeout 600`, logging progress with `flush=True`.
- Fix faulty geometry at the modelling step that made it (extend tools past coplanar faces, set a fuzzy value); run `BRepAlgoAPI_Check` once, at the end.
