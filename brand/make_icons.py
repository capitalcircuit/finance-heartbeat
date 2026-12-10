"""Renders PNG app icons matching brand/logo.svg (Pillow, drawn at 8x then downsampled)."""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = 8  # supersampling


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def hexc(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def icon(size, maskable=False):
    W = size * S
    k = W / 64  # logo units -> pixels
    pad = 0.12 if maskable else 0  # maskable icons need a safe zone
    img = Image.new("RGBA", (W, W))
    # background gradient (diagonal)
    bg = Image.new("RGB", (W, W))
    px = bg.load()
    c0, c1 = hexc("#1b2847"), hexc("#0b0f17")
    for y in range(0, W, S):
        for x in range(0, W, S):
            col = lerp(c0, c1, (x + y) / (2 * W))
            for dy in range(S):
                for dx in range(S):
                    px[x + dx, y + dy] = col
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, W - 1], radius=0 if maskable else 14 * k, fill=255)
    img.paste(bg, (0, 0), mask)

    sc = (1 - 2 * pad)
    P = lambda x, y: (W * pad + x * k * sc, W * pad + y * k * sc)
    w = lambda v: max(1, round(v * k * sc))
    d = ImageDraw.Draw(img)

    # C trace: smooth thick arc (Pillow angles run clockwise from 3 o'clock), blended in a few overlapping bands
    cx, cy, r = 32, 32, 20.5
    X0, Y0 = P(cx - r, cy - r); X1, Y1 = P(cx + r, cy + r)
    bands = 9
    for i in range(bands):
        a0 = 45 + 270 * i / bands
        a1 = 45 + 270 * (i + 1) / bands + (1.5 if i < bands - 1 else 0)
        col = lerp(hexc("#3b82f6"), hexc("#60a5fa"), i / (bands - 1))
        d.arc([X0, Y0, X1, Y1], a0, a1, fill=col, width=w(5))
    for ang in (-45, 45):
        x, y = cx + r * math.cos(math.radians(ang)), cy + r * math.sin(math.radians(ang))
        rr = 3.6 * k * sc
        X, Y = P(x, y)
        d.ellipse([X - rr - w(1.3), Y - rr - w(1.3), X + rr + w(1.3), Y + rr + w(1.3)], fill=hexc("#60a5fa"))
        d.ellipse([X - rr + w(1.3), Y - rr + w(1.3), X + rr - w(1.3), Y + rr - w(1.3)], fill=hexc("#0b0f17"))
    d.line([P(15, 32), P(9, 32)], fill=hexc("#3b82f6"), width=w(2.5))
    X, Y = P(8, 32); rr = 2.4 * k * sc
    d.ellipse([X - rr, Y - rr, X + rr, Y + rr], fill=hexc("#60a5fa"))

    # heartbeat with glow
    pts = [P(*p) for p in ((19, 37), (25, 37), (28.5, 30), (33, 42), (38, 22), (42, 32), (47, 32), (55, 24))]
    arrow = [P(50.5, 22.6), P(56, 23.2), P(55.4, 28.7)]
    glow = Image.new("RGBA", (W, W))
    g = ImageDraw.Draw(glow)
    g.line(pts, fill=(34, 197, 94, 150), width=w(7), joint="curve")
    glow = glow.filter(ImageFilter.GaussianBlur(2.2 * k))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img)
    green = hexc("#22c55e")
    d.line(pts, fill=green, width=w(3.6), joint="curve")
    d.line(arrow, fill=green, width=w(3.2), joint="curve")
    for p in pts + arrow:  # round caps / joins
        rr = w(3.6) / 2
        d.ellipse([p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], fill=green)
    return img.resize((size, size), Image.LANCZOS)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for n in (32, 180, 192, 512):
        icon(n).save(out / f"icon-{n}.png")
    icon(512, maskable=True).save(out / "icon-maskable-512.png")
    print("icons written to", out)
