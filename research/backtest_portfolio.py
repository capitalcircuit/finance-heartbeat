"""Would TRADING the oversold rules have made money over 10 years, compared with just holding the market?

Usage: python research/backtest_portfolio.py prices.pkl bal_hist.json

Each rule becomes a portfolio: every signal is bought at the next close and held 21 trading days; all open positions are
equal-weighted (rebalanced daily); 0.10% cost per buy and per sell. When nothing is open the money sits in cash (0%) or,
in the "else SPY" variant, in SPY. Benchmarks: SPY, and an equal-weight portfolio of the same stocks (today's S&P 500
members, so it has the SAME survivorship bias as the rules: beating it is the fair test).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backtest_signals import load  # noqa: E402
from backtest_oversold import first_triggers, rule_masks, START  # noqa: E402
from backtest_balance import frames, groups  # noqa: E402

HOLD, COST = 21, 0.001


def stats(r):
    r = r.dropna()
    eq = (1 + r).cumprod()
    yrs = len(r) / 252
    cagr = eq.iloc[-1] ** (1 / yrs) - 1
    vol = r.std() * np.sqrt(252)
    dd = (eq / eq.cummax() - 1).min()
    return dict(total=eq.iloc[-1] - 1, cagr=cagr, vol=vol, sharpe=r.mean() / r.std() * np.sqrt(252), maxdd=dd)


def portfolio(trig, R, spy_r, fill_spy=False):
    held = trig.shift(2, fill_value=False).astype(float).rolling(HOLD, min_periods=1).max() > 0
    held &= R.notna()
    n = held.sum(axis=1)
    gross = (R.where(held)).sum(axis=1) / n.replace(0, np.nan)
    entries = (held & ~held.shift(1, fill_value=False)).sum(axis=1)
    exits = (~held & held.shift(1, fill_value=False)).sum(axis=1)
    prev_n = n.shift(1).fillna(0)
    cost = COST * (entries / n.replace(0, np.nan)).fillna(0) + COST * (exits / prev_n.replace(0, np.nan)).fillna(0)
    r = (gross - cost).fillna(spy_r if fill_spy else 0.0)
    return r, n


def main(prices, bal):
    C, V, spy, sec = load(prices)
    idx = C.index
    R = C.pct_change(fill_method=None)
    spy_r = spy.pct_change()
    m = rule_masks(C, spy)
    b30 = C / C.rolling(30).mean() - 1
    G, fin = groups(frames(json.load(open(bal)), idx, list(C.columns)))
    strong = G["STRONG (FCF+, profitable, D/E<1, curr. ratio 1.2+)"] == 1
    fcf = G["Positive free cash flow (last fiscal year)"] == 1
    base = {"10%+ below 30-day avg": b30 <= -0.10, "down 15%+ in 30 days": m["down 15%+ in 30 days"],
            "down 25%+ in 30 days": m["down 25%+ in 30 days"], "RSI(14) < 30": m["RSI(14) < 30"]}
    rules = {}
    for k, v in base.items():
        t = first_triggers(v)
        rules[k] = t
        rules[k + " + strong balance sheet"] = t & strong
        rules[k + " + positive FCF"] = t & fcf
    period = idx >= START
    ew = R.mean(axis=1)
    rows = {"SPY (buy and hold)": spy_r, "Equal-weight S&P 500 (same stocks, buy and hold)": ew}
    extra = {}
    for k, t in rules.items():
        t = t.mul(pd.Series(period, index=idx), axis=0).astype(bool)
        r0, n = portfolio(t, R, spy_r)
        r1, _ = portfolio(t, R, spy_r, fill_spy=True)
        rows[k] = r0
        rows[k + "  [else SPY]"] = r1
        extra[k] = ((n[period] > 0).mean(), n[period][n[period] > 0].mean())
    sl = slice(idx[period][0], idx[-1])
    print(f"{idx[period][0].date()} .. {idx[-1].date()}  (hold {HOLD} trading days, cost {COST*100:.2f}% per trade)\n")
    print(f"{'strategy':62} {'total':>8} {'per yr':>7} {'vol':>6} {'Sharpe':>6} {'max DD':>7} {'invested':>8} {'avg pos':>7}")
    for k, r in rows.items():
        s = stats(r.loc[sl])
        inv, pos = extra.get(k, (1.0, np.nan))
        if k.endswith("[else SPY]"):
            inv, pos = 1.0, np.nan
        print(f"{k[:62]:62} {s['total']*100:+7.0f}% {s['cagr']*100:+6.1f}% {s['vol']*100:5.1f}% {s['sharpe']:6.2f} {s['maxdd']*100:+6.0f}% "
              f"{inv*100:7.0f}% {pos:7.1f}")
    print("\nYear by year (per-year return), cash when empty:")
    keys = ["SPY (buy and hold)", "Equal-weight S&P 500 (same stocks, buy and hold)", "10%+ below 30-day avg",
            "down 15%+ in 30 days", "down 15%+ in 30 days + strong balance sheet", "down 25%+ in 30 days"]
    Y = pd.DataFrame({k[:24]: (1 + rows[k].loc[sl]).groupby(rows[k].loc[sl].index.year).prod() - 1 for k in keys})
    print((Y * 100).round(1).to_string())
    print("\nHalves (per-year return):")
    for a, b in (("2016-12-01", "2021-06-30"), ("2021-07-01", str(idx[-1].date()))):
        print(f"  {a}..{b}: " + " | ".join(f"{k[:24]} {stats(rows[k].loc[a:b])['cagr']*100:+.1f}%" for k in keys))


if __name__ == "__main__":
    main(*sys.argv[1:3])
