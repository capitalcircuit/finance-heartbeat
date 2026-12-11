"""Oversold S&P 500 stocks over the last 10 years: what happened over the next 5, 10 and 21 trading days?

Usage: python research/backtest_oversold.py prices.pkl [out.json] [site_stats.json]

Definitions (all on daily closes adjusted for splits and dividends, so returns include dividends):
- 30-day average = mean of the last 30 closes, today included.
- "down X% in 30 days" = close vs the close 21 trading days earlier (21 trading days ~ 30 calendar days).
- RSI(14) = Wilder's RSI (smoothing 1/14).
- Event = the first day a stock meets a rule; it must not have met that rule on any of the previous 21 trading days, so
  one sell-off counts once. The same events are used for every horizon.
- Entry = the close of the NEXT trading day (the signal is only known after today's close). Exit = the close H trading
  days after entry. H = 5 (~1 week), 10 (~2 weeks), 21 (~30 calendar days).
- Compared with SPY over the same days and with the average S&P 500 stock over the same days.
- t-stat = mean of monthly averages of (return - average stock) / standard error, so 50 stocks firing in one crash count once.
Window: signal dates 2016-12-01 onward, as far as each horizon's exit allows.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backtest_signals import load, rsi, tstat  # noqa: E402

HS = (5, 10, 21)
COOL = 21
START = pd.Timestamp("2016-12-01")


def rule_masks(C, spy):
    ma30 = C.rolling(30).mean()
    b30 = C / ma30 - 1
    R14 = rsi(C)
    d30 = C / C.shift(21) - 1
    return {
        "5-10% below 30-day avg": (b30 <= -0.05) & (b30 > -0.10),
        "10-15% below 30-day avg": (b30 <= -0.10) & (b30 > -0.15),
        "15-20% below 30-day avg": (b30 <= -0.15) & (b30 > -0.20),
        "20%+ below 30-day avg": b30 <= -0.20,
        "RSI(14) < 30": R14 < 30,
        "RSI(14) < 20": R14 < 20,
        "down 15%+ in 30 days": d30 <= -0.15,
        "down 25%+ in 30 days": d30 <= -0.25,
    }


def first_triggers(m):
    """True on days the rule holds and did not hold on any of the previous COOL days."""
    m = m.fillna(False).astype(bool)
    prev = m.shift(1, fill_value=False).astype(float).rolling(COOL, min_periods=1).max() > 0
    return m & ~prev


def stats(f, sp, av, dates):
    E = pd.DataFrame({"date": dates, "f": f, "vs_spy": f - sp, "vs_avg": f - av})
    per_m = E.groupby(E.date.dt.to_period("M")).vs_avg.mean()
    return dict(n=len(E), avg=E.f.mean(), med=E.f.median(), up=(E.f > 0).mean(), beat_spy=(E.vs_spy > 0).mean(),
                vs_spy=E.vs_spy.mean(), beat_avg=(E.vs_avg > 0).mean(), vs_avg=E.vs_avg.mean(), t=tstat(per_m),
                p10=E.f.quantile(0.10), p90=E.f.quantile(0.90))


def events(C, spy, H):
    """Forward returns (entry next close, exit H days later) for every stock-day; SPY and average-stock comparisons."""
    ent = C.shift(-1)
    fwd = C.shift(-1 - H) / ent - 1
    spy_fwd = spy.shift(-1 - H) / spy.shift(-1) - 1
    return fwd, spy_fwd, fwd.mean(axis=1)


def main(path, out=None, site=None):
    C, V, spy, sec = load(path)
    idx = C.index
    masks = rule_masks(C, spy)
    trig = {k: first_triggers(m) for k, m in masks.items()}
    res = {k: {} for k in masks}
    base = {}
    print(f"Data {idx[0].date()} .. {idx[-1].date()}, {C.shape[1]} stocks; signals from {START.date()}\n")
    for H in HS:
        fwd, spy_fwd, avg_fwd = events(C, spy, H)
        last_ok = len(idx) - 2 - H                       # entry i+1, exit i+1+H must exist
        win = (idx >= START) & (np.arange(len(idx)) <= last_ok)
        bd = idx[win][::5]
        bf = fwd.loc[bd].stack().dropna()
        base[H] = dict(avg=bf.mean(), med=bf.median(), up=(bf > 0).mean(), n=len(bf))
        print(f"=== next {H} trading days ===  typical S&P 500 stock: avg {bf.mean()*100:+.2f}%, median {bf.median()*100:+.2f}%, "
              f"up {(bf>0).mean()*100:.1f}%  (signals {idx[win][0].date()} .. {idx[win][-1].date()})")
        print(f"{'rule':28} {'events':>6} {'avg':>7} {'median':>7} {'% up':>6} {'beat SPY':>8} {'vs avg':>7} {'t':>6} {'worst10%':>8} {'best10%':>8}")
        fv, sv, av = fwd.values, spy_fwd.values, avg_fwd.values
        for k, tm in trig.items():
            ii, kk = np.nonzero(tm.values & win[:, None])
            ok = ~np.isnan(fv[ii, kk])
            ii, kk = ii[ok], kk[ok]
            r = stats(fv[ii, kk], sv[ii], av[ii], idx[ii])
            res[k][H] = r
            print(f"{k:28} {r['n']:6d} {r['avg']*100:+6.2f}% {r['med']*100:+6.2f}% {r['up']*100:5.1f}% {r['beat_spy']*100:7.1f}% "
                  f"{r['vs_avg']*100:+6.2f}% {r['t']:+6.2f} {r['p10']*100:+7.1f}% {r['p90']*100:+7.1f}%")
        print()
    if out:
        json.dump({"horizons": HS, "start": str(START.date()), "baseline": base, "rules": res}, open(out, "w"), indent=1, default=float)
    if site:  # compact numbers for the website (bot/signal_stats.json)
        p = lambda v: round(float(v) * 100, 2)
        S = {"source": "research/backtest_oversold.py on today's S&P 500 members", "period": f"{START.date()} to {idx[-1].date()}",
             "horizons": {"5": "1 week", "10": "2 weeks", "21": "30 days"},
             "baseline": {str(H): {"avg": p(b["avg"]), "med": p(b["med"]), "up": p(b["up"])} for H, b in base.items()},
             "rules": {k: {str(H): {"n": int(r["n"]), "avg": p(r["avg"]), "med": p(r["med"]), "up": p(r["up"]), "beat_spy": p(r["beat_spy"]),
                                    "vs_avg": p(r["vs_avg"]), "t": round(float(r["t"]), 2), "p10": p(r["p10"])} for H, r in v.items()}
                       for k, v in res.items()}}
        json.dump(S, open(site, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], *(sys.argv[2:4]))
