---
name: figures
description: Figures for the user (interference, sections, before/after, proposals). Use when the user asks for a 示意圖, a render, a before/after, or where parts collide.
---

# Figures

Draw each picture with `am.snapshot`, lay the pictures out with the scripts here, then show the sheet. Work in the
repo's git-ignored `tmp/figures/`. `S` below is this skill's `scripts/` folder.

## Steps

1. **Write a figure script** `tmp/figures/<topic>.py` (run it with `uv run --project .agents/skills/am`): one
   `am.snapshot` per picture.
   - Crop to the area of interest with a window box (`part ^ am.Manifold.cube(...)`); for a section, trim the
     parts at the section plane (`trim_by_plane`) and look along its normal.
   - Give what matters its own label, so it gets its own colour; labels take the palette in order (blue, orange,
     green, red, ...): interference `a ^ b`, what moves or changes, faulty spots as small spheres
     (`Manifold.sphere(0.08)` at each point). Labels are short ASCII names (the snapshot font has no Chinese).
   - Before/after: the same `view`, `at` and `size` for both pictures.
2. **Lay out one sheet**. Titles and row labels are in Chinese and contain no `=` or `|`:
   - before/after, one row per view: `uv run S/ba_sheet.py tmp/figures/<sheet>.png '標題' '列標籤|改前.png|改後.png' ...`
   - any set of pictures, two per row: `uv run S/sheet.py tmp/figures/<sheet>.png '標題' '標籤=a.png' '標籤=b.png' ...`
   - Every comparison puts BEFORE and AFTER in one image. Proposals use three views per option, and never offer an
     all-sharp-corner option.
   - Every zoomed picture or section shares its sheet with a locator: the whole part in `view="top"` with a red
     box label at the zoomed area, and the orientation labelled (+Y / USB-C side). A zoom the user cannot place is
     useless.
3. **Look first**: open the sheet with `read` and check it shows the point. Numbers come from geometry, never from
   a picture.
4. **Show** the sheets with the `show-image` skill. In the reply, say what each picture shows and what each colour
   means.
