"""Is the grid's profit real or an artifact of coarse bars? Same grid (2% / 5 lots / stop, long and short side, Hyperliquid
fees) on the SAME coins and dates with 60-, 15- and 5-minute bars (all built from the 5-minute archive), and with fills
that require price to trade 0.05% THROUGH the level. Real edges should not depend much on bar size.
    python3 research/grid_resolution.py"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.argv = [sys.argv[0], "hl"]
import high_winrate as W
import hl_grid2 as G

HERE = Path(__file__).parent
START = int(datetime(2023, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)


def bars(rows, minutes):
    tf = minutes * 60_000
    agg = {}
    for t, o, h, l, c, v in rows:
        if t < START:
            continue
        k = t // tf * tf
        a = agg.get(k)
        if a is None:
            agg[k] = [k, o, h, l, c]
        else:
            a[2] = max(a[2], h); a[3] = min(a[3], l); a[4] = c
    rs = [agg[k] for k in sorted(agg)]
    return {"t": [r[0] for r in rs], "o": [r[1] for r in rs], "h": [r[2] for r in rs], "l": [r[3] for r in rs],
            "c": [r[4] for r in rs], "fund": {}, "base": 0.0000125 * minutes / 60}


def through(c, x):
    """Shrink each bar's range by x on both sides: a level counts as filled only if price went x beyond it."""
    d = dict(c)
    d["h"] = [h * (1 - x) for h in c["h"]]
    d["l"] = [l * (1 + x) for l in c["l"]]
    return d


def run(c):
    _, L = W.grid(c, .02, 5, True)
    _, S = G.short_grid(c, .02, 5)
    yrs = (L[-1][0] - L[0][0]) / (365 * 86400_000)
    ann = lambda a, b: ((b / a) ** (1 / yrs) - 1) * 100 if b > 0 else -100
    return ann(L[0][1], L[-1][1]), ann(S[0][1], S[-1][1]), ann(0.5 * L[0][1] + 0.5 * S[0][1], 0.5 * L[-1][1] + 0.5 * S[-1][1])


W.MAKER, W.TAKER = 0.00015, 0.00045
print("2023-01 to 2026-11, % per year: long grid / short grid / two-sided (50/50)")
for f in sorted((HERE / "bn_data_5m").glob("*.json")):
    rows = json.loads(f.read_text())
    out = []
    for m in (60, 15, 5):
        c = bars(rows, m)
        l, s, b = run(c)
        out.append(f"{m:2d}m {l:+6.0f}/{s:+5.0f}/{b:+5.0f}")
    l, s, b = run(through(bars(rows, 5), 0.0005))
    out.append(f"5m+0.05% thru {l:+6.0f}/{s:+5.0f}/{b:+5.0f}")
    print(f"{f.stem:5s} " + " | ".join(out), flush=True)
