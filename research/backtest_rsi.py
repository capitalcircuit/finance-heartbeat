"""Well-known RSI / trend rules, traded as portfolios, on S&P 500 stocks (2016-12..) and on SPY itself (2009..; no survivorship bias).

Usage: python research/backtest_rsi.py prices.pkl

Stocks: each signal bought at the next close, held H trading days, open positions equal-weighted, 0.10% per trade, cash when empty;
compared with an equal-weight hold of the same stocks (same survivorship bias).
SPY: in the market only while a rule says so (decided on today's close, applied from the next day), else cash; 0.05% per switch.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backtest_signals import load, rsi  # noqa: E402
from backtest_oversold import first_triggers, START  # noqa: E402

COST = 0.001


def stats(r):
    r = r.dropna()
    eq = (1 + r).cumprod()
    return dict(cagr=eq.iloc[-1] ** (252 / len(r)) - 1, vol=r.std() * np.sqrt(252),
                sharpe=r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else np.nan, dd=(eq / eq.cummax() - 1).min())


def stock_portfolio(trig, R, H):
    held = trig.shift(2, fill_value=False).astype(float).rolling(H, min_periods=1).max() > 0
    held &= R.notna()
    n = held.sum(axis=1)
    gross = R.where(held).sum(axis=1) / n.replace(0, np.nan)
    ent = (held & ~held.shift(1, fill_value=False)).sum(axis=1)
    ext = (~held & held.shift(1, fill_value=False)).sum(axis=1)
    cost = COST * (ent / n.replace(0, np.nan)).fillna(0) + COST * (ext / n.shift(1).replace(0, np.nan)).fillna(0)
    return (gross - cost).fillna(0.0), n


def spy_timing(inmkt, r, cost=0.0005):
    pos = inmkt.shift(1, fill_value=False).astype(float)          # decided at today's close, held from tomorrow
    sw = pos.diff().abs().fillna(0)
    return pos * r - sw * cost, pos


def line(name, r, extra=""):
    s = stats(r)
    return f"{name[:58]:58} {s['cagr']*100:+6.1f}% {s['vol']*100:5.1f}% {s['sharpe']:6.2f} {s['dd']*100:+5.0f}% {extra}"


def main(prices):
    C, V, spy, sec = load(prices)
    idx = C.index
    R = C.pct_change(fill_method=None)
    ma200 = C.rolling(200).mean()
    ma5 = C.rolling(5).mean()
    r2, r14 = rsi(C, 2), rsi(C, 14)
    up = C > ma200
    per = pd.Series(idx >= START, index=idx)
    gate = lambda m: m.fillna(False).astype(bool).mul(per, axis=0).astype(bool)
    rules = [
        ("RSI(2) < 10 & above 200-day avg, hold 5 days", (r2 < 10) & up, 5),
        ("RSI(2) < 5 & above 200-day avg, hold 5 days", (r2 < 5) & up, 5),
        ("RSI(2) < 10 (any trend), hold 5 days", r2 < 10, 5),
        ("RSI(14) < 30 & above 200-day avg, hold 10 days", (r14 < 30) & up, 10),
        ("RSI(14) > 70 (momentum), hold 21 days", r14 > 70, 21),
        ("RSI(14) > 70 & above 200-day avg, hold 21 days", (r14 > 70) & up, 21),
        ("Close below 5-day avg & above 200-day avg, hold 5 days", (C < ma5 * 0.97) & up, 5),
    ]
    ew = R.mean(axis=1).fillna(0)
    sl = slice(idx[per.values][0], idx[-1])
    halves = (("2016-12-01", "2021-06-30"), ("2021-07-01", str(idx[-1].date())))
    hdr = f"{'':58} {'per yr':>7} {'vol':>6} {'Sharpe':>6} {'maxDD':>6}  | per yr 2016-21 | per yr 2021-26 | invested, avg positions"
    print(f"=== S&P 500 stocks (today's members), {sl.start.date()} .. {sl.stop.date()} ===\n{hdr}")
    def halves_txt(r):
        return " | ".join(f"{stats(r.loc[a:b])['cagr']*100:+6.1f}%" for a, b in halves)
    print(line("SPY buy and hold", spy.pct_change().loc[sl]), "|", halves_txt(spy.pct_change().loc[sl]))
    print(line("Equal-weight same stocks, buy and hold", ew.loc[sl]), "|", halves_txt(ew.loc[sl]))
    for name, m, H in rules:
        t = first_triggers(gate(m)) if H > 5 else gate(m) & ~gate(m).shift(1, fill_value=False)
        r, n = stock_portfolio(t, R, H)
        r = r.loc[sl]; nn = n.loc[sl]
        print(line(name, r), "|", halves_txt(r), f"| {(nn>0).mean()*100:.0f}%, {nn[nn>0].mean():.0f}")

    # SPY timing, 2009-07 .. (first 200-day average + warm-up), no survivorship bias
    sr = spy.pct_change().fillna(0)
    s_ma200, s_ma5 = spy.rolling(200).mean(), spy.rolling(5).mean()
    s_r2 = rsi(spy.to_frame(), 2).iloc[:, 0]
    s_r14 = rsi(spy.to_frame(), 14).iloc[:, 0]
    s0 = idx[250]
    ssl = slice(s0, idx[-1])
    sh = (("2009-01-01", "2017-12-31"), ("2018-01-01", str(idx[-1].date())))
    print(f"\n=== SPY itself (S&P 500 index fund), {s0.date()} .. {idx[-1].date()}: no survivorship bias ===")
    print(f"{'':58} {'per yr':>7} {'vol':>6} {'Sharpe':>6} {'maxDD':>6}  | per yr 2009-17 | per yr 2018-26 | time in market")
    def sh_txt(r):
        return " | ".join(f"{stats(r.loc[a:b])['cagr']*100:+6.1f}%" for a, b in sh)
    print(line("Buy and hold", sr.loc[ssl]), "|", sh_txt(sr.loc[ssl]), "| 100%")
    # RSI(2) mean reversion: enter when RSI(2) < 10 and above 200-day avg; exit when close > 5-day avg (Connors-style)
    def stateful(entry, exit_):
        st, out = False, []
        for e, x in zip(entry.values, exit_.values):
            if not st and e:
                st = True
            elif st and x:
                st = False
            out.append(st)
        return pd.Series(out, index=entry.index)
    timing = [
        ("Above 200-day avg, else cash (trend filter)", spy > s_ma200),
        ("RSI(2) < 10 & above 200-day, exit when close > 5-day avg", stateful((s_r2 < 10) & (spy > s_ma200), spy > s_ma5)),
        ("RSI(2) < 10 (any trend), exit when close > 5-day avg", stateful(s_r2 < 10, spy > s_ma5)),
        ("RSI(14) < 30, exit when RSI(14) > 50", stateful(s_r14 < 30, s_r14 > 50)),
        ("RSI(14) > 50 (momentum), else cash", s_r14 > 50),
    ]
    for name, m in timing:
        r, pos = spy_timing(m.fillna(False), sr)
        print(line(name, r.loc[ssl]), "|", sh_txt(r.loc[ssl]), f"| {pos.loc[ssl].mean()*100:.0f}%")
        if pos.loc[ssl].mean() < 0.5:
            # what the same days earned per year IN the market, vs buy and hold's average day
            days = r.loc[ssl][pos.loc[ssl] > 0]
            print(f"{'':58}   avg day in market {days.mean()*100:+.3f}% vs avg day overall {sr.loc[ssl].mean()*100:+.3f}% "
                  f"({len(days)} days, win rate {(days>0).mean()*100:.0f}%)")


if __name__ == "__main__":
    main(sys.argv[1])
