from pathlib import Path
from PIL import ImageFont
NOTO = Path.home() / ".local/share/fonts/NotoSansTC.ttf"


def font(size):
    f = ImageFont.truetype(str(NOTO), size)
    f.set_variation_by_axes([500])
    return f
