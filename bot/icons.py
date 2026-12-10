"""Draws the app icons as PNGs with the standard library only (no Pillow)."""
import struct
import zlib
from pathlib import Path

BG = (11, 15, 23)
BG2 = (26, 36, 64)
LINE = (34, 197, 94)
# Heartbeat line, in a 0..1 box
PTS = [(0.12, 0.56), (0.34, 0.56), (0.42, 0.40), (0.50, 0.74),
       (0.60, 0.26), (0.68, 0.56), (0.88, 0.56)]


def _seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
    t = 0.0 if t < 0 else 1.0 if t > 1 else t
    cx, cy = ax + t * dx - px, ay + t * dy - py
    return (cx * cx + cy * cy) ** 0.5


def _png(size, scale, rounded):
    pad = (1 - scale) / 2
    pts = [((pad + x * scale) * size, (pad + y * scale) * size) for x, y in PTS]
    segs = list(zip(pts, pts[1:]))
    half = size * 0.045 * scale / 0.8
    rad = size * 0.22
    rows = []
    for y in range(size):
        row = bytearray([0])
        py = y + 0.5
        for x in range(size):
            px = x + 0.5
            # rounded-square mask
            a = 1.0
            if rounded:
                qx = max(rad - px, px - (size - rad), 0)
                qy = max(rad - py, py - (size - rad), 0)
                a = min(max(rad - (qx * qx + qy * qy) ** 0.5 + 0.5, 0), 1)
            g = min(((px / size) ** 2 + (py / size) ** 2) ** 0.5, 1)
            col = [BG2[i] + (BG[i] - BG2[i]) * g for i in range(3)]
            d = min(_seg_dist(px, py, *a_, *b_) for a_, b_ in segs)
            s = min(max(half - d + 0.5, 0), 1)
            glow = max(0, 1 - (d - half) / (half * 2.5)) * 0.25 if d > half else 0
            k = max(s, glow)
            col = [c + (LINE[i] - c) * k for i, c in enumerate(col)]
            row += bytes([int(col[0]), int(col[1]), int(col[2]), int(a * 255)])
        rows.append(bytes(row))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(rows), 9))
            + chunk(b"IEND", b""))


ICONS = {
    "icon-192.png": (192, 0.8, True),
    "icon-512.png": (512, 0.8, True),
    "icon-maskable-512.png": (512, 0.62, False),
    "apple-touch-icon.png": (180, 0.8, False),
}


def ensure(docs_dir):
    """Write any icon that is missing. Cheap after the first run."""
    docs = Path(docs_dir)
    docs.mkdir(parents=True, exist_ok=True)
    for name, (size, scale, rounded) in ICONS.items():
        p = docs / name
        if not p.exists():
            p.write_bytes(_png(size, scale, rounded))


if __name__ == "__main__":
    ensure(Path(__file__).resolve().parent.parent / "docs")
