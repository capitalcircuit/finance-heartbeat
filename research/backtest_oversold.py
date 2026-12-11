"""Oversold S&P 500 stocks over the last 10 years: what happened in the next 30 days?

Usage: python research/backtest_oversold.py prices.pkl [out.json]

Events: the first day a stock meets an oversold rule (it must not have met it in the previous 21 trading days, so one
sell-off counts once). Entry = the close of the NEXT trading day (the signal is only known at the close). Outcome = return
over the following 21 trading days (~30 calendar days), raw, vs SPY and vs the average S&P 500 stock. t-stats are clustered
by month. Window: signals from 2016-12 through 2026-11 (10 years).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backtest_signals import load, rsi, tstat  # noqa: E402

H = 21
START, END = pd.Timestamp("2016-12-01"), None


def main(path, out=None):
    C, V, spy, sec = load(path)
    idx = C.index
    ma30 = C.rolling(30).mean()
    below30 = C / ma30 - 1                                     # % vs the 30-day average
    R14 = rsi(C)
    d30 = C / C.shift(21) - 1                                  # last ~30 days' return
    z20 = (C - C.rolling(20).mean()) / C.rolling(20).std()
    up200 = C > C.rolling(200).mean()                          # the stock's own long trend
    mkt_up = spy > spy.rolling(200).mean()                     # market regime

    # entry next close, exit H days later
    ent = C.shift(-1)
    fwd = C.shift(-1 - H) / ent - 1
    spy_fwd = spy.shift(-1 - H) / spy.shift(-1) - 1
    avg_fwd = fwd.mean(axis=1)

    rules = {
        "5-10% below 30-day avg": (below30 <= -0.05) & (below30 > -0.10),
        "10-15% below 30-day avg": (below30 <= -0.10) & (below30 > -0.15),
        "15-20% below 30-day avg": (below30 <= -0.15) & (below30 > -0.20),
        "20%+ below 30-day avg": below30 <= -0.20,
        "RSI(14) < 30": R14 < 30,
        "RSI(14) < 20": R14 < 20,
        "down 15%+ in 30 days": d30 <= -0.15,
        "down 25%+ in 30 days": d30 <= -0.25,
        "2 sd below 20-day avg": z20 <= -2,
        "10%+ below 30d avg, stock in uptrend": (below30 <= -0.10) & up200,
        "10%+ below 30d avg, stock in downtrend": (below30 <= -0.10) & ~up200 & C.rolling(200).mean().notna(),
        "RSI<30 + market in uptrend": (R14 < 30).mul(mkt_up, axis=0).astype(bool),
        "RSI<30 + market in downtrend": (R14 < 30).mul(~mkt_up & spy.rolling(200).mean().notna(), axis=0).astype(bool),
    }
    # baseline: every stock on every 21st day (what "any S&P 500 stock" did)
    win = (idx >= START) & (idx <= (idx[-2 - H] if END is None else END))
    base_days = idx[win][::H]
    bf = fwd.loc[base_days].stack().dropna()
    print(f"Signals {idx[win][0].date()} .. {idx[win][-1].date()}, {C.shape[1]} stocks, next {H} trading days (~30 calendar days)")
    print(f"Baseline, any S&P 500 stock: avg {bf.mean()*100:+.2f}%, median {bf.median()*100:+.2f}%, up {(bf>0).mean()*100:.1f}% of the time\n")

    hdr = f"{'oversold rule':40} {'events':>6} {'avg 30d':>8} {'median':>7} {'% up':>6} {'beat SPY':>9} {'vs SPY':>7} {'beat avg stk':>12} {'vs avg':>7} {'t':>6} {'worst 10%':>9}"
    print(hdr)
    res = {}
    Cv, fv, sv, av = C.values, fwd.values, spy_fwd.values, avg_fwd.values
    for name, m in rules.items():
        m = m.fillna(False).astype(bool)
        first = m & ~m.shift(1, fill_value=False).rolling(H, min_periods=1).max().astype(bool)  # new trigger only
        ii, kk = np.nonzero(first.values & win[:, None])
        rows = [(idx[i], fv[i, k], sv[i], av[i]) for i, k in zip(ii, kk) if not np.isnan(fv[i, k])]
        if not rows:
            continue
        E = pd.DataFrame(rows, columns=["date", "f", "spy", "avg"])
        E["vs_spy"], E["vs_avg"] = E.f - E.spy, E.f - E.avg
        per_m = E.groupby(E.date.dt.to_period("M")).vs_avg.mean()
        r = dict(n=len(E), avg=E.f.mean(), med=E.f.median(), up=(E.f > 0).mean(), beat_spy=(E.vs_spy > 0).mean(),
                 vs_spy=E.vs_spy.mean(), beat_avg=(E.vs_avg > 0).mean(), vs_avg=E.vs_avg.mean(), t=tstat(per_m),
                 p10=E.f.quantile(0.10), p90=E.f.quantile(0.90))
        res[name] = r
        print(f"{name:40} {r['n']:6d} {r['avg']*100:+7.2f}% {r['med']*100:+6.2f}% {r['up']*100:5.1f}% {r['beat_spy']*100:8.1f}% "
              f"{r['vs_spy']*100:+6.2f}% {r['beat_avg']*100:11.1f}% {r['vs_avg']*100:+6.2f}% {r['t']:+6.2f} {r['p10']*100:+8.1f}%")
    # by year for the main rule
    print("\nBy year, '10%+ below 30-day avg' (all of them):")
    m = (below30 <= -0.10).fillna(False)
    first = m & ~m.shift(1, fill_value=False).rolling(H, min_periods=1).max().astype(bool)
    ii, kk = np.nonzero(first.values & win[:, None])
    E = pd.DataFrame([(idx[i], fv[i, k], fv[i, k] - av[i], fv[i, k] - sv[i]) for i, k in zip(ii, kk) if not np.isnan(fv[i, k])],
                     columns=["date", "f", "vs_avg", "vs_spy"])
    by = E.groupby(E.date.dt.year).agg(n=("f", "size"), avg=("f", "mean"), up=("f", lambda x: (x > 0).mean()),
                                       vs_avg=("vs_avg", "mean"), vs_spy=("vs_spy", "mean"))
    for y, r in by.iterrows():
        print(f"  {y}: {int(r.n):5d} events  avg {r.avg*100:+6.2f}%  up {r.up*100:5.1f}%  vs avg stock {r.vs_avg*100:+6.2f}%  vs SPY {r.vs_spy*100:+6.2f}%")
    print("\nCaveat: today's S&P 500 members only. Stocks that kept falling and were dropped from the index are missing, which"
          " flatters buying beaten-down stocks. Treat positive results as an upper bound.")
    if out:
        json.dump({"horizon": H, "start": str(idx[win][0].date()), "baseline": {"avg": bf.mean(), "med": bf.median(), "up": (bf > 0).mean()},
                   "rules": res, "by_year": by.reset_index().to_dict("records")}, open(out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
