"""Does copying U.S. House members' disclosed stock trades beat the market?

Usage: python research/backtest_congress.py prices.pkl data/congress_history.json

One event = one member, one ticker, one filing date, one side (several lots count once). Entry: first close AFTER the filing date (the
trade is public from the filing, up to 45 days after it was made). Held 21 / 63 / 126 trading days. Compared with SPY and with the
average of the same S&P 500 stocks over the same days (today's members: same survivorship bias as the events). t-stats: events are
averaged per filing month; for 63 and 126 days months overlap, so those t-stats are divided by sqrt(holding months).
Also shown: the return from the trade date to the entry, which members got and copiers didn't.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backtest_signals import load  # noqa: E402


def main(prices, hist):
    C, _, spy, _ = load(prices)
    idx, v, s = C.index.tz_localize(None).normalize(), C.values, spy.values
    avg = {H: np.nanmean(v[H:] / v[:-H] - 1, axis=1) for H in (21, 63, 126)}
    T = pd.DataFrame(json.load(open(hist)))
    n0 = len(T)
    T["ticker"] = T.ticker.str.replace(".", "-", regex=False)
    T = T[T.type.isin(["BUY", "SELL"]) & T.ticker.isin(C.columns)]
    E = T.groupby(["politician", "ticker", "filed", "type"], as_index=False).agg(date=("date", "max"), amt=("amount_low", "max"))
    E["filed"], E["date"] = pd.to_datetime(E.filed), pd.to_datetime(E.date, errors="coerce")
    E["lag"] = (E.filed - E.date).dt.days
    E = E[(E.lag >= 0) & (E.lag <= 90)]
    E["i"] = idx.searchsorted(E.filed, side="right")
    E["i0"] = idx.searchsorted(E.date, side="left")
    col = {c: k for k, c in enumerate(C.columns)}
    E["k"] = E.ticker.map(col)
    E = E[E.i < len(idx)]
    E["missed"] = v[E.i, E.k] / v[E.i0, E.k] - s[E.i] / s[E.i0]
    for H in (21, 63, 126):
        j = E.i + H
        ok = (j < len(idx)).values
        for c in (f"r{H}", f"spy{H}", f"avg{H}"):
            E[c] = np.nan
        i, jj, k = E.i.values[ok], j.values[ok], E.k.values[ok]
        E.loc[ok, f"r{H}"] = v[jj, k] / v[i, k] - 1
        E.loc[ok, f"spy{H}"] = s[jj] / s[i] - 1
        E.loc[ok, f"avg{H}"] = avg[H][i]
    buys = E[E.type == "BUY"].copy()
    m = [(b.ticker, b.filed) for b in buys.itertuples()]
    by = {t: g[["filed", "politician"]].values for t, g in buys.groupby("ticker")}
    buys["n30"] = [len({p for f, p in by[t] if pd.Timedelta(0) <= d - f <= pd.Timedelta(days=30)}) for t, d in m]
    print(f"{n0} disclosed trades; {len(E)} events in today's S&P 500 stocks, {E.politician.nunique()} members, filed {E.filed.min().date()} .. "
          f"{E.filed.max().date()}; median disclosure lag {E.lag.median():.0f} days")
    print(f"{'':34}{'hold':>5} {'n':>5} {'avg':>7} {'SPY':>7} {'avg stk':>7} {'vs SPY':>7} {'vs avg':>7} {'beat SPY':>8} {'t(avg)':>6} | vs avg by half")
    half = E.filed.min() + (E.filed.max() - E.filed.min()) / 2
    for nm, g in (("All buys", buys), ("Buys of $50K+", buys[buys.amt >= 50000]), ("2+ members bought within 30 days", buys[buys.n30 >= 2]),
                  ("3+ members bought within 30 days", buys[buys.n30 >= 3]), ("All sells (stock after the sale)", E[E.type == "SELL"])):
        for H in (21, 63, 126):
            x = g.dropna(subset=[f"r{H}"])
            if len(x) < 30:
                continue
            ex = x[f"r{H}"] - x[f"avg{H}"]
            mo = ex.groupby(x.filed.dt.to_period("M")).mean()
            t = mo.mean() / mo.std() * len(mo) ** .5 / (H / 21) ** .5
            a, b = ex[x.filed < half].mean(), ex[x.filed >= half].mean()
            print(f"{nm if H == 21 else '':34}{H:4d}d {len(x):5d} {x[f'r{H}'].mean()*100:+6.2f}% {x[f'spy{H}'].mean()*100:+6.2f}% {x[f'avg{H}'].mean()*100:+6.2f}% "
                  f"{(x[f'r{H}']-x[f'spy{H}']).mean()*100:+6.2f}% {ex.mean()*100:+6.2f}% {(x[f'r{H}']>x[f'spy{H}']).mean()*100:7.0f}% {t:+6.1f} | {a*100:+.2f}% / {b*100:+.2f}%")
    print(f"\nBefore the disclosure (trade date to entry), vs SPY: buys {buys.missed.mean()*100:+.2f}%, sells {E[E.type=='SELL'].missed.mean()*100:+.2f}%")
    top = buys.groupby("politician").size().sort_values(ascending=False)
    print("most active buyers (share of all buy events):", "; ".join(f"{p} {n/len(buys)*100:.0f}%" for p, n in top.head(4).items()))
    x = buys.dropna(subset=["r63"]); pm = (x.r63 - x.avg63).groupby(x.politician).mean()
    print(f"equal weight per member, 63d vs avg stock: {pm.mean()*100:+.2f}% ({len(pm)} members, {(pm>0).mean()*100:.0f}% above zero)")


if __name__ == "__main__":
    main(*sys.argv[1:3])
