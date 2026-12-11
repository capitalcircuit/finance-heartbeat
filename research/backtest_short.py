"""Short-term perp tests on hourly Binance data (bn_fetch_1h.py + funding from bn_fetch.py). Plain Python.
Every test and parameter is fixed up front; in-sample = before 2023-01-01, out-of-sample = 2023-01-01 on.
Costs per round trip: taker fee 0.05% per side + slippage (BTC/ETH 0.02%, alts 0.10% per side); funding paid/received
for every 8-hour funding time a trade is open over.

    python3 research/backtest_short.py
"""
import json
import math
import statistics as st
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
H = 3600_000
SPLIT = int(datetime(2023, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
FEE = 0.0005
BIG = {"BTC", "ETH"}
COSTS = [True]
rt_cost = lambda c: 2 * (FEE + (0.0002 if c in BIG else 0.0010)) if COSTS[0] else 0.0
VARIANTS = [0]


def load():
    coins = {}
    for f in (HERE / "bn_data_1h").glob("*.json"):
        rows = json.loads(f.read_text())
        if len(rows) < 2000:
            continue
        fund = {}
        ff = HERE / "bn_data" / f.name
        if ff.exists():
            for t, r in json.loads(ff.read_text())["funding"]:
                fund[t // H * H] = r
        t = [r[0] // H * H for r in rows]
        cl = [r[4] for r in rows]
        r1 = [0.0] + [cl[i] / cl[i - 1] - 1 for i in range(1, len(cl))]
        cs, cq = [0.0], [0.0]       # running sums for a fast rolling std
        for x in r1:
            cs.append(cs[-1] + x); cq.append(cq[-1] + x * x)
        coins[f.stem] = {"t": t, "o": [r[1] for r in rows], "h": [r[2] for r in rows], "l": [r[3] for r in rows],
                         "c": [r[4] for r in rows], "v": [r[5] for r in rows], "fund": fund, "idx": {x: i for i, x in enumerate(t)}, "cs": cs, "cq": cq}
    return coins


def funding_paid(c, i0, i1, side):
    """Funding a position of `side` (+1 long, -1 short) pays from hour index i0 (entry at its close) to i1 (exit at its close)."""
    return sum(side * c["fund"].get(c["t"][j], 0) for j in range(i0 + 1, i1 + 1))


def report(name, trades):
    """trades = [(entry_ms, net_return)]. Prints in-sample and out-of-sample per-trade stats."""
    VARIANTS[0] += 1
    out = []
    for lab, sel in (("in ", lambda t: t < SPLIT), ("out", lambda t: t >= SPLIT)):
        r = [x for t, x in trades if sel(t)]
        if len(r) < 10:
            out.append(f"{lab}: n={len(r)}")
            continue
        sd = st.pstdev(r)
        tt = st.mean(r) / (sd / math.sqrt(len(r))) if sd else 0
        out.append(f"{lab}: n={len(r):5d} avg {st.mean(r)*100:+.3f}% win {sum(x > 0 for x in r)/len(r)*100:3.0f}% t {tt:+5.2f}")
    print(f"  {name:44s} " + " | ".join(out))


def events(coins, cond, side_fn, hold, names=None, gap=None):
    """Per coin: when cond(c, i) at the close of hour i, enter side_fn(c, i) and exit `hold` hours later. One trade at a time."""
    trades = []
    for n, c in coins.items():
        if names and n not in names:
            continue
        nxt = 0
        for i in range(200, len(c["t"]) - hold):
            if i < nxt or not cond(c, i):
                continue
            if c["t"][i + hold] - c["t"][i] != hold * H:   # gap in the data
                continue
            side = side_fn(c, i)
            r = side * (c["c"][i + hold] / c["c"][i] - 1) - funding_paid(c, i, i + hold, side) - rt_cost(n)
            trades.append((c["t"][i], r))
            nxt = i + (gap or hold)
    return trades


def ret(c, i, k=1):
    return c["c"][i] / c["c"][i - k] - 1


def vol(c, i, n=168):
    """Std of hourly returns over the n hours before hour i (cached per coin)."""
    s1 = c["cs"][i] - c["cs"][i - n]          # returns at indexes i-n .. i-1
    s2 = c["cq"][i] - c["cq"][i - n]
    return math.sqrt(max(s2 / n - (s1 / n) ** 2, 0)) or 1e-9


def main():
    coins = load()
    print(f"{len(coins)} coins, hourly, in-sample before 2023-01-01, out-of-sample after. Per-trade returns are NET of costs.\n")

    print("1. Fade big 1-hour moves (|move| > k x the past week's hourly volatility), trade the opposite way")
    for k in (3, 4):
        big = lambda c, i, k=k: abs(ret(c, i)) > k * vol(c, i)
        for hold in (1, 4, 24):
            report(f"k={k}, hold {hold}h, all coins", events(coins, big, lambda c, i: -1 if ret(c, i) > 0 else 1, hold))
    COSTS[0] = False
    big = lambda c, i: abs(ret(c, i)) > 3 * vol(c, i)
    for hold in (1, 4):
        report(f"  same, k=3 hold {hold}h, GROSS (no costs)", events(coins, big, lambda c, i: -1 if ret(c, i) > 0 else 1, hold))
    COSTS[0] = True

    print("\n2. Crash bounce: buy after a fast drop (4-hour return below -X), hold")
    for x in (0.05, 0.08):
        for hold in (6, 24):
            report(f"drop >{x*100:.0f}% in 4h, hold {hold}h, BTC+ETH", events(coins, lambda c, i, x=x: ret(c, i, 4) < -x, lambda c, i: 1, hold, BIG))
            report(f"drop >{x*100:.0f}% in 4h, hold {hold}h, alts", events(coins, lambda c, i, x=x: ret(c, i, 4) < -x, lambda c, i: 1, hold,
                                                                     set(coins) - BIG))

    print("\n3. Breakout: close above the prior 24h high -> long; below the 24h low -> short; hold 24h")
    hi = lambda c, i: c["c"][i] > max(c["h"][i - 24:i])
    lo = lambda c, i: c["c"][i] < min(c["l"][i - 24:i])
    for names, lab in ((BIG, "BTC+ETH"), (set(coins) - BIG, "alts")):
        report(f"24h-high breakout long, {lab}", events(coins, hi, lambda c, i: 1, 24, names))
        report(f"24h-low breakdown short, {lab}", events(coins, lo, lambda c, i: -1, 24, names))

    print("\n4. Funding-time drift (BTC+ETH+alts): return 4h before vs 4h after each funding time, by funding rate")
    for lab, test in (("funding > +0.03% (crowded longs)", lambda f: f > 0.0003), ("funding < 0 (crowded shorts)", lambda f: f < 0)):
        pre, post = [], []
        for n, c in coins.items():
            for t, f in c["fund"].items():
                i = c["idx"].get(t)
                if i is None or i < 5 or i + 4 >= len(c["t"]) or not test(f):
                    continue
                pre.append((t, c["c"][i - 1] / c["c"][i - 5] - 1))     # hours before the payment
                post.append((t, c["c"][i + 3] / c["c"][i - 1] - 1))    # hours after it
        for nm, xs in (("4h before", pre), ("4h after", post)):
            r_in = [x for t, x in xs if t < SPLIT]; r_out = [x for t, x in xs if t >= SPLIT]
            print(f"  {lab:34s} {nm}: in avg {st.mean(r_in)*100:+.3f}% (n {len(r_in)}) | out avg {st.mean(r_out)*100:+.3f}% (n {len(r_out)})  [gross]")
    VARIANTS[0] += 4

    print("\n5. Cross-sectional reversal, market-neutral: every 4h buy the 5 worst and short the 5 best of the last 4h")
    for look, hold in ((4, 4), (24, 24)):
        times = sorted(set().union(*[set(c["t"]) for c in coins.values()]))
        rets, held = [], {}
        for k in range(200, len(times) - hold, hold):
            t0, t1 = times[k], times[k] + hold * H
            sc = []
            for n, c in coins.items():
                i, j = c["idx"].get(t0), c["idx"].get(t1)
                if i is None or j is None or i < look or c["t"][i - look] != t0 - look * H:
                    continue
                sc.append((ret(c, i, look), n, c["c"][j] / c["c"][i] - 1, -funding_paid(c, i, j, 1)))
            if len(sc) < 20:
                continue
            sc.sort()
            book = {n: 0.1 for _, n, _, _ in sc[:5]} | {n: -0.1 for _, n, _, _ in sc[-5:]}
            gross = sum(book[n] * (r + f) for (_, n, r, f) in sc if n in book)   # f = funding P&L of a long
            turn = sum(abs(book.get(n, 0) - held.get(n, 0)) for n in set(book) | set(held))
            held = book
            rets.append((t0, gross - turn * (FEE + 0.0010), gross))
        per_year = 365 * 24 / hold
        for lab, sel in (("in ", lambda t: t < SPLIT), ("out", lambda t: t >= SPLIT)):
            r = [x for t, x, _ in rets if sel(t)]
            g = [x for t, _, x in rets if sel(t)]
            m, sd = st.mean(r), st.pstdev(r)
            print(f"  look {look}h hold {hold}h {lab}: net {m*per_year*100:+7.1f}%/yr (simple sum), Sharpe {m/sd*math.sqrt(per_year):+.2f}; "
                  f"gross {st.mean(g)*per_year*100:+.1f}%/yr")
        VARIANTS[0] += 1

    print("\n6. Hour of day and weekday, BTC (hourly returns, gross). Best 3 hours chosen in-sample, checked out-of-sample")
    c = coins["BTC"]
    by_h_in, by_h_out = {}, {}
    for i in range(1, len(c["t"])):
        if c["t"][i] - c["t"][i - 1] != H:
            continue
        hr = datetime.fromtimestamp(c["t"][i] / 1000, timezone.utc).hour
        (by_h_in if c["t"][i] < SPLIT else by_h_out).setdefault(hr, []).append(ret(c, i))
    best = sorted(by_h_in, key=lambda h: -st.mean(by_h_in[h]))[:3]
    worst = sorted(by_h_in, key=lambda h: st.mean(by_h_in[h]))[:3]
    for lab, hs in (("best 3 in-sample", best), ("worst 3 in-sample", worst)):
        a = [x for h in hs for x in by_h_in[h]]; b = [x for h in hs for x in by_h_out[h]]
        allb = [x for h in by_h_out for x in by_h_out[h]]
        print(f"  {lab} UTC hours {sorted(hs)} (candle opening hour): in avg {st.mean(a)*100:+.4f}%/h | out avg {st.mean(b)*100:+.4f}%/h "
              f"vs all hours out {st.mean(allb)*100:+.4f}%/h; a round trip costs {rt_cost('BTC')*100:.2f}%")
    VARIANTS[0] += 2

    print(f"\nTests run: {VARIANTS[0]}. Expect ~{VARIANTS[0]*0.05:.1f} to show |t| > 2 in-sample by luck; what counts is the out-of-sample column.")


if __name__ == "__main__":
    main()
