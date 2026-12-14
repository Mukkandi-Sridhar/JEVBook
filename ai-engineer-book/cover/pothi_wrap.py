"""Pothi.com paperback cover: a flattened, print-safe one-piece wrap (back, spine, front) built from the India cover.

Run after `python3 cover/print_wrap.py` (which writes release/print-india/cover-india-9.5mm.pdf):
    python3 cover/pothi_wrap.py [--spine-mm 9.65] [--dpi 600]

Why flattened: the vector cover uses transparency (the sun's glow, soft gradients, the faint sea of words). A first
print run from another printer came back with a poor cover, and transparency is what cheap presses most often
mishandle. Here the whole wrap is rendered once by Poppler at 600 dpi and placed as a single image, so the press has
nothing left to interpret. Text at 600 dpi stays sharp in print.

Pothi's rules (pothi.com/print-book-cover-specification): 0.2 inch bleed on every outer edge, spine width
0.001968 inch per page (193 pages = 9.65 mm; Pothi may count 194 = 9.70 mm). Use the width Pothi's cover step shows.
The extra bleed (5.08 mm instead of 3 mm) is made by repeating the edge pixels, and a wider spine by adding spine
colour on both sides; neither touches anything inside the trim.

Writes release/pothi/cover-pothi-<spine>mm.pdf and a -guides.pdf copy marking trim (red), spine (blue) and a 6 mm
safe area (green), for checking only.
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "release" / "print-india" / "cover-india-9.5mm.pdf"
DEST = ROOT / "release" / "pothi"

TW, TH = 176, 250                 # trim, mm
OLD_B, OLD_S = 3, 9.5             # the India cover's bleed and spine, mm
SPINE = (0x10, 0x16, 0x3A)        # spine colour, #10163A

ap = argparse.ArgumentParser()
ap.add_argument("--spine-mm", type=float, default=9.65)
ap.add_argument("--dpi", type=int, default=600)
ap.add_argument("--bleed-mm", type=float, default=0.2 * 25.4,
                help="Pothi's 0.2 in by default; 3 for other printers (then no rounding to Pothi's size, and the files "
                     "go to release/print-flat/)")
a = ap.parse_args()
S, DPI, NEW_B = a.spine_mm, a.dpi, a.bleed_mm
POTHI = abs(NEW_B - 0.2 * 25.4) < 0.01
if not POTHI:
    DEST = ROOT / "release" / "print-flat"


def px(mm):
    return round(mm / 25.4 * DPI)


def pad(im, left=0, right=0, top=0, bottom=0):
    """Grow an image by repeating its edge rows and columns (bleed that is cut off when the book is trimmed)."""
    w, h = im.size
    out = Image.new("RGB", (w + left + right, h + top + bottom))
    out.paste(im, (left, top))
    if left:
        out.paste(im.crop((0, 0, 1, h)).resize((left, h)), (0, top))
    if right:
        out.paste(im.crop((w - 1, 0, w, h)).resize((right, h)), (left + w, top))
    W = out.size[0]
    if top:
        out.paste(out.crop((0, top, W, top + 1)).resize((W, top)), (0, 0))
    if bottom:
        out.paste(out.crop((0, top + h - 1, W, top + h)).resize((W, bottom)), (0, top + h))
    return out


with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(["pdftoppm", "-r", str(DPI), "-png", "-singlefile", str(SRC), f"{tmp}/c"], check=True)
    old = Image.open(f"{tmp}/c.png").convert("RGB")

# Cut the old wrap into its three panels (all at the old 3 mm bleed top and bottom).
x1, x2 = px(OLD_B + TW), px(OLD_B + TW + OLD_S)
back, spine, front = old.crop((0, 0, x1, old.height)), old.crop((x1, 0, x2, old.height)), old.crop((x2, 0, old.width, old.height))

grow = px(NEW_B) - px(OLD_B)                      # extra bleed, each outer edge
back = pad(back, left=grow, top=grow, bottom=grow)
front = pad(front, right=grow, top=grow, bottom=grow)
sw = px(S)
new_spine = Image.new("RGB", (sw, spine.height), SPINE)
new_spine.paste(spine, ((sw - spine.width) // 2, 0))
new_spine = pad(new_spine, top=grow, bottom=grow)

H = back.height
wrap = Image.new("RGB", (back.width + sw + front.width, H))
wrap.paste(back, (0, 0))
wrap.paste(new_spine, (back.width, 0))
wrap.paste(front, (back.width + sw, 0))

# Pothi rounds B5 to 6.93 x 9.84 in and flags a cover even 0.003 in larger, so trim the outer bleed evenly to
# exactly Pothi's expected size (at most a pixel or two, all of it bleed).
PW, PH = (6.93, 9.84) if POTHI else (TW / 25.4, TH / 25.4)
want_w = round((2 * PW + 2 * NEW_B / 25.4) * DPI) + sw
want_h = round((PH + 2 * NEW_B / 25.4) * DPI)
dx, dy = wrap.width - want_w, wrap.height - want_h
wrap = wrap.crop((dx // 2, dy // 2, dx // 2 + want_w, dy // 2 + want_h))
W_mm, H_mm = wrap.width / DPI * 25.4, wrap.height / DPI * 25.4
DEST.mkdir(parents=True, exist_ok=True)
tag = f"{S:g}"
prefix = "cover-pothi" if POTHI else "cover-flat"


def guides(im):
    g = im.copy()
    d = ImageDraw.Draw(g)
    lw = max(2, px(0.25))
    b, t = px(NEW_B), px(TW)
    d.rectangle((b, b, g.width - b, g.height - b), outline=(255, 0, 0), width=lw)
    d.rectangle((b + t, b, b + t + sw, g.height - b), outline=(0, 0, 255), width=lw)
    for x0 in (b, b + t + sw):
        d.rectangle((x0 + px(6), b + px(6), x0 + t - px(6), g.height - b - px(6)), outline=(0, 150, 0), width=lw)
    return g


for im, name in [(wrap, f"{prefix}-{tag}mm.pdf"), (guides(wrap), f"{prefix}-{tag}mm-guides.pdf")]:
    im.save(DEST / name, "PDF", resolution=DPI, quality=95, title="Ship Real AI (cover)", author="Sridhar Mukkandi")

print(f"cover {W_mm:.2f} x {H_mm:.2f} mm = {W_mm / 25.4:.3f} x {H_mm / 25.4:.3f} in "
      f"(spine {S:g} mm, bleed {NEW_B:.2f} mm), {wrap.width} x {wrap.height} px at {DPI} dpi")
