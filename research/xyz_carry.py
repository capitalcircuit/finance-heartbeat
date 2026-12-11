"""Funding carry on Hyperliquid's xyz markets (stocks, ETFs, indexes, FX, commodities), hedged with the real asset at a broker.

Daily: per market, trailing 7-day average funding (annualized). If above +T: short perp + long the real asset (collect
funding). If below -T: long perp + short the real asset (collect it the other way; pay 3%/yr borrow). Else flat.
P&L per day = funding collected + basis change (perp premium over the oracle = the real asset's price) - costs.
Costs per switch (enter or exit, both legs): perp taker 0.09% (2x base, HIP-3 fees are set by the deployer) + broker 0.05%
+ slippage 0.05% per leg. Capital per position = hedge leg + perp margin at 2x (return / 1.5).
In-sample = before 2026-07-01, out-of-sample = from then on. Also: does past funding predict future funding?
    python3 research/xyz_carry.py
"""
import json
import math
import statistics as st
from datetime import datetime, timezone
from pathlib import Path

D = Path(__file__).with_name("xyz_data")
DAY = 86400_000
SPLIT = int(datetime(2026, 7, 1, tzinfo=timezone.utc).timestamp() * 1000)
SWITCH = 0.0009 + 0.0005 + 2 * 0.0005
BORROW = 0.03 / 365
CAP = 1.5


def load():
    out = {}
    for f in D.glob("*.json"):
        if f.name.startswith("_"):
            continue
        d = json.loads(f.read_text())
        by = {}
        for t, r, p in d.get("funding", []):
            k = t // DAY * DAY
            x = by.setdefault(k, [0.0, 0, None])
            x[0] += r; x[1] += 1; x[2] = p
        if len(by) >= 60:
            out[f.stem] = by
    return out


def trailing(by, d, n=7):
    v = [by[d - i * DAY][0] for i in range(1, n + 1) if d - i * DAY in by]
    return sum(v) / len(v) if len(v) >= n - 1 else None


def run(by, T):
    days = sorted(by)
    pos, out = 0, []
    for d in days[8:]:
        if d - DAY not in by:
            continue
        f = trailing(by, d)
        want = 0 if f is None else (-1 if f * 365 > T else (1 if f * 365 < -T else 0))   # perp side
        pnl = -SWITCH * abs(want - pos)
        pos = want
        if pos:
            fund = -pos * by[d][0]                          # a short (pos -1) receives positive funding
            basis = pos * (by[d][2] - by[d - DAY][2])       # perp-vs-real gap move, on the perp leg
            pnl += fund + basis - (BORROW if pos == 1 else 0)
        out.append((d, pnl / CAP, pos))
    return out


def stats(r):
    if len(r) < 20:
        return "n/a"
    eq, pk, dd = 1, 1, 0
    for x in r:
        eq *= 1 + x; pk = max(pk, eq); dd = min(dd, eq / pk - 1)
    sd = st.pstdev(r)
    return f"{(eq - 1) * 100:+7.2f}% ({(eq ** (365 / len(r)) - 1) * 100:+6.1f}%/yr) maxDD {dd * 100:5.1f}% up-days {sum(x > 0 for x in r) / len(r) * 100:3.0f}%"


def main():
    mk = load()
    print(f"{len(mk)} xyz markets with >= 60 days of funding\n")
    # 1. persistence: trailing 7d funding vs the NEXT 7 days, pooled across markets
    a, b = [], []
    for by in mk.values():
        days = sorted(by)
        for i in range(7, len(days) - 7, 7):
            past = sum(by[days[i - k]][0] for k in range(1, 8)) * 365 / 7
            fut = sum(by[days[i + k]][0] for k in range(7)) * 365 / 7
            a.append(past); b.append(fut)
    ma, mb = st.mean(a), st.mean(b)
    c = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    same = sum((x > 0.2 and y > 0) or (x < -0.2 and y < 0) for x, y in zip(a, b)) / max(1, sum(abs(x) > 0.2 for x in a))
    print(f"Funding persistence: correlation of last 7 days vs next 7 days = {c:+.2f}; when |last 7d| > 20%/yr, "
          f"the next week has the same sign {same * 100:.0f}% of the time\n")

    print("Average funding per market (annualized, + = longs pay shorts), whole history:")
    avg = sorted(((n, st.mean(v[0] for v in by.values()) * 365 * 100, len(by)) for n, by in mk.items()), key=lambda x: x[1])
    print("  " + ", ".join(f"{n} {a:+.0f}%" for n, a, _ in avg))
    print()

    for T in (0.10, 0.20, 0.40):
        print(f"=== threshold {T * 100:.0f}%/yr ===")
        port = {}
        rows = []
        for n, by in sorted(mk.items()):
            r = run(by, T)
            for d, x, p in r:
                if p:
                    port.setdefault(d, []).append(x)
            ia = [x for d, x, _ in r if d < SPLIT]; ob = [x for d, x, _ in r if d >= SPLIT]
            on = sum(1 for _, _, p in r if p) / max(1, len(r))
            rows.append((n, ia, ob, on))
        for n, ia, ob, on in sorted(rows, key=lambda x: -sum(x[2])):
            if on > 0:
                print(f"  {n:10s} in-market {on * 100:3.0f}% | in: {stats(ia)} | out: {stats(ob)}")
        # portfolio: equal weight across the markets that are on each day (cash otherwise)
        days = sorted(port)
        pa = [st.mean(port[d]) for d in days if d < SPLIT]
        pb = [st.mean(port[d]) for d in days if d >= SPLIT]
        print(f"  PORTFOLIO (equal weight across active markets) in: {stats(pa)} | out: {stats(pb)}\n")


if __name__ == "__main__":
    main()
