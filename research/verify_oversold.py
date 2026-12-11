"""Independent re-computation of backtest_oversold.py with plain Python loops (no pandas rolling/shift), to check the math.

Usage: python research/verify_oversold.py prices.pkl
Prints the same rules x horizons table (events, average, median, % up, beat SPY) and hand-checkable sample events.
"""
import pickle
import random
import statistics as st
import sys

HS = (5, 10, 21)
COOL = 21
START = "2016-12-01"


def wilder_rsi(closes, n=14):
    """Same convention as pandas ewm(alpha=1/n, adjust=False) seeded with the first change (Wilder smoothing)."""
    out = [None] * len(closes)
    up = dn = None
    for i in range(1, len(closes)):
        if closes[i] is None or closes[i - 1] is None:
            continue
        ch = closes[i] - closes[i - 1]
        g, l = max(ch, 0.0), max(-ch, 0.0)
        if up is None:
            up, dn = g, l
        else:
            up, dn = up + (g - up) / n, dn + (l - dn) / n
        out[i] = 100.0 if dn == 0 else 100 - 100 / (1 + up / dn)
    return out


def main(path):
    d = pickle.load(open(path, "rb"))
    P = d["prices"]
    spy_df = P.pop("SPY")
    dates = [t.strftime("%Y-%m-%d") for t in spy_df.index]
    pos = {t: i for i, t in enumerate(dates)}
    spy = [float(x) for x in spy_df["Close"]]
    N = len(dates)
    # each stock on the SPY calendar (None where missing)
    closes = {}
    for s, f in P.items():
        row = [None] * N
        for t, c in zip(f.index, f["Close"]):
            k = pos.get(t.strftime("%Y-%m-%d"))
            if k is not None:
                row[k] = float(c)
        closes[s] = row
    syms = sorted(closes)
    # average stock forward return per (day, H): mean over stocks with both prices
    avg = {H: [None] * N for H in HS}
    for H in HS:
        for i in range(N - 1 - H):
            vals = [closes[s][i + 1 + H] / closes[s][i + 1] - 1 for s in syms
                    if closes[s][i + 1] is not None and closes[s][i + 1 + H] is not None]
            avg[H][i] = sum(vals) / len(vals) if vals else None

    def rules_at(c, i, R):
        """Which rules hold for close series c on day i."""
        if i < 29 or any(c[j] is None for j in range(i - 29, i + 1)):
            b30 = None
        else:
            b30 = c[i] / (sum(c[i - 29:i + 1]) / 30) - 1
        d30 = c[i] / c[i - 21] - 1 if i >= 21 and c[i] is not None and c[i - 21] is not None else None
        r = R[i]
        out = set()
        if b30 is not None:
            if -0.10 < b30 <= -0.05: out.add("5-10% below 30-day avg")
            if -0.15 < b30 <= -0.10: out.add("10-15% below 30-day avg")
            if -0.20 < b30 <= -0.15: out.add("15-20% below 30-day avg")
            if b30 <= -0.20: out.add("20%+ below 30-day avg")
        if r is not None:
            if r < 30: out.add("RSI(14) < 30")
            if r < 20: out.add("RSI(14) < 20")
        if d30 is not None:
            if d30 <= -0.15: out.add("down 15%+ in 30 days")
            if d30 <= -0.25: out.add("down 25%+ in 30 days")
        return out

    names = ["5-10% below 30-day avg", "10-15% below 30-day avg", "15-20% below 30-day avg", "20%+ below 30-day avg",
             "RSI(14) < 30", "RSI(14) < 20", "down 15%+ in 30 days", "down 25%+ in 30 days"]
    ev = {k: [] for k in names}          # (sym, i)
    for s in syms:
        c = closes[s]
        # RSI over the stock's own history (skip leading Nones)
        first = next((i for i, x in enumerate(c) if x is not None), None)
        R = [None] * N
        if first is not None:
            sub = wilder_rsi(c[first:])
            R[first:] = sub
        hold = [rules_at(c, i, R) if c[i] is not None else set() for i in range(N)]
        for k in names:
            for i in range(N):
                if dates[i] < START or k not in hold[i]:
                    continue
                if any(k in hold[j] for j in range(max(0, i - COOL), i)):
                    continue
                ev[k].append((s, i))
    print("Independent loop version")
    for H in HS:
        print(f"=== next {H} trading days ===")
        for k in names:
            rows = []
            for s, i in ev[k]:
                c = closes[s]
                if i + 1 + H > N - 1 or c[i + 1] is None or c[i + 1 + H] is None:
                    continue
                f = c[i + 1 + H] / c[i + 1] - 1
                sp = spy[i + 1 + H] / spy[i + 1] - 1
                rows.append((f, sp, avg[H][i]))
            fs = [r[0] for r in rows]
            print(f"{k:28} {len(fs):6d} {st.mean(fs)*100:+6.2f}% {st.median(fs)*100:+6.2f}% {sum(f > 0 for f in fs)/len(fs)*100:5.1f}% "
                  f"{sum(f > sp for f, sp, _ in rows)/len(rows)*100:7.1f}% {st.mean(f - a for f, _, a in rows)*100:+6.2f}%")
    # hand-checkable samples
    random.seed(7)
    print("\nSample events (check against any price chart; closes are split/dividend-adjusted):")
    for k in ("10-15% below 30-day avg", "down 25%+ in 30 days"):
        for s, i in random.sample(ev[k], 3):
            c = closes[s]
            if i + 22 > N - 1:
                continue
            ma = sum(c[i - 29:i + 1]) / 30
            print(f"  {k}: {s} signal {dates[i]} close {c[i]:.2f}, 30-day avg {ma:.2f} ({(c[i]/ma-1)*100:+.1f}%), close 21d earlier "
                  f"{c[i-21]:.2f} ({(c[i]/c[i-21]-1)*100:+.1f}%) | buy {dates[i+1]} at {c[i+1]:.2f} -> {dates[i+6]} {c[i+6]:.2f} "
                  f"({(c[i+6]/c[i+1]-1)*100:+.2f}% 5d), {dates[i+11]} {c[i+11]:.2f} ({(c[i+11]/c[i+1]-1)*100:+.2f}% 10d), "
                  f"{dates[i+22]} {c[i+22]:.2f} ({(c[i+22]/c[i+1]-1)*100:+.2f}% 21d)")


if __name__ == "__main__":
    main(sys.argv[1])
