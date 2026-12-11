"""A fixed set of long and short strategies on ALL Hyperliquid memecoins (daily, 2023-2026, delisted included).
Costs: 0.045% fee + 0.20% slippage per side on every position change; funding: longs pay 15%/yr, shorts pay 10%/yr
(conservative both ways). Close-to-close daily returns; positions decided with data up to the previous close.
Periods: 2023-24 (meme mania) vs 2025-26 (meme crash). Portfolio = equal weight across the memes with a position that day.
    python3 research/meme_strats.py
"""
import math
import statistics as st
from datetime import datetime, timezone

from short_memes import DAY, MEMES, SPLIT, load

COST = 0.00045 + 0.0020
FL, FS = 0.15 / 365, 0.10 / 365


def series(p):
    ks = sorted(p)
    return ks, [p[k] for k in ks]


def per_coin_positions(rule, ks, c):
    """rule(c, i) -> position for day i+1 decided at close i (1 long, -1 short, 0 flat). Returns {day: pos} for day i+1."""
    out = {}
    hold_until, hold_pos = -1, 0
    for i in range(1, len(c) - 1):
        if ks[i + 1] - ks[i] != DAY:
            continue
        pos, hold = rule(c, i)
        if hold:                         # event rules hold a fixed number of days
            if i > hold_until and pos:
                hold_until, hold_pos = i + hold - 1, pos
            out[ks[i + 1]] = hold_pos if i <= hold_until else 0
        else:
            out[ks[i + 1]] = pos
    return out


def ma(c, i, n):
    return sum(c[i - n + 1:i + 1]) / n if i >= n - 1 else None


RULES = {
    "A trend long MA20": lambda c, i: ((1 if (m := ma(c, i, 20)) and c[i] > m else 0), 0),
    "A trend long MA50": lambda c, i: ((1 if (m := ma(c, i, 50)) and c[i] > m else 0), 0),
    "B trend long/short MA20": lambda c, i: ((0 if not (m := ma(c, i, 20)) else (1 if c[i] > m else -1)), 0),
    "B trend long/short MA50": lambda c, i: ((0 if not (m := ma(c, i, 50)) else (1 if c[i] > m else -1)), 0),
    "E breakout 30d high, hold 7d": lambda c, i: ((1 if i >= 30 and c[i] > max(c[i - 30:i]) else 0), 7),
    "F dip -30% in 3d, hold 3d": lambda c, i: ((1 if i >= 3 and c[i] / c[i - 3] - 1 < -0.30 else 0), 3),
    "G pump +50% in 3d, short 3d": lambda c, i: ((-1 if i >= 3 and c[i] / c[i - 3] - 1 > 0.50 else 0), 3),
    "H trend short below MA20": lambda c, i: ((-1 if (m := ma(c, i, 20)) and c[i] < m else 0), 0),
}


def daily_pnl(px, coin_pos):
    """coin_pos {coin: {day: pos}} -> list of (day, portfolio return, n_positions)."""
    days = sorted({d for v in coin_pos.values() for d in v})
    prev, out = {}, []
    for d in days:
        act = {n: v[d] for n, v in coin_pos.items() if v.get(d)}
        w = 1 / len(act) if act else 0
        r = 0.0
        for n, pos in act.items():
            p = px[n]
            if d - DAY in p and d in p:
                r += w * (pos * (p[d] / p[d - DAY] - 1) - (FL if pos > 0 else FS))
        cur = {n: w * pos for n, pos in act.items()}
        r -= COST * sum(abs(cur.get(n, 0) - prev.get(n, 0)) for n in set(cur) | set(prev))
        prev = cur
        out.append((d, r, len(act)))
    return out


def stats(r):
    if len(r) < 30:
        return "n/a (too few days)"
    eq, pk, dd = 1.0, 1.0, 0.0
    for x in r:
        eq *= 1 + x; pk = max(pk, eq); dd = min(dd, eq / pk - 1)
    yrs = len(r) / 365
    sd = st.pstdev(r)
    return f"{(eq ** (1 / yrs) - 1) * 100 if eq > 0 else -100:+7.1f}%/yr Sharpe {st.mean(r) / sd * math.sqrt(365) if sd else 0:+.2f} maxDD {dd * 100:4.0f}%"


def rotation(px, memes, reverse):
    """Weekly: long the 3 best 7-day performers, short the 3 worst (reverse=True flips it). Equal weight, 6 positions."""
    days = sorted({d for n in memes for d in px[n]})
    pos, out = {}, {}
    for k, d in enumerate(days):
        if k % 7 == 0:
            sc = [(px[n][d - DAY] / px[n][d - 8 * DAY] - 1, n) for n in memes
                  if d - DAY in px[n] and d - 8 * DAY in px[n] and d in px[n]]
            pos = {}
            if len(sc) >= 10:
                sc.sort()
                lo, hi = [n for _, n in sc[:3]], [n for _, n in sc[-3:]]
                for n in hi:
                    pos[n] = -1 if reverse else 1
                for n in lo:
                    pos[n] = 1 if reverse else -1
        for n, p in pos.items():
            out.setdefault(n, {})[d] = p
    return out


def main():
    px = load()
    memes = sorted(MEMES & set(px))
    print(f"{len(memes)} memecoins. Costs 0.245%/side, funding longs -15%/yr, shorts -10%/yr.\n")
    results = {}
    for name, rule in RULES.items():
        cp = {}
        for n in memes:
            ks, c = series(px[n])
            cp[n] = per_coin_positions(rule, ks, c)
        results[name] = (daily_pnl(px, cp), cp)
    for name, rev in (("C momentum rotation (long 3 best/short 3 worst)", False), ("D reversal rotation (long 3 worst/short 3 best)", True)):
        cp = rotation(px, memes, rev)
        results[name] = (daily_pnl(px, cp), cp)
    bh = {n: {d: 1 for d in px[n]} for n in memes}
    results["  buy & hold all memes (reference)"] = (daily_pnl(px, bh), bh)

    print(f"{'strategy':48s} | {'2023-24 (mania)':40s} | {'2025-26 (crash)':40s}")
    for name, (r, _) in results.items():
        a = [x for d, x, n in r if d < SPLIT and n]; b = [x for d, x, n in r if d >= SPLIT and n]
        print(f"{name:48s} | {stats(a):40s} | {stats(b):40s}")

    # per coin for the trend long/short rule (the classic) and trend long
    for show in ("A trend long MA20", "B trend long/short MA20"):
        _, cp = results[show]
        rows = []
        for n in memes:
            r = daily_pnl(px, {n: cp[n]})
            act = [x for _, x, k in r if k]
            if len(act) >= 30:
                tot = math.prod(1 + x for x in act) - 1
                b = px[n][max(px[n])] / px[n][min(px[n])] - 1
                rows.append((tot, n, len(act), b))
        rows.sort(reverse=True)
        pos = sum(1 for t, *_ in rows if t > 0)
        print(f"\n{show}, per coin over its whole history ({pos}/{len(rows)} coins profitable); vs buy & hold:")
        print("  " + ", ".join(f"{n} {t * 100:+.0f}% (b&h {b * 100:+.0f}%)" for t, n, _, b in rows))


if __name__ == "__main__":
    main()
