"""5-minute and 15-minute tests (Binance archive bars, Hyperliquid fees: maker 0.015%, taker 0.045% + 0.02% slippage per
market order on these liquid coins). Settings fixed before running. In-sample 2021-22, out-of-sample 2023-26.
Fills are conservative: a limit order fills only if price trades THROUGH it (by 0.01%); a position can't exit in the bar it
was filled; when a bar touches both a stop and a target, the stop counts.

1. Grid (limit orders): high_winrate.grid with spacing 0.3 / 0.5 / 1%, 5 lots, stop on.
2. Band fade (limit orders): each bar, a buy rests k sigma below the close and a sell k sigma above (sigma = std of bar
   returns over the last day). Filled -> take profit with a limit at half the distance back; else exit at market after
   `hold` bars.
3. Breakout (market orders): close above the highest high of the last L bars -> long (below the lowest low -> short), hold.
4. Fade a big bar (market orders): bar return beyond 3 sigma -> trade the other way, hold.

    python3 research/intraday.py 5     (or 15)
"""
import json
import math
import statistics as st
import sys
from datetime import datetime, timezone
from pathlib import Path

sys_tf = int(sys.argv[1]) if len(sys.argv) > 1 else 5
sys.argv = [sys.argv[0], "hl"]
import high_winrate as W   # noqa: E402  (grid engine; SRC=hl gives Hyperliquid fees)

HERE = Path(__file__).parent
TF = sys_tf * 60_000
SPLIT = int(datetime(2023, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
MAKER, TAKER, SLIP = 0.00015, 0.00045, 0.0002
THRU = 0.0001
BARS_DAY = 24 * 60 // sys_tf


def load():
    coins = {}
    for f in (HERE / "bn_data_5m").glob("*.json"):
        rows = json.loads(f.read_text())
        if sys_tf != 5:   # build 15-minute bars from 5-minute ones
            agg = {}
            for t, o, h, l, c, v in rows:
                k = t // TF * TF
                a = agg.get(k)
                if a is None:
                    agg[k] = [k, o, h, l, c, v]
                else:
                    a[2] = max(a[2], h); a[3] = min(a[3], l); a[4] = c; a[5] += v
            rows = [agg[k] for k in sorted(agg)]
        t = [r[0] for r in rows]
        cl = [r[4] for r in rows]
        r1 = [0.0] + [cl[i] / cl[i - 1] - 1 for i in range(1, len(cl))]
        cs, cq = [0.0], [0.0]
        for x in r1:
            cs.append(cs[-1] + x); cq.append(cq[-1] + x * x)
        # funding: Hyperliquid base rate 0.00125%/hour spread over bars (real funding not in this data set)
        coins[f.stem] = {"t": t, "o": [r[1] for r in rows], "h": [r[2] for r in rows], "l": [r[3] for r in rows], "c": cl,
                         "cs": cs, "cq": cq, "fund": {}, "base": 0.0000125 * sys_tf / 60}
    return coins


def sigma(c, i, n=BARS_DAY):
    if i <= n:
        return None
    s1 = c["cs"][i + 1] - c["cs"][i + 1 - n]; s2 = c["cq"][i + 1] - c["cq"][i + 1 - n]
    return math.sqrt(max(s2 / n - (s1 / n) ** 2, 0)) or None


def report(lab, tr, bars):
    """tr = [(t, net)] ; prints in/out per-trade stats, t by day, trades per day."""
    out = []
    for per, sel in (("in", lambda t: t < SPLIT), ("out", lambda t: t >= SPLIT)):
        r = [x for t, x in tr if sel(t)]
        if len(r) < 20:
            out.append(f"{per}: n={len(r)}"); continue
        days = {}
        for t, x in tr:
            if sel(t): days.setdefault(t // 86400_000, []).append(x)
        dm = [sum(v) for v in days.values()]
        td = st.mean(dm) / (st.pstdev(dm) / math.sqrt(len(dm))) if st.pstdev(dm) else 0
        span = (max(t for t, _ in tr if sel(t)) - min(t for t, _ in tr if sel(t))) / 86400_000 or 1
        out.append(f"{per}: n={len(r):6d} {len(r)/span:5.1f}/day avg {st.mean(r)*100:+.3f}% win {sum(x>0 for x in r)/len(r)*100:3.0f}% "
                   f"t(days) {td:+5.1f}")
    print(f"  {lab:40s} " + " | ".join(out))


def band_fade(c, k, hold):
    t, o, h, l, cl = c["t"], c["o"], c["h"], c["l"], c["c"]
    tr, i, N = [], BARS_DAY + 1, len(t)
    while i < N - hold - 1:
        s = sigma(c, i)
        if not s:
            i += 1; continue
        lo_lvl, hi_lvl = cl[i] * (1 - k * s), cl[i] * (1 + k * s)
        j = i + 1
        side = 1 if l[j] < lo_lvl * (1 - THRU) else (-1 if h[j] > hi_lvl * (1 + THRU) else 0)
        if side == 0 or t[j] - t[i] != TF:
            i += 1; continue
        if l[j] < lo_lvl * (1 - THRU) and h[j] > hi_lvl * (1 + THRU):   # both touched in one bar: skip (ambiguous)
            i += 1; continue
        fill = lo_lvl if side == 1 else hi_lvl
        tp = fill * (1 + side * k * s / 2)
        r = None
        for m in range(j + 1, min(j + 1 + hold, N)):
            if (side == 1 and h[m] > tp * (1 + THRU)) or (side == -1 and l[m] < tp * (1 - THRU)):
                r = side * (tp / fill - 1) - 2 * MAKER; break
        else:
            m = min(j + hold, N - 1)
        if r is None:
            r = side * (cl[m] / fill - 1) - MAKER - TAKER - SLIP
        tr.append((t[j], r - c["base"] * (m - j) * side))
        i = m
    return tr


def breakout(c, L, hold):
    t, h, l, cl = c["t"], c["h"], c["l"], c["c"]
    tr, i, N = [], L + 1, len(t)
    while i < N - hold:
        up, dn = cl[i] > max(h[i - L:i]), cl[i] < min(l[i - L:i])
        if not (up or dn) or t[i + hold] - t[i] != hold * TF:
            i += 1; continue
        side = 1 if up else -1
        tr.append((t[i], side * (cl[i + hold] / cl[i] - 1) - 2 * (TAKER + SLIP) - c["base"] * hold * side))
        i += hold
    return tr


def fade_bar(c, hold):
    t, cl = c["t"], c["c"]
    tr, i, N = [], BARS_DAY + 2, len(t)
    while i < N - hold:
        s = sigma(c, i - 1)
        r0 = cl[i] / cl[i - 1] - 1
        if not s or abs(r0) < 3 * s or t[i + hold] - t[i] != hold * TF:
            i += 1; continue
        side = -1 if r0 > 0 else 1
        tr.append((t[i], side * (cl[i + hold] / cl[i] - 1) - 2 * (TAKER + SLIP) - c["base"] * hold * side))
        i += hold
    return tr


def main():
    coins = load()
    names = sorted(coins)
    print(f"{sys_tf}-minute bars, {len(coins)} coins ({', '.join(names)}), Hyperliquid fees. in = 2021-22, out = 2023-26\n")

    print("1. GRID (limit orders), 5 lots, stop on. Per coin: CAGR, max drawdown, win %, closed lots per day")
    W.MAKER, W.TAKER = MAKER, TAKER
    for s in (0.003, 0.005, 0.01):
        for per, sel in (("in ", lambda t: t < SPLIT), ("out", lambda t: t >= SPLIT)):
            parts = []
            for n in names:
                closed, curve = W.grid(coins[n], s, 5, True)
                pts = [(t, e) for t, e in curve if sel(t)]
                if len(pts) < BARS_DAY * 30:
                    continue
                peak, mdd = pts[0][1], 0
                for _, e in pts:
                    peak = max(peak, e); mdd = min(mdd, e / peak - 1)
                yrs = (pts[-1][0] - pts[0][0]) / (365 * 86400_000)
                cagr = (pts[-1][1] / pts[0][1]) ** (1 / yrs) - 1 if pts[-1][1] > 0 else -1
                cr = [x for t, x in closed if sel(t)]
                parts.append(f"{n} {cagr*100:+.0f}%/{mdd*100:.0f}%/{(sum(x>0 for x in cr)/len(cr)*100) if cr else 0:.0f}%/{len(cr)/(yrs*365):.0f}")
            print(f"  spacing {s*100:.1f}% {per}: " + "  ".join(parts))

    print("\n2. BAND FADE (limit entries, limit take-profit, market exit on timeout)")
    for k in (2, 3):
        for hold in (12, 48):
            report(f"k={k} sigma, timeout {hold} bars, all coins", [x for n in names for x in band_fade(coins[n], k, hold)], hold)

    print("\n3. BREAKOUT (market orders)")
    for L, hold in ((48, 12), (48, 48), (144, 48)):
        report(f"break {L}-bar high/low, hold {hold} bars", [x for n in names for x in breakout(coins[n], L, hold)], hold)

    print("\n4. FADE A 3-SIGMA BAR (market orders)")
    for hold in (3, 12):
        report(f"hold {hold} bars", [x for n in names for x in fade_bar(coins[n], hold)], hold)


if __name__ == "__main__":
    main()
