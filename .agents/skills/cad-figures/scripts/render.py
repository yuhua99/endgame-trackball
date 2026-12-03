# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Render a cad model big, crop a window SIZE mm tall around a 3D point, and ring marked points.

--camera JSON ignores orthographicHalfHeight, so the zoom is the crop."""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from figfont import font

a = argparse.ArgumentParser(description=__doc__)
a.add_argument("id")
a.add_argument("out")
a.add_argument("--camera", required=True, help='{"position":[x,y,z],"target":[x,y,z],"up":[0,0,1]}')
a.add_argument("--at", required=True, help="X,Y,Z the crop centres on")
a.add_argument("--size", type=float, required=True, help="crop height in mm")
a.add_argument("--display", default="solid", help="xray sees inside")
a.add_argument("--mark", action="append", default=[], help="'label@X,Y,Z', ringed in blue; repeatable")
args = a.parse_args()

with tempfile.TemporaryDirectory() as tmp:
    big = Path(tmp) / "big.png"
    snap = subprocess.run(["cad", "model", "snapshot", args.id, str(big), "--camera", args.camera, "--display", args.display,
                           "--width", "3200", "--height", "2700", "--json"], capture_output=True, text=True)
    if snap.returncode:
        err = snap.stdout + snap.stderr
        hint = "\nthe window box sliced a face into slivers: move it 0.1-0.2 mm" if "BRepCheck" in err or "Standard_NullObject" in err else ""
        sys.exit(err + hint)
    c = json.loads(snap.stdout)["settledCamera"]
    im = Image.open(big).convert("RGB")
W, H = im.size
P, T, U = (np.array(c[k]) for k in ("position", "target", "up"))
d = (T - P) / np.linalg.norm(T - P)
r = np.cross(d, U)
r /= np.linalg.norm(r)
u = np.cross(r, d)
s = (H / 2) / c["orthographicHalfHeight"]


def pix(xyz):
    q = np.array([float(v) for v in xyz.split(",")]) - T
    return W / 2 + (q @ r) * s, H / 2 - (q @ u) * s


x, y = pix(args.at)
h = args.size * s / 2
box = (int(x - h * 1.15), int(y - h), int(x + h * 1.15), int(y + h))
o = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), im.getpixel((5, 5)))
o.paste(im.crop((max(box[0], 0), max(box[1], 0), min(box[2], W), min(box[3], H))), (max(-box[0], 0), max(-box[1], 0)))
dr = ImageDraw.Draw(o)
rad = max(18, o.height // 40)
for m in args.mark:
    lab, xyz = m.rsplit("@", 1)
    X, Y = pix(xyz)
    X, Y = X - box[0], Y - box[1]
    dr.ellipse((X - rad, Y - rad, X + rad, Y + rad), outline="#0050ff", width=5)
    if lab:
        dr.text((X + rad + 6, Y - rad), lab, fill="#0050ff", font=font(max(28, o.height // 28)), stroke_width=4, stroke_fill="white")
o.save(args.out)
