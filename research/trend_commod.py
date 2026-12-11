"""Daily trend following on commodities (Yahoo continuous futures, 2000-2026) as a model for Hyperliquid's GOLD, SILVER,
CL, BRENTOIL, COPPER, PLATINUM, NATGAS perps. Long when the close is above its N-day average, else short (or flat).
Costs: 0.1% per position change; holding cost 5%/yr for longs, +5%/yr received for shorts (Hyperliquid base funding).
In-sample 2000-2012, out-of-sample 2013-2026. Equal-weight portfolio of all markets, rebalanced daily.
    python3 research/trend_commod.py"""
import json
import math
import statistics as st
from datetime import datetime, timezone
from pathlib import Path

D = Path(__file__).with_name("yahoo_data")
SPLIT = datetime(2013, 1, 1, tzinfo=timezone.utc).timestamp()
COST, CARRY = 0.001, 0.05 / 252


def load():
    out = {}
    for f in D.glob("*.json"):
        j = json.loads(f.read_text())["chart"]["result"][0]
        c = j["indicators"]["quote"][0]["close"]
        pts = [(t, x) for t, x in zip(j["timestamp"], c) if x and x > 0]
        out[f.stem] = pts
    return out


def strat(pts, ma, short):
    rets = []
    pos = 0
    for i in range(ma + 1, len(pts)):
        prev = [x for _, x in pts[i - ma - 1:i - 1]]
        sig = 1 if pts[i - 1][1] > sum(prev) / ma else (-1 if short else 0)
        r = pts[i][1] / pts[i - 1][1] - 1
        if abs(r) > 0.5:          # continuous-contract glitches (e.g. WTI below zero in 2020)
            r = 0.0
        pnl = sig * r - abs(sig - pos) * COST - (CARRY if sig > 0 else -CARRY if sig < 0 else 0)
        pos = sig
        rets.append((pts[i][0], pnl, r))
    return rets


def stats(r):
    if len(r) < 100:
        return "n/a"
    eq, pk, dd = 1, 1, 0
    for x in r:
        eq *= 1 + x; pk = max(pk, eq); dd = min(dd, eq / pk - 1)
    yrs = len(r) / 252
    sd = st.pstdev(r)
    return f"CAGR {(eq ** (1 / yrs) - 1) * 100:+6.1f}%  Sharpe {st.mean(r) / sd * math.sqrt(252):+.2f}  maxDD {dd * 100:5.0f}%"


data = load()
for ma in (50, 100, 200):
    for short in (False, True):
        print(f"--- MA{ma} {'long/short' if short else 'long/flat '} ---")
        port = {}
        for name, pts in sorted(data.items()):
            r = strat(pts, ma, short)
            for t, x, _ in r:
                port.setdefault(datetime.fromtimestamp(t, timezone.utc).date(), []).append(x)
            a = [x for t, x, _ in r if t < SPLIT]; b = [x for t, x, _ in r if t >= SPLIT]
            bh = [y for t, _, y in r if t >= SPLIT]
            print(f"  {name:5s} in: {stats(a)} | out: {stats(b)} | buy&hold out: {stats(bh)}")
        days = sorted(port)
        pa = [st.mean(port[d]) for d in days if datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp() < SPLIT]
        pb = [st.mean(port[d]) for d in days if datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp() >= SPLIT]
        print(f"  PORTFOLIO in: {stats(pa)} | out: {stats(pb)}")
