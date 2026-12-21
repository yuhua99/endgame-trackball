# AGENTS.md

Replacement shell for the efog Endgame trackball: new top and bottom shells and scroll wheels on the stock PCBs, FPCs and hardware. One bottom per sensor (PAW3395, PMW3610), the sensors aimed at the ball centre; the ball on Rexroth KU-B8 units or our own BTU; the stock scroll wheels at the two rear bottom corners on the stock encoder boards (EC05E), with a thicker wheel running in printed PA12 bearings instead of the MR63ZZ ball bearings.

## Layout
- `ref/` — the parts we reuse and cannot change, each in its own coordinates: stock shells in `ref/original/`, motherboard and encoder-board 3D, the sensor boards and the KU-B8, datasheet images. `ref/sensor_board.py` models each sensor board with its chip and chip-side parts as one body (`ref/paw3395.3mf`, `ref/pmw3610.3mf`) and holds both boards' KiCad numbers (`BOARDS`), the PMW3610 package and the heights; the PAW3395 chip is the stock package `ref/paw3395_chip.3mf` (fixed base). `ref/rexroth.py` models the Rexroth KU-B8 ball transfer unit (`ref/rexroth.3mf`). Exception: `ref/endgame_motherboard_3d.3mf` is the motherboard 3D's source and is ahead of its STEP (`spec.md`, Motherboard 3D).
- `../endgame-trackball-hardware/` — stock KiCad (separate repo, read-only). Our motherboard is rev7; its `trackball.kicad_pcb` is rev10, close enough for outline and encoder FPC. The stock encoder board is `encoders-upgrade/encoders_upgrade.kicad_pcb`.
- Top shell: edit `PAIRS` in `shell/hinges.py`. Run `uv run --project .agents/skills/am --with shapely shell/top.py` to rebuild the fused `shell/top.3mf` and the individual hinges and press plan in `shell/flexures/`.
- `tools/layout.py` places the reused parts: the BTU cups (`BTU_ANGLES`, `BTU_TILT`, `BTU_RIM`), the three KU-B8 in them (`placed()`), the ball centre for any ball diameter (`ball_centre()`), each sensor board per side (`pose()`) and its optical centre and axis (`optical()`). `tools/ball_table.py` writes `tools/ball_table.md`, the BTU contacts and sensor lenses seen from the ball centre; `tools/mixer_matrix.py` prints the firmware mixer matrices from the placement.
- `shell/bottom.py` builds one bottom per sensor (`shell/bottom_<sensor>.3mf`); `shell/fdm_bottom.py` builds one FDM tray per sensor for the stock cover `ref/original/FDM_shell.3mf` (`shell/fdm_bottom_<sensor>.3mf`, no heat-set inserts), on the stock tray `ref/original/FDM_bottom.3mf` as a fixed base.
- `btu/ryecat_btu_top.3mf`, `btu/ryecat_btu_bottom.3mf`, `btu/ball_counter.3mf`: our own BTU design (user); keep.
- `uv run --project .agents/skills/am wheel/wheel.py` builds `wheel/wheel.3mf` from `wheel/wheel_base.3mf`.
- `shell/top_blank.py` holds the shared outline, screw seats, plungers and openings that `top.py` and `bottom.py` import.
- The pressed-hinge check reads `shell/flexures/hinges.3mf` and `plan.json` (`eb` at the moving post, `ef` at the frame, `free` between them).
- `todo.md` — open work and the exceptions the user accepted that are not assembly clashes. Read before starting; remove an item when done.
- `CODING_STANDARDS.md` — design rules from the user's decisions. Read and apply it before changing geometry.
- `spec.md` — dimensions of the parts we buy or reuse. Read before modelling a fit, a hole, or a footprint.

## Scope
- Change: top/bottom shell, scroll wheel.
- Keep: every stock PCB (motherboard, sensor boards, encoder boards) and FPC, the stock hardware, the stock floor openings.
- One wheel per rear corner, on the stock encoder board; the rear corner is concentric with the wheel axis. The two boards are turned about the axis, not mirrored (`ENCODERS` in `tools/assembly.py`).

## Manufacturing
- Shells and wheels: JLCPCB MJF nylon (PA12). Size walls, clearances, and press fits for MJF, not FDM.
- The wheel's hex shaft is printed on purpose: no off-the-shelf 1.7 mm metal hex shaft exists.
- No ball bearings: the wheel turns in PA12 plain bearings in the shells.
- Hardware: reuse stock efog parts only.
- No test prints (user): shells and wheels are ordered once, so every fit must be right from spec and measured data.

## Records
Docs hold what the meshes and code cannot show: rules and specs of the parts we buy or reuse. Each fact has one home.
- Geometry of our parts (positions, sizes, clearances, how a feature looks) lives in the model scripts, base meshes, KiCad files, `tools/layout.py` and `tools/assembly.py`; a doc names the feature or the constant (`ENCODERS`) and leaves the numbers there.
- A change's measurements, the user's decision and its reason go in its commit message.
- Docs cite files in this repo only when git tracks them (`tmp/` is git-ignored), and files outside it by their repo or path; a commit that removes or renames a file updates every doc that names it.
- A modelling gotcha that holds for any part goes into the `am` skill; one for a single part goes into the todo item that needs it.

## Workflow
- Mechanical parts: use the `am` skill (the `am` package lives in it: run model scripts with `uv run --project .agents/skills/am`).
- Python model scripts are the design source for new and changed features. When first scripting an existing part, preserve its current `.3mf` as a fixed base. Commit the script and its generated `.3mf` together, keeping the output at the path the assembly loads.
- `ref/` keeps its STEPs; the `.3mf` beside each is what am reads, converted from the STEP except where `spec.md` says the `.3mf` is ahead; `ref/paw3395_chip.3mf` has no STEP, and the `.3mf` built by `ref/sensor_board.py` and `ref/rexroth.py` come from those scripts.
- Measure fits on the assembly from `tools/assembly.py` (`load(sensor)` gives every part in place with that sensor and its bottom shell; import it for figures too) and compare with the stock shells in `ref/original/*.3mf`; report clearances in mm.
- Show the user where something is with a figure (`figures` skill); coordinates stay in scripts and commit messages.
- After changing a shell, a wheel or a hinge, run `uv run --project .agents/skills/am tools/check_assembly.py` from the repo root until it reports 0. A clash the user accepts goes into its `ACCEPTED` with its limits and the reason it is accepted.
- Self-check changes. A reviewer reads only the Python scripts; it does not build, probe, render or measure.
- Commit each finished step without asking. Messages use Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`).
- Model scripts: time one pass before looping booleans or probes; run anything over 1 min in the background under `timeout 600`, logging progress with `flush=True`.
- Change geometry in the Python code that builds the feature, never by patching or cutting the finished model; keep that code concise. A part is done when every label loads `NoError` with the intended body count.
