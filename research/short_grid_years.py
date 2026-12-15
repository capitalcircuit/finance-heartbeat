"""Runs short_grid.coin() on 40 large Binance perps with hourly data since 2020-21 (research/bn_data_1h + funding from research/bn_data, converted to npz) and reports each year.
Survivors only (coins still listed in 2026). Usage: python research/short_grid_years.py <folder of npz made from bn_data_1h>"""
import sys; sys.path.insert(0,"research")
import numpy as np, pandas as pd
import short_grid as G
G.T0 = pd.Timestamp("2020-01-06").value // 10**6; G.NW = 360
from pathlib import Path
bz = np.load(Path(sys.argv[1]) / "BTCUSDT.npz")["k"]; bz = bz[np.argsort(bz[:, 0])]
b24 = pd.Series(bz[:, 4], index=bz[:, 0].astype(np.int64)); b24 = b24 / b24.shift(24) - 1
A = sum(x for x in (G.coin((f, b24)) for f in sorted(Path(sys.argv[1]).glob("*.npz"))) if x is not None)
wk = pd.to_datetime(G.T0 + np.arange(G.NW) * 7 * 24 * G.HR, unit="ms").year
rows = []
for ri, rn in enumerate(G.RULES):
    for a, tp in enumerate(G.TPL):
        for b, sl in enumerate(G.SLL):
            rec = {"entry": rn, "tp": tp*100, "sl": sl*100}
            for y in range(2021, 2027):
                m = wk == y; s, n = A[0, ri, a, b, m].sum(), A[1, ri, a, b, m].sum(); rec[y] = s / n * 100 if n else np.nan; rec[f"n{y}"] = n
            rows.append(rec)
D = pd.DataFrame(rows); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 100)
yrs = list(range(2021, 2027))
pick = D[(D.entry.isin(["random (once a day)", "6 green hours", "new 7-day high", "5 green hours, below 7-day avg", "3 green hours"])) & (D.tp.isin([3, 10, 15])) & (D.sl.isin([15, 25, 35]))]
print("average % per trade by year, 40 large coins (survivors), hourly, funding included")
print(pick[["entry", "tp", "sl"] + yrs].round(2).to_string(index=False))
print("trades per year for random:", D[(D.entry.str.startswith("random")) & (D.tp == 3) & (D.sl == 35)][[f"n{y}" for y in yrs]].to_string(index=False))
D.to_pickle("/tmp/claude-1000/s/672103586184/scratchpad/sg_old.pkl")
