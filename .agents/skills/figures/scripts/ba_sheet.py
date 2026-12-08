# /// script
# dependencies = ["pillow"]
# ///
import sys
from PIL import Image, ImageDraw
from figfont import font
out, title, *rows = sys.argv[1:]
for r in rows:
    if r.count("|") != 2:
        sys.exit(f"{r}: give 'label|before.png|after.png', the label without '|'")
rows = [r.split("|") for r in rows]


def fit(p):
    i = Image.open(p).convert("RGB")
    return i.resize((1200, int(i.height * 1200 / i.width)))


ims = [[fit(p) for p in r[1:]] for r in rows]
W = 1200
hs = [max(i.height for i in r) for r in ims]
f, fs = font(52), font(40)
o = Image.new("RGB", (W * 2 + 30, 170 + sum(h + 70 for h in hs)), "white")
d = ImageDraw.Draw(o)
d.text((30, 25), title, fill="black", font=f)
d.text((30, 100), "改前", fill="#555", font=f)
d.text((W + 60, 100), "改後", fill="#c00", font=f)
y = 170
for r, im, h in zip(rows, ims, hs):
    d.text((30, y + 10), r[0], fill="#333", font=fs)
    for j, i in enumerate(im):
        o.paste(i, (j * (W + 30), y + 60))
    y += h + 70
o.save(out)
