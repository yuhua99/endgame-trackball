"""Render matching views of the working and rebuilt bottom shells."""
from pathlib import Path
import subprocess

import am

from assembly import load


if __name__ == "__main__":
    out = Path("tmp/figures")
    out.mkdir(parents=True, exist_ok=True)
    old = load()["bottom"]["bottom"]
    new = am.load("shell/bottom_clean.3mf")["bottom_clean"]
    rows = []
    for view, label, size in [("top", "內面・USB-C 朝上", 116),
                              ("bottom", "外底", 116), ("iso", "後側斜視", 135),
                              ((0, -1, .17), "後側輪窗", 100)]:
        paths = []
        for name, part in [("current", old), ("clean", new)]:
            path = out / f"bottom_{name}_{view}.png"
            am.snapshot({"bottom": part}, path, view=view, at=(0, -2, 5),
                        size=size, px=(1200, 1200))
            paths.append(str(path))
        rows.append("|".join([label, *paths]))
    subprocess.run(["uv", "run", ".agents/skills/figures/scripts/ba_sheet.py",
                    out / "bottom_clean.png", "底殼｜現行與參數化重建", *rows], check=True)
