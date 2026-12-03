---
name: cad-figures
description: CAD figures for the user (interference, sections, before/after, proposals). Use when the user asks for a 示意圖, a render, a before/after, or where parts collide.
---

# CAD figures

Draw with the `cad` skill's server, render, crop and lay out with the scripts here, then show the sheet. Work in the repo's git-ignored `tmp/figures/`. `S` below is this skill's `scripts/` folder; run each script with `uv run S/<script>.py`.

## Steps

1. **Write a figure script** `tmp/figures/<topic>.py`: one `@model` per picture, each returning a `bd.Compound`.
   - Read STEPs with `step.read(Path("/abs/path.step"))`.
   - Crop to the area of interest with a window box: `shell & bd.Pos(...) * bd.Box(...)`.
   - Give every part a `label` and a `color` (`#rrggbb`). Make what matters its own part in a loud colour:
     - interference: `a & b` in red;
     - parts that move or change: orange `#ff6d00`;
     - faulty faces as faces, faulty edges as small spheres along the edge (`bd.Sphere(0.08)`).
   - Before/after: two `@model`s in one script with the same window box, drawn with the same camera.
   - Rename the model functions when you re-run a script whose output changed; the server caches by name.
2. **Build**: `cad run tmp/figures/<topic>.py`; note each model's `id:`.
3. **Render** each picture (`-h` for every option): `uv run S/render.py <id> tmp/figures/<n>.png --camera '{"position":[x,y,z],"target":[x,y,z],"up":[0,0,1]}' --at X,Y,Z --size MM`.
   - `--display xray` sees inside. For a section, crop the model at the section plane in step 1 and look along its normal.
   - `--mark 'label@X,Y,Z'` rings a point the reply talks about.
4. **Lay out one sheet**. Labels and titles are in Chinese:
   - before/after, one row per view: `uv run S/ba_sheet.py tmp/figures/<sheet>.png '標題' '列標籤|改前.png|改後.png' ...`
   - any set of pictures, two per row: `uv run S/sheet.py tmp/figures/<sheet>.png '標題' '標籤=a.png' '標籤=b.png' ...`
   - Every comparison puts BEFORE and AFTER in one image. Proposals use three views per option, and never offer an all-sharp-corner option.
   - Every zoomed picture or section shares its sheet with a locator: the whole part in top view, a red box around the zoomed area, and the orientation labelled (+Y / USB-C side). A zoom the user cannot place is useless.
5. **Look first**: open the sheet with `read` and check it shows the point. Numbers come from geometry, never from a picture.
6. **Show** the sheets with the `show-image` skill.

   In the reply, say what each picture shows and what each colour means.

## Gotchas

- `bd.Compound(children=...)` raises `AssertionError` when the list is empty or a child already belongs to another compound: filter out empty parts, and copy a borrowed shape with `bd.Pos(0, 0, 0) * shape`.
- `step.read` of a file of loose faces and edges wraps them in `Shell`s and `Compound`s: take them with `.faces()`, `.edges()`, `.vertices()`.
