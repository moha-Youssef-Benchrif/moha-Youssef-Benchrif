"""One-off helper: turn the GitHub avatar into assets/ascii-avatar.txt.

Usage: python scripts/make_ascii_avatar.py avatar.png [cols] [rows] [x0,y0,x1,y1]
Requires Pillow. The generated text file is committed, so the daily/terminal
SVG generator itself has no third-party dependency.
"""
import sys
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps

RAMP = " .,:;-=+*#%@"


def main() -> None:
    src = Path(sys.argv[1])
    cols = int(sys.argv[2]) if len(sys.argv) > 2 else 58
    rows = int(sys.argv[3]) if len(sys.argv) > 3 else 29
    img = Image.open(src).convert("L")
    if len(sys.argv) > 4:
        box = tuple(int(v) for v in sys.argv[4].split(","))
    else:
        side = min(img.size)
        left, top = (img.width - side) // 2, (img.height - side) // 2
        box = (left, top, left + side, top + side)
    img = img.crop(box)
    img = ImageOps.autocontrast(img, cutoff=6)
    # Darken mid-tones so the dark background maps to blanks and the glowing
    # subject stands out.
    img = img.point(lambda v: int(255 * (v / 255) ** 1.5))
    img = ImageEnhance.Contrast(img).enhance(1.3)
    img = img.resize((cols, rows), Image.LANCZOS)
    lines = []
    for y in range(rows):
        row = "".join(RAMP[int(img.getpixel((x, y)) / 256 * len(RAMP))] for x in range(cols))
        lines.append(row.rstrip())
    out = Path(__file__).resolve().parent.parent / "assets" / "ascii-avatar.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
