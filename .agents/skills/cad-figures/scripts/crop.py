import sys, json
import numpy as np
from PIL import Image
png, js, px, py, pz, size, out = sys.argv[1:]
c = json.load(open(js))["settledCamera"]
im = Image.open(png).convert("RGB")
W, H = im.size
P, T, U = (np.array(c[k]) for k in ("position", "target", "up"))
d = (T - P) / np.linalg.norm(T - P)
r = np.cross(d, U); r /= np.linalg.norm(r)
u = np.cross(r, d)
s = (H / 2) / c["orthographicHalfHeight"]
p = np.array([float(px), float(py), float(pz)]) - T
x, y = W / 2 + (p @ r) * s, H / 2 - (p @ u) * s
h = float(size) * s / 2
box = (int(x - h * 1.15), int(y - h), int(x + h * 1.15), int(y + h))
o = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), im.getpixel((5, 5)))
o.paste(im.crop((max(box[0], 0), max(box[1], 0), min(box[2], W), min(box[3], H))), (max(-box[0], 0), max(-box[1], 0)))
o.save(out)
