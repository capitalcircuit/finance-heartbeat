"""Two-sided grid (hl_grid2.short_grid + high_winrate.grid, 2% / 5 lots / stop) on Binance hourly, 39 alts + BTC/ETH,
2020-2026, Hyperliquid fees. Per year, median and average across coins, vs buy & hold. Tests bull years too.
    python3 research/grid2_bn.py"""
import statistics as st
import sys
from datetime import datetime, timezone

sys.argv = [sys.argv[0], "bn"]
import high_winrate as W
W.MAKER, W.TAKER = 0.00015, 0.00045
import hl_grid2 as G

coins = W.load()
yr = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year
by = {}
for n, c in coins.items():
    _, L = W.grid(c, .02, 5, True)
    _, S = G.short_grid(c, .02, 5)
    m = min(len(L), len(S))
    px = dict(zip(c["t"], c["c"]))
    ys = {}
    for i in range(m):
        ys.setdefault(yr(L[i][0]), []).append((L[i][1], S[i][1], px.get(L[i][0])))
    for y, v in ys.items():
        if len(v) < 24 * 200:
            continue
        two = (0.5 * v[-1][0] + 0.5 * v[-1][1]) / (0.5 * v[0][0] + 0.5 * v[0][1]) - 1
        by.setdefault(y, []).append((n, two, v[-1][0] / v[0][0] - 1, v[-1][1] / v[0][1] - 1, v[-1][2] / v[0][2] - 1))
print(f"{len(coins)} coins. Per-year return of a fresh-each-year comparison (two-sided = 50/50 long and short grid)")
print(f"{'year':5s} {'coins':>5s} {'two-sided med/avg':>20s} {'% coins >0':>10s} {'long med':>9s} {'short med':>10s} {'b&h med':>8s}")
for y in sorted(by):
    v = by[y]
    print(f"{y:5d} {len(v):5d} {st.median(x[1] for x in v)*100:+8.1f}% / {st.mean(x[1] for x in v)*100:+6.1f}% "
          f"{sum(x[1] > 0 for x in v)/len(v)*100:9.0f}% {st.median(x[2] for x in v)*100:+8.1f}% {st.median(x[3] for x in v)*100:+9.1f}% "
          f"{st.median(x[4] for x in v)*100:+7.1f}%")
