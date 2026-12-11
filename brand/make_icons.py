"""Renders the PNG app icons from the flat logo in brand/logo.svg (Pillow, drawn at 8x then downsampled).
Usage: python brand/make_icons.py docs"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

S = 8  # supersampling
NAVY, WHITE, GREEN = (15, 29, 51), (255, 255, 255), (31, 179, 107)


def icon(size, maskable=False):
    W = size * S
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if maskable:
        d.rectangle([0, 0, W, W], fill=NAVY)
    else:
        d.rounded_rectangle([0, 0, W - 1, W - 1], radius=W * 12 / 64, fill=NAVY)
    sc = 0.78 if maskable else 1.0          # maskable icons keep the mark inside the safe zone
    k = W / 64 * sc
    P = lambda v: W / 2 + (v - 32) * k
    r, sw = 16 * k, 7 * k                   # the "C": radius 16, stroke 7, open on the right (45..315 deg)
    cx = cy = P(32)
    d.arc([cx - r - sw / 2, cy - r - sw / 2, cx + r + sw / 2, cy + r + sw / 2], 45, 315, fill=WHITE, width=round(sw))
    dr = 5 * k
    d.ellipse([P(46) - dr, cy - dr, P(46) + dr, cy + dr], fill=GREEN)
    return img.resize((size, size), Image.LANCZOS)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    for n in (32, 180, 192, 512):
        icon(n).save(out / f"icon-{n}.png")
    icon(180).save(out / "apple-touch-icon.png")
    icon(512, maskable=True).save(out / "icon-maskable-512.png")
