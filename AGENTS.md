# AGENTS.md

## Workflow
- Model with the `am` skill; run scripts with `uv run --project .agents/skills/am` from the repo root.
- Read `CODING_STANDARDS.md` before changing geometry, `spec.md` before modelling a fit, a hole or a footprint.
- Python scripts are the design source: change geometry in the code that builds the feature and commit the script with its generated `.3mf`. A part is done when every label loads `NoError` with the intended body count.
- Measure fits on `tools/assembly.py` `load(sensor)`; report clearances in mm and show the user where with a figure (`figures` skill).
- After changing a shell, a wheel or a hinge, run `tools/check_assembly.py` until it reports 0; a clash the user accepts goes into its `ACCEPTED` with the reason.
- Commit each finished step without asking, in Conventional Commits; the message holds the measurements, the user's decision and its reason.
- Run anything over 1 min in the background under `timeout 600`, logging with `flush=True`.
