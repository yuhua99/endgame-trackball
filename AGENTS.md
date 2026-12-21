# AGENTS.md

Replacement top and bottom shells and scroll wheels for the efog Endgame trackball, on the stock PCBs, FPCs and hardware. One bottom per sensor (PAW3395, PMW3610), the sensors aimed at the ball centre; the ball on Rexroth KU-B8 units or our own BTU; a thicker scroll wheel at each rear corner on the stock EC05E encoder board, turning in printed PA12 plain bearings.

## Layout
- `ref/`: the parts we reuse and cannot change, in their own coordinates. Its `.3mf` are the sources, except those built by `ref/sensor_board.py` and `ref/rexroth.py`.
- `../endgame-trackball-hardware/`: stock KiCad (separate repo, read-only). Our motherboard is rev7; its `trackball.kicad_pcb` is rev10, close enough for outline and encoder FPC.
- `tools/layout.py` places the reused parts; `tools/assembly.py` `load(sensor)` gives every part in place; `tools/check_assembly.py` reports clashes.
- `btu/`: our own BTU design (user); keep.
- Top shell: edit `PAIRS` in `shell/hinges.py`, then run `shell/top.py` with `--with shapely`.
- `CODING_STANDARDS.md`: design rules from the user's decisions; apply them before changing geometry.
- `spec.md`: specs of the parts we buy or reuse; read before modelling a fit, a hole or a footprint.

## Scope
- Change: top/bottom shell, scroll wheel.
- Keep: every stock PCB and FPC, the stock hardware, the stock floor openings.
- The two encoder boards are turned about the wheel axis, not mirrored (`ENCODERS` in `tools/assembly.py`).

## Manufacturing
- Shells and wheels: JLCPCB MJF PA12. Size walls, clearances and press fits for MJF.
- The wheel's hex shaft is printed on purpose: no off-the-shelf 1.7 mm metal hex shaft exists.
- Hardware: reuse stock efog parts only.
- No test prints (user): every fit must be right from spec and measured data.

## Records
Docs hold what the meshes and code cannot show. Each fact has one home.
- Geometry of our parts lives in the model scripts, `tools/layout.py` and `tools/assembly.py`; a doc names the constant and leaves the numbers there.
- A change's measurements, the user's decision and its reason go in its commit message.
- A commit that removes or renames a file updates every doc that names it.
- A modelling gotcha that holds for any part goes into the `am` skill.

## Workflow
- Mechanical parts: use the `am` skill; run scripts with `uv run --project .agents/skills/am` from the repo root.
- Python model scripts are the design source: change geometry in the code that builds the feature, and commit the script with its generated `.3mf`. A part is done when every label loads `NoError` with the intended body count.
- Measure fits on `tools/assembly.py` `load(sensor)` against the stock shells in `ref/original/`; report clearances in mm. Show the user where with a figure (`figures` skill).
- After changing a shell, a wheel or a hinge, run `tools/check_assembly.py` until it reports 0; a clash the user accepts goes into its `ACCEPTED` with the reason.
- A reviewer reads only the Python scripts; self-check builds and measurements.
- Commit each finished step without asking, in Conventional Commits.
- Time one pass before looping booleans or probes; run anything over 1 min in the background under `timeout 600`, logging with `flush=True`.
