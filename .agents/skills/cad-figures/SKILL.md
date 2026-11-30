---
name: cad-figures
description: Draw CAD figures for the user (interference, sections, before/after, proposals) and show them on the user's Mac or iPhone. Use when the user asks for a 示意圖, a render, a before/after, or where parts collide.
---

# CAD figures

Draw with the `cad` skill's server, crop and lay out with the scripts here, then show through Rex. Keep every file in `/tmp/endgame/`, never in the repo. `S` below is this skill's `scripts/` folder.

## Steps

1. **Write a figure script** `/tmp/endgame/<topic>.py`: one `@model` per picture, each returning a `bd.Compound`.
   - Read STEPs with `step.read(Path("/abs/path.step"))`.
   - Crop to the area of interest with a window box: `shell & bd.Pos(...) * bd.Box(...)`.
   - Give every part a `label` and a `color` (`#rrggbb`). Make what matters its own part in a loud colour:
     - interference: `a & b` in red;
     - parts that move or change: orange `#ff6d00`;
     - faulty faces as faces, faulty edges as small spheres along the edge (`bd.Sphere(0.08)`).
   - Before/after: two `@model`s in one script with the same window box, drawn with the same camera.
   - Rename the model functions when you re-run a script whose output changed; the server caches by name.
2. **Build**: `cd /tmp/endgame && cad run <topic>.py`; note each model's `id:`.
3. **Render big, then crop.** `--camera` JSON ignores `orthographicHalfHeight`, so zoom by cropping:
   ```
   cad model snapshot <id> <n>_big.png --camera '{"position":[x,y,z],"target":[x,y,z],"up":[0,0,1]}' \
     --display solid --width 3200 --height 2700 --json > <n>.json
   uv run -q --with pillow --with numpy python S/crop.py <n>_big.png <n>.json <cx> <cy> <cz> <size_mm> <n>.png
   ```
   - `crop.py` crops a window `size_mm` tall around the 3D point, padding with the background when the window leaves the render.
   - `--display xray` sees inside. For a section, crop the model at the section plane in step 1 and look along its normal.
4. **Lay out one sheet** in `/tmp/endgame/share/`. Labels and titles are in Chinese (the scripts load Noto Sans TC):
   - before/after, one row per view: `python S/ba_sheet.py out.png '標題' '列標籤|改前.png|改後.png' ...`
   - any set of pictures, two per row: `python S/sheet.py out.png '標題' '標籤=a.png' '標籤=b.png' ...`
   - Run both with `uv run -q --with pillow python`.
   - Every comparison puts BEFORE and AFTER in one image. Proposals use three views per option, and never offer an all-sharp-corner option.
   - Every zoomed picture or section shares its sheet with a locator: the whole part in top view, a red box around the zoomed area, and the orientation labelled (+Y / USB-C side). A zoom the user cannot place is useless.
5. **Look first**: open the sheet with `read` and check it shows the point. Numbers come from geometry, never from a picture.
6. **Show** on the client the user is on:
   - Mac: `timeout 40 rex open /tmp/endgame/share/<sheet>.png`. `waiting to reconnect` means the Mac is offline: give the path instead.
   - iPhone (no `client.url.open`, so `rex open` fails): `rex -C iPhone run --label fig -- python3 /root/playground/proj/efog/endgame-trackball/.agents/skills/cad-figures/scripts/show.py <png> ...` draws them in a new window with the kitty graphics protocol; Enter closes it.

   In the reply, say what each picture shows and what each colour means.

## Gotchas

- The font is `~/.local/share/fonts/NotoSansTC.ttf`. If it is missing: `curl -sSL -o ~/.local/share/fonts/NotoSansTC.ttf 'https://github.com/google/fonts/raw/main/ofl/notosanstc/NotoSansTC%5Bwght%5D.ttf'`. PIL's default font and Droid Sans Fallback cannot draw both Chinese and Latin.
- `bd.Compound(children=...)` raises `AssertionError` when the list is empty or a child already belongs to another compound: filter out empty parts, and copy a borrowed shape with `bd.Pos(0, 0, 0) * shape`.
- `step.read` of a file of loose faces and edges wraps them in `Shell`s and `Compound`s: take them with `.faces()`, `.edges()`, `.vertices()`.
- A snapshot failing with `BRepCheck` / `Standard_NullObject` means the window box sliced a face into slivers: move the window 0.1–0.2 mm.
- `--measurements` colours accept only `#rrggbb`.
