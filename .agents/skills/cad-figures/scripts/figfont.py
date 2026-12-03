import sys
from pathlib import Path
from PIL import ImageFont
NOTO = Path.home() / ".local/share/fonts/NotoSansTC.ttf"
URL = "https://github.com/google/fonts/raw/main/ofl/notosanstc/NotoSansTC%5Bwght%5D.ttf"


def font(size):
    if not NOTO.exists():
        sys.exit(f"missing {NOTO}, which draws Chinese and Latin alike; install it: mkdir -p {NOTO.parent} && curl -sSL -o {NOTO} '{URL}'")
    f = ImageFont.truetype(str(NOTO), size)
    f.set_variation_by_axes([500])
    return f
