"""Short only while the trend is down, 2020-2026: short a coin's perpetual future while its daily close (or Bitcoin's) is below the N-day average, cash otherwise.
Binance daily perp closes + real funding (shorts receive positive rates) for 40 large coins (research/bn_data/*.json from bn_fetch.py). 0.075% per side on every change.
    python research/short_trend_long.py  -> research/short_trend_long.txt"""
import json
from pathlib import Path
import numpy as np, pandas as pd

D = Path(__file__).with_name("bn_data"); SIDE = .00075
P, F = {}, {}
for f in sorted(D.glob("*.json")):
    j = json.load(open(f))
    if not j.get("perp"): continue
    P[f.stem] = pd.Series({pd.Timestamp(t, unit="ms").normalize(): c for t, c, *_ in j["perp"]})
    F[f.stem] = pd.Series({pd.Timestamp(t, unit="ms"): r for t, r in j["funding"]}).resample("1D").sum() if j.get("funding") else pd.Series(dtype=float)
P = pd.DataFrame(P).sort_index(); F = pd.DataFrame(F).reindex(P.index).fillna(0); R = P.pct_change(fill_method=None)


def short_trend(cols, N, by_btc):
    ma = P.rolling(N).mean(); sig = (P["BTC"] < ma["BTC"]) if by_btc else None
    w_prev = pd.Series(0.0, index=cols); out = []
    for i in range(N, len(P) - 1):
        t, nx = P.index[i], P.index[i + 1]; live = [c for c in cols if pd.notna(P.at[t, c]) and pd.notna(ma.at[t, c])]
        on = [c for c in live if (sig.loc[t] if by_btc else P.at[t, c] < ma.at[t, c])]
        w = pd.Series(0.0, index=cols)
        if on: w[on] = -1 / len(live)   # each coin's slot is 1/len(live); a slot is short or cash
        cost = (w - w_prev).abs().sum() * SIDE; w_prev = w
        out.append((nx, (w * R.loc[nx].fillna(0)).sum() - (w * F.loc[nx]).sum() - cost))
    return pd.Series(dict(out))


def summ(r):
    eq = (1 + r).cumprod(); yrs = len(r) / 365; by = " ".join(f"{y}:{((1 + g).prod() - 1) * 100:+.0f}%" for y, g in r.groupby(r.index.year))
    return f"per year {(eq.iloc[-1] ** (1 / yrs) - 1) * 100:+6.1f}% | worst drop {((eq / eq.cummax()) - 1).min() * 100:6.1f}% | t {r.mean() / r.std() * len(r) ** .5:+.2f} | {by}"


L = [f"{P.shape[1]} coins, {P.index[0].date()} to {P.index[-1].date()}. Short while below the N-day average, cash otherwise. Costs + real funding."]
for name, cols in (("Bitcoin", ["BTC"]), ("Ether", ["ETH"]), ("Bitcoin + Ether", ["BTC", "ETH"]), (f"all {P.shape[1]} coins", list(P.columns))):
    for N in (20, 50, 100):
        for by_btc in ((False,) if name == "Bitcoin" else (False, True)):
            r = short_trend(cols, N, by_btc); L.append(f"short {name:16s} N={N:3d} {'(BTC trend)' if by_btc else '(own trend)':12s} {summ(r)}"); print(L[-1], flush=True)
b = R["BTC"].dropna(); L.append(f"{'(reference) holding Bitcoin':45s} {summ(b)}")
Path(__file__).with_name("short_trend_long.txt").write_text("\n".join(L) + "\n"); print(L[-1])
