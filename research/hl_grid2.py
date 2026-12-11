"""Hyperliquid grid follow-ups (hourly, last ~7 months, Hyperliquid fees), settings unchanged: 2% spacing, 5 lots, stop.

1. PERSISTENCE: split each market's history in two halves; run the grid fresh on each. Does first-half performance
   predict the second half? (If not, picking "the markets that work" from past results is hindsight.)
2. TWO-SIDED GRID: half the capital in the long grid (buys dips), half in a mirror short grid (sells rallies, covers 2% lower,
   stop if price runs one step past the top lot). Roughly direction-neutral, so it tests the swings, not the trend.
    python3 research/hl_grid2.py
"""
import math
import statistics as st
import sys

sys.argv = [sys.argv[0], "hl"]
import high_winrate as W

S, N = 0.02, 5


def short_grid(c, s, nlots):
    t, hi, lo, cl = c["t"], c["h"], c["l"], c["c"]
    cash, lots, anchor, closed, curve, lot = 1.0, [], None, [], [], 0.0
    for k in range(len(t)):
        if anchor is None:
            anchor = cl[k]; continue
        if not lots:
            lot = max(cash, 0) / nlots
        keep = []
        for (fill, tk) in lots:          # cover at -s (limit)
            if lo[k] <= fill * (1 - s) and tk < k:
                cash += lot * (1 + s) * (1 - W.MAKER) - 0   # short P&L +s on the lot's margin
                closed.append((t[k], s - 2 * W.MAKER))
            else:
                keep.append((fill, tk))
        lots = keep
        while len(lots) < nlots:         # sell levels above the anchor
            lvl = anchor * (1 + s) ** (len(lots) + 1)
            if hi[k] < lvl:
                break
            cash -= lot * (1 + W.MAKER)
            lots.append((lvl, k))
        cash += sum(lot * cl[k] / f for f, _ in lots) * W.fund_at(c, k)   # shorts receive positive funding
        if lots and len(lots) == nlots and cl[k] > anchor * (1 + s) ** (nlots + 1):
            for f, _ in lots:
                v = lot * (2 - cl[k] / f) * (1 - W.TAKER - 0.0010)
                cash += max(v, 0)
                closed.append((t[k], 1 - cl[k] / f - W.TAKER - 0.0010 - W.MAKER))
            lots = []
        if not lots:
            anchor = cl[k]
        curve.append((t[k], cash + sum(max(lot * (2 - cl[k] / f), 0) for f, _ in lots)))
    return closed, curve


def sub(c, a, b):
    return {k: (v[a:b] if isinstance(v, list) else v) for k, v in c.items()}


def summary(curve):
    eq = [e for _, e in curve]
    r = [eq[i] / eq[i - 1] - 1 for i in range(1, len(eq)) if eq[i - 1] > 0]
    sd = st.pstdev(r)
    peak, mdd = eq[0], 0
    for e in eq:
        peak = max(peak, e); mdd = min(mdd, e / peak - 1)
    return eq[-1] / eq[0] - 1, (st.mean(r) / sd * math.sqrt(24 * 365) if sd else 0), mdd


def rank_corr(a, b):
    ra = {x: i for i, x in enumerate(sorted(range(len(a)), key=lambda i: a[i]))}
    rb = {x: i for i, x in enumerate(sorted(range(len(b)), key=lambda i: b[i]))}
    n = len(a)
    return 1 - 6 * sum((ra[i] - rb[i]) ** 2 for i in range(n)) / (n * (n * n - 1))


def main():
    coins = {n: c for n, c in W.load().items() if len(c["t"]) >= 4000}   # markets with ~the full 7 months
    print(f"{len(coins)} Hyperliquid markets with >= 4000 hours\n")

    print("1. PERSISTENCE of the long grid (first half -> second half)")
    rows = []
    for n, c in coins.items():
        m = len(c["t"]) // 2
        r1, s1, _ = summary(W.grid(sub(c, 0, m), S, N, True)[1])
        r2, s2, _ = summary(W.grid(sub(c, m, len(c["t"])), S, N, True)[1])
        b2 = sub(c, m, len(c["t"]))["c"]
        rows.append((n, s1, s2, r1, r2, b2[-1] / b2[0] - 1))
    print(f"  rank correlation of Sharpe, half 1 vs half 2: {rank_corr([x[1] for x in rows], [x[2] for x in rows]):+.2f}")
    rows.sort(key=lambda x: -x[1])
    q = len(rows) // 5
    for lab, grp in (("top 20% in half 1", rows[:q]), ("middle 60%", rows[q:-q]), ("bottom 20% in half 1", rows[-q:])):
        print(f"  {lab:22s}: half-2 grid return avg {st.mean(x[4] for x in grp)*100:+6.1f}% (median {st.median(x[4] for x in grp)*100:+6.1f}%), "
              f"half-2 buy&hold avg {st.mean(x[5] for x in grp)*100:+6.1f}%, half-2 Sharpe avg {st.mean(x[2] for x in grp):+.2f}")
    print("  top 10 of half 1 and what they did next: " + ", ".join(f"{n} {r1*100:+.0f}%->{r2*100:+.0f}%" for n, _, _, r1, r2, _ in rows[:10]))

    print("\n2. TWO-SIDED GRID (50% long grid + 50% short grid), whole period, per market")
    res = []
    for n, c in coins.items():
        _, cl_ = W.grid(c, S, N, True)
        _, cs_ = short_grid(c, S, N)
        m = min(len(cl_), len(cs_))
        curve = [(cl_[i][0], 0.5 * cl_[i][1] + 0.5 * cs_[i][1]) for i in range(m)]
        r, sh, dd = summary(curve)
        rl, _, _ = summary(cl_); rs, _, _ = summary(cs_)
        res.append((n, r, sh, dd, rl, rs, c["c"][-1] / c["c"][0] - 1))
    rets = [x[1] for x in res]
    print(f"  made money in {sum(r > 0 for r in rets)}/{len(res)} markets; median {st.median(rets)*100:+.1f}%, average {st.mean(rets)*100:+.1f}%")
    print(f"  long side alone: median {st.median(x[4] for x in res)*100:+.1f}% | short side alone: median {st.median(x[5] for x in res)*100:+.1f}% "
          f"| buy & hold median {st.median(x[6] for x in res)*100:+.1f}%")
    res.sort(key=lambda x: -x[2])
    print("  best 8 by Sharpe: " + ", ".join(f"{n} {r*100:+.0f}% (dd {dd*100:.0f}%)" for n, r, _, dd, *_ in res[:8]))
    print("  worst 8:          " + ", ".join(f"{n} {r*100:+.0f}% (dd {dd*100:.0f}%)" for n, r, _, dd, *_ in res[-8:]))
    for big in ("BTC", "ETH", "SOL", "HYPE"):
        x = next((x for x in res if x[0] == big), None)
        if x:
            print(f"  {big}: two-sided {x[1]*100:+.1f}% (Sharpe {x[2]:.2f}, dd {x[3]*100:.0f}%), long {x[4]*100:+.1f}%, short {x[5]*100:+.1f}%, b&h {x[6]*100:+.1f}%")


if __name__ == "__main__":
    main()
