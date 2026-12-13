"""Do stocks keep rising after they beat their earnings estimate (post-earnings drift)?

Usage: python research/backtest_pead.py prices.pkl earnings.pkl
  prices.pkl = {ticker: DataFrame(Open, Close)} adjusted, with SPY; earnings.pkl = {ticker: yfinance get_earnings_dates() frame}

Entry: the first close AFTER the report (reports from 4 PM on: the next day's close), so the jump on the news itself is never counted. Held 21 and 63 trading days, 0.1% costs.
Compared with the average of the same S&P 500 stocks over the same days (today's list: both sides share the survivorship bias). Reports are averaged per month; t-stats are
divided by sqrt(holding months) because months overlap. Surprise = (reported - estimate) / price, ranked against all reports of the previous 12 months."""
import pickle
import sys

import numpy as np
import pandas as pd

Q, E = pickle.load(open(sys.argv[1], "rb")), pickle.load(open(sys.argv[2], "rb"))
spy = Q["SPY"].Close
C = pd.DataFrame({t: x.Close for t, x in Q.items() if len(x) > 100}).reindex(spy.index)
v, idx, col = C.values, C.index.tz_localize(None).normalize(), {c: i for i, c in enumerate(C.columns)}
rows = []
for t, x in E.items():
    if x is None or t not in col:
        continue
    for d, r in x.dropna(subset=["EPS Estimate", "Reported EPS"]).iterrows():
        day = d.tz_localize(None)
        i = idx.searchsorted(day.normalize(), side="right" if day.hour >= 15 else "left")
        if 1 <= i < len(idx) and day.year >= 2013:
            rows.append((t, idx[i], i, col[t], r["EPS Estimate"], r["Reported EPS"]))
D = pd.DataFrame(rows, columns="t d i k est rep".split()).drop_duplicates(["t", "i"]).sort_values("d")
D["sue"] = (D.rep - D.est) / v[D.i - 1, D.k]
D["jump"] = v[D.i, D.k] / v[D.i - 1, D.k] - 1 - (spy.values[D.i] / spy.values[D.i - 1] - 1)
D = D[np.isfinite(D.sue) & np.isfinite(D.jump)].set_index("d").sort_index()
D["rk"] = [((D.sue.values[a:b] < s).mean() if b - a > 400 else np.nan) for s, a, b in zip(D.sue.values, D.index.searchsorted(D.index - pd.Timedelta(days=365)), D.index.searchsorted(D.index))]
D = D.dropna(subset=["rk"])
for H in (21, 63):
    a = np.nanmean(v[H:] / v[:-H] - 1, axis=1)
    ok = D.i + H < len(idx)
    D.loc[ok, f"x{H}"] = v[D.i[ok] + H, D.k[ok]] / v[D.i[ok], D.k[ok]] - 1 - a[D.i[ok]] - .001
    D.loc[ok, f"s{H}"] = v[D.i[ok] + H, D.k[ok]] / v[D.i[ok], D.k[ok]] - 1 - (spy.values[D.i[ok] + H] / spy.values[D.i[ok]] - 1) - .001
print(f"{len(D)} reports, {D.t.nunique()} companies, {D.index.min():%Y-%m} to {D.index.max():%Y-%m}")
G = {"Any beat": D.sue > 0, "Any miss": D.sue < 0, "Top fifth of surprises": D.rk >= .8, "Top tenth": D.rk >= .9, "Bottom fifth": D.rk < .2, "Top fifth, jumped 3%+ on the news": (D.rk >= .8) & (D.jump > .03),
     "Beat, but fell 3%+": (D.sue > 0) & (D.jump < -.03), "Jumped 5%+ on the news": D.jump > .05, "Fell 5%+ on the news": D.jump < -.05}
for nm, g in G.items():
    out = []
    for H in (21, 63):
        x = D[g].dropna(subset=[f"x{H}"])
        m = x[f"x{H}"].groupby(x.index.to_period("M")).mean()
        t = m.mean() / m.std() * len(m) ** .5 / (H / 21) ** .5
        y = [x[f"x{H}"][(x.index.year >= a) & (x.index.year <= b)].mean() * 100 for a, b in ((2014, 2017), (2018, 2021), (2022, 2026))]
        out.append(f"{H}d n{len(x)} {x[f'x{H}'].mean()*100:+.2f}% vs SPY {x[f's{H}'].mean()*100:+.2f}% beat avg {(x[f'x{H}'] > 0).mean()*100:.0f}% t{t:+.1f} by era {y[0]:+.2f}/{y[1]:+.2f}/{y[2]:+.2f}")
    print(f"{nm:34}", " | ".join(out))
b = D.dropna(subset=["x63"])
print(f"all reports: beat the average stock over 63 days {(b.x63 > 0).mean()*100:.0f}%, 21 days {(D.dropna(subset=['x21']).x21 > 0).mean()*100:.0f}%")
