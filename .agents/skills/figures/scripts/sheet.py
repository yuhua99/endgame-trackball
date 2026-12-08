# /// script
# dependencies = ["pillow"]
# ///
import sys
from pathlib import Path
from PIL import Image, ImageDraw
from figfont import font
out, title, *items = sys.argv[1:]
for i in items:
    if not Path(i.partition("=")[2]).is_file():
        sys.exit(f"{i}: no picture at {i.partition('=')[2]!r}; give 'label=picture.png', the label without '='")
CW = 1200


def fit(p):
    i = Image.open(p).convert("RGB")
    return i.resize((CW, int(i.height * CW / i.width)))


cells = [(i.split("=", 1)[0], fit(i.split("=", 1)[1])) for i in items]
rows = [cells[k:k + 2] for k in range(0, len(cells), 2)]
hs = [max(im.height for _, im in r) for r in rows]
f, fs = font(56), font(44)
o = Image.new("RGB", (CW * 2 + 20, 120 + sum(h + 70 for h in hs)), "white")
d = ImageDraw.Draw(o)
d.text((30, 30), title, fill="black", font=f)
y = 120
for r, h in zip(rows, hs):
    for j, (lab, im) in enumerate(r):
        x = j * (CW + 20)
        d.text((x + 20, y + 10), lab, fill="#c00", font=fs)
        o.paste(im, (x, y + 70))
    y += h + 70
o.save(out)
