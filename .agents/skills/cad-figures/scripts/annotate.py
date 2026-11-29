"""crop like crop.py, then mark 3D points: annotate.py big.png big.json cx cy cz size_mm out.png 'label@x,y,z' ..."""
import sys, json
import numpy as np
from PIL import Image, ImageDraw
from figfont import font
png, js, px, py, pz, size, out, *marks = sys.argv[1:]
c = json.load(open(js))["settledCamera"]
im = Image.open(png).convert("RGB")
W, H = im.size
P, T, U = (np.array(c[k]) for k in ("position", "target", "up"))
d = (T - P) / np.linalg.norm(T - P)
r = np.cross(d, U); r /= np.linalg.norm(r)
u = np.cross(r, d)
s = (H / 2) / c["orthographicHalfHeight"]
def pix(p):
    q = np.array(p) - T
    return W / 2 + (q @ r) * s, H / 2 - (q @ u) * s
x, y = pix((float(px), float(py), float(pz)))
h = float(size) * s / 2
box = (int(x - h * 1.15), int(y - h), int(x + h * 1.15), int(y + h))
o = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), im.getpixel((5, 5)))
o.paste(im.crop((max(box[0], 0), max(box[1], 0), min(box[2], W), min(box[3], H))), (max(-box[0], 0), max(-box[1], 0)))
dr = ImageDraw.Draw(o)
f = font(max(28, o.height // 28))
rad = max(18, o.height // 40)
for m in marks:
    lab, xyz = m.rsplit("@", 1)
    X, Y = pix(tuple(map(float, xyz.split(","))))
    X, Y = X - box[0], Y - box[1]
    dr.ellipse((X - rad, Y - rad, X + rad, Y + rad), outline="#0050ff", width=5)
    if lab:
        dr.text((X + rad + 6, Y - rad), lab, fill="#0050ff", font=f, stroke_width=4, stroke_fill="white")
o.save(out)
