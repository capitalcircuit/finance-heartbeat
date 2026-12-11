"""Robustness for backtest_hl.py leads: year-by-year carry (always-on BTC+ETH, and the picked rule), and trend long/flat
across MA lengths and per coin, vs buy & hold.   python3 research/hl_robust.py bn|hl"""
import sys
from datetime import datetime, timezone
import backtest_hl as B

coins = B.load(); days = B.days_of(coins)
yr = lambda d: datetime.fromtimestamp(d / 1000, timezone.utc).year
def by_year(dd, rr):
    out = {}
    for d, r in zip(dd, rr):
        out.setdefault(yr(d), []).append(r)
    res = {}
    for y, v in out.items():
        eq = 1
        for r in v: eq *= 1 + r
        res[y] = (eq - 1) * 100
    return res
def line(lab, res, ys):
    print(f"{lab:34s}" + "".join(f"{res.get(y, float('nan')):8.1f}" for y in ys))
ys = sorted({yr(d) for d in days})
print(f"{'':34s}" + "".join(f"{y:8d}" for y in ys))
print("-- carry, % per year on capital")
line("always short BTC+ETH vs spot", by_year(*B.carry(coins, days, -1, -1, 7, universe={"BTC", "ETH"})[:2]), ys)
line("BTC only", by_year(*B.carry(coins, days, -1, -1, 7, universe={"BTC"})[:2]), ys)
line("ETH only", by_year(*B.carry(coins, days, -1, -1, 7, universe={"ETH"})[:2]), ys)
line("top-10 >20%/yr (7d), exit <5%", by_year(*B.carry(coins, days, .20, .05, 7)[:2]), ys)
print("-- trend long/flat vs buy & hold, % per year")
for names in (["BTC"], ["ETH"], ["BTC", "ETH"]):
    line(f"buy & hold {'+'.join(names)}", by_year(*B.trend(coins, days, 0, names)), ys)
    for ma in (30, 40, 50, 60, 75, 100, 150):
        dd, rr = B.trend(coins, days, ma, names, False)
        s = B.stats(rr)
        line(f"  MA{ma} long/flat (Sharpe {s['sharpe']:.2f} dd {s['maxdd']*100:.0f}%)", by_year(dd, rr), ys)
