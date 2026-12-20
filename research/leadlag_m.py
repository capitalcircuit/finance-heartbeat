"""Minute-level lead-lag: does BTC lead the altcoins by minutes? Fixed BEFORE looking at results.
Data: Binance USDT perps 1-minute candles, Jan 2025 - Oct 2026, ~80 coins that were top-40 by volume at some point (research/bn_fetch_1m.py).
Event: BTC's 1-minute return |r| >= 0.25% (and >= 0.5%). For every other coin at that minute: did it already follow (its own
same-minute return vs beta x BTC)? Then its return over the next 1 / 3 / 5 / 15 minutes, entered at the event minute's close.
Trade (both directions shown, short-only flagged): go in BTC's direction on coins that moved less than half of beta x BTC.
Cost: taker 0.09% round trip (Hyperliquid base 0.045% x 2). Pick on 2025, test 2026 once. Pass = > 0 net with t >= 2 in 2026.
t over daily averages (events within a day are not independent).
    python research/leadlag_m.py   -> research/leadlag_m.txt"""
from math import sqrt
from pathlib import Path
import numpy as np, pandas as pd

D = Path.home() / "research-data/bn_1m"
OUT = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); OUT.append(s)

z = np.load(D / "BTCUSDT.npz")["k"]
t0 = int(z[0, 0]); t1 = int(z[-1, 0]); MIN = 60000
n = (t1 - t0) // MIN + 1
def series(k):
    c = np.full(n, np.nan); i = ((k[:, 0] - t0) // MIN).astype(int); ok = (i >= 0) & (i < n); c[i[ok]] = k[ok, 4]; return c
btc = series(z); rb = np.diff(np.log(btc), prepend=np.nan)
TT = pd.to_datetime(t0 + np.arange(n) * MIN, unit="ms", utc=True)
Y26 = TT >= pd.Timestamp("2026-01-01", tz="UTC")
COST = .0009
HZ = (1, 3, 5, 15)
rows = []
coins = sorted(p.stem for p in D.glob("*.npz") if p.stem not in ("BTCUSDT",))
for s in coins:
    k = np.load(D / f"{s}.npz")["k"]
    c = series(k); lc = np.log(c); r = np.diff(lc, prepend=np.nan)
    # beta to BTC per calendar month, from the PREVIOUS month's minutes
    mon = TT.to_period("M"); beta = np.full(n, np.nan)
    ms = pd.Series(np.arange(n)).groupby(np.asarray(mon.astype(str))).agg(["min", "max"]).sort_values("min")
    prev = None
    for _, (a, b) in ms.iterrows():
        if prev is not None:
            pa, pb = prev; x, y = rb[pa:pb + 1], r[pa:pb + 1]; m = np.isfinite(x) & np.isfinite(y) & (np.abs(x) < .05)
            if m.sum() > 20000: beta[a:b + 1] = np.cov(x[m], y[m])[0, 1] / np.var(x[m])
        prev = (a, b)
    ev = np.where(np.isfinite(rb) & (np.abs(rb) >= .0025) & np.isfinite(r) & np.isfinite(beta))[0]
    ev = ev[ev < n - 16]
    for i in ev:
        exp = beta[i] * rb[i]; lag = r[i] / exp if exp != 0 else np.nan
        f = [lc[i + h] - lc[i] for h in HZ]
        rows.append((i, s, rb[i], beta[i], r[i], lag, *f))
    print(s, len(ev), flush=True)
E = pd.DataFrame(rows, columns=["i", "s", "rb", "beta", "r", "lag", *[f"f{h}" for h in HZ]])
E["t"] = TT[E["i"].values]; E["y26"] = Y26[E["i"].values]; E["dir"] = np.sign(E["rb"])
say(f"Events: BTC 1-min moves >= 0.25%: {E['i'].nunique():,} minutes, {len(E):,} coin-events ({E.s.nunique()} coins)")
def show(lab, sub):
    for h in HZ:
        g = sub["dir"] * sub[f"f{h}"]   # return in BTC's direction
        parts = []
        for yr, m in (("2025", ~sub["y26"]), ("2026", sub["y26"])):
            x = (g[m] - COST); d = x.groupby(sub["t"][m].dt.date).mean()
            parts.append(f"{yr}: gross {g[m].mean() * 100:+.3f}% net {x.mean() * 100:+.3f}% t={d.mean() / (d.std(ddof=1) / sqrt(len(d))):+.1f} n={m.sum():,}" if len(d) > 5 else f"{yr}: –")
        say(f"  {lab:<44} next {h:2d}m  " + " | ".join(parts))
say("\nReturn in BTC's direction after the event minute, net of 0.09% (taker both ways):")
show("all coins", E)
show("coins that moved < half of beta x BTC (laggards)", E[(E["lag"] < .5)])
show("laggards, BTC move >= 0.5%", E[(E["lag"] < .5) & (E["rb"].abs() >= .005)])
show("laggards, BTC DOWN (short-only)", E[(E["lag"] < .5) & (E["rb"] < 0)])
show("laggards, BTC DOWN >= 0.5% (short-only)", E[(E["lag"] < .5) & (E["rb"] <= -.005)])
(Path(__file__).parent / "leadlag_m.txt").write_text("\n".join(OUT) + "\n")
