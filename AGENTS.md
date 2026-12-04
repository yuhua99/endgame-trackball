# AGENTS.md

Fork of the efog Endgame trackball: replace the stock encoder with side rollers (one per side wall), driven by a TTC 5.1 mm mouse encoder on a new daughter PCB.

## Layout
- `ref/` — read-only references: stock shells in `ref/original/`, motherboard and sensor-board 3D, datasheet images, photos of an assembled stock bottom. Exception: `ref/endgame_motherboard_3d.3mf` is the motherboard 3D's source and is ahead of its STEP (`spec.md`, Motherboard 3D).
- `../endgame-trackball-hardware/` — stock KiCad (separate repo, read-only). Our motherboard is rev7; its `trackball.kicad_pcb` is rev10, close enough for outline and encoder FPC.
- `shell/flexures/` — the 24 top-shell hinges as meshes (`hinges.3mf`) and their layout (`plan.json`: axis `eb`→`ef`, moves, `free` span from `eb`), read by the pressed-hinge check. Moving a hinge in the top shell updates its mesh, `eb`/`ef` and `free` here.
- `todo.md` — open work and the clashes the user accepted. Read before starting; move an item to `docs/log.md` when done.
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
- Mechanical parts: use the `am` skill (the `am` package lives in it: run model scripts with `uv run --project .agents/skills/am`). PCB: use the `pcb` skill.
- Parts are meshes: `shell/*.3mf`, `roller/roller.3mf` and `btu/*.3mf` are the sources; a script loads one with `am.load`, changes it and writes it back. `ref/` and `pcb/` keep their STEPs; the `.3mf` beside each is what am reads, converted from the STEP except where `spec.md` says the `.3mf` is ahead.
- Measure fits on the assembly from `tools/assembly.py` (`load()` gives every part in place; import it for figures too) and compare with the stock shells in `ref/original/*.3mf`; report clearances in mm.
- After changing a shell, the roller, a hinge or the daughter PCB's 3D, run `uv run --project .agents/skills/am tools/check_assembly.py` from the repo root until it reports 0; tell the reviewer to run it too. A clash the user accepts goes into its `ACCEPTED` with the reason, and a line under Accepted exceptions in `todo.md`.
- Commit each finished step without asking. Messages use Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`).
- Model scripts: time one pass before looping booleans or probes; run anything over 1 min in the background under `timeout 600`, logging progress with `flush=True`.
- Fix faulty geometry at the modelling step that made it (extend tools 0.01 mm past coplanar faces); a part is done when every label loads `NoError` with the intended body count.
