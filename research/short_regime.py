"""Can a market filter tell WHEN shorting altcoins pays? Shorts made money in falling years and lost in rising ones (short_grid_years.py); this tests filters fixed in advance.
Trades: short at a random time (00:00 UTC each day) or after 3 green hours while below the 7-day average (one per coin per day); TP/SL pairs 3/35, 5/8, 10/25 %; out after 7 days;
0.15% + real funding; same-hour target and stop = stop. $2M+ traded in the 24 h before.
Filters use only data up to the day BEFORE the entry:
  BTC < 50-day avg | BTC < 200-day avg | breadth: 60%+ of coins below their own 50-day avg | alt index 30-day return < 0 |
  alts weaker than BTC over 30 days | average funding of the last 7 days high (> 0.01% per 8 h) | breadth + BTC < 50-day avg
    python research/short_regime.py <npz folder> <label>   (run on the 841-coin set and on the 40 coins since 2021)  -> research/short_regime_<label>.txt"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd

HR = 3_600_000; W = 168; COST = .0015; VOL = 2e6
PAIRS = [(.03, .35), (.05, .08), (.10, .25)]


def load(f):
    z = np.load(f); k = z["k"]
    if len(k) < 2000 or f.stem in ("BTCDOMUSDT", "USDCUSDT"): return None
    k = k[np.argsort(k[:, 0])]; k = k[np.r_[True, np.diff(k[:, 0]) > 0]]
    T = np.arange(k[0, 0], k[-1, 0] + HR, HR).astype(np.int64); n = len(T); ix = ((k[:, 0] - T[0]) // HR).astype(int)
    o, h, l, c, v = (np.full(n, np.nan) for _ in range(5))
    for A, j in ((o, 1), (h, 2), (l, 3), (c, 4), (v, 5)): A[ix] = k[:, j]
    F = np.zeros(n + 1); fu = z["f"]
    if len(fu): np.add.at(F, np.clip(((fu[:, 0] - T[0]) // HR).astype(int), 0, n - 1) + 1, fu[:, 1])
    return T, o, h, l, c, v, np.cumsum(F)


def trades(f):
    x = load(f)
    if x is None: return None
    T, o, h, l, c, v, F = x; n = len(T)
    v24 = pd.Series(np.nan_to_num(v)).rolling(24).sum().to_numpy()
    with np.errstate(invalid="ignore"):
        G = c > o; z = np.arange(n); g = z - np.maximum.accumulate(np.where(~G, z, -1)); ma = pd.Series(c).rolling(168, min_periods=160).mean().to_numpy()
    hour = (T // HR) % 24; out = []
    for kind, sig in (("random", hour == 0), ("3 green, below 7-day avg", (g == 3) & (c < ma))):
        E = np.flatnonzero(sig & (v24 >= VOL)) + 1; E = E[E < n - W - 1]; E = E[np.isfinite(o[E])]
        keep, last = [], -10 ** 9
        for e in E:
            if e - last >= 24: keep.append(e); last = e
        E = np.array(keep, int)
        if not len(E): continue
        hw = np.lib.stride_tricks.sliding_window_view(np.nan_to_num(h, nan=-np.inf), W)[E]; lw = np.lib.stride_tricks.sliding_window_view(np.nan_to_num(l, nan=np.inf), W)[E]
        p = o[E][:, None]; dn = np.maximum.accumulate(1 - lw / p, axis=1); up = np.maximum.accumulate(hw / p - 1, axis=1)
        fin = -(c[E + W - 1] / o[E] - 1); rec = {"coin": f.stem, "t": T[E], "kind": kind}
        for tp, sl in PAIRS:
            ta = np.where(dn[:, -1] >= tp, np.argmax(dn >= tp, axis=1), W); tb = np.where(up[:, -1] >= sl, np.argmax(up >= sl, axis=1), W)
            win = ta < tb; loss = (tb <= ta) & (tb < W); xx = np.where(win, ta, np.where(loss, tb, W - 1))
            rec[f"{tp * 100:.0f}/{sl * 100:.0f}"] = np.where(win, tp, np.where(loss, -sl, fin)) + (F[E + xx + 1] - F[E]) - COST
        out.append(pd.DataFrame(rec))
    return pd.concat(out) if out else None


def daily(f):
    x = load(f)
    if x is None: return None
    T, o, h, l, c, v, F = x
    d = pd.DataFrame({"c": c, "v": np.nan_to_num(v), "f": np.diff(F)}, index=pd.to_datetime(T, unit="ms"))
    r = d.resample("1D").agg({"c": "last", "v": "sum", "f": "sum"}); r.columns = pd.MultiIndex.from_product([[f.stem], r.columns]); return r


def regimes(D):
    C = D.xs("c", axis=1, level=1); V = D.xs("v", axis=1, level=1); Fd = D.xs("f", axis=1, level=1)
    live = (V.rolling(30, min_periods=20).mean() >= 2e6) & C.notna()
    btc = C["BTCUSDT"]; alts = C.drop(columns="BTCUSDT")
    below50 = (C < C.rolling(50).mean()).where(live); breadth = below50.mean(axis=1)
    alt30 = (alts / alts.shift(30) - 1).where(live.drop(columns="BTCUSDT")).mean(axis=1); btc30 = btc / btc.shift(30) - 1
    fund7 = Fd.where(live).rolling(7).mean().mean(axis=1)
    R = pd.DataFrame({"BTC < 50-day avg": btc < btc.rolling(50).mean(), "BTC < 200-day avg": btc < btc.rolling(200).mean(),
                      "60%+ of coins below their 50-day avg": breadth >= .6, "alt index down over 30 days": alt30 < 0,
                      "alts weaker than BTC over 30 days": alt30 < btc30, "funding high (crowded longs)": fund7 > .0003})
    R["breadth + BTC < 50-day avg"] = R.iloc[:, 0] & R.iloc[:, 2]
    return R.shift(1)   # known the day before


if __name__ == "__main__":
    folder, label = Path(sys.argv[1]), sys.argv[2]; files = sorted(folder.glob("*.npz"))
    with ProcessPoolExecutor(10) as ex:
        X = pd.concat([x for x in ex.map(trades, files) if x is not None], ignore_index=True)
        D = pd.concat([x for x in ex.map(daily, files) if x is not None], axis=1).sort_index()
    R = regimes(D); X["day"] = pd.to_datetime(X.t, unit="ms").dt.normalize(); X["year"] = X.day.dt.year
    X = X.join(R, on="day"); X = X[X.day >= R.dropna().index[0]] if label == "old40" else X[X.day >= X.day.min() + pd.Timedelta(days=60)]
    yrs = sorted(X.year.unique()); L = [f"{label}: {X.coin.nunique()} coins, {X.day.min().date()} to {X.day.max().date()}. Average % per trade by year; 'kept' = share of trades the filter allows."]
    for kind in X.kind.unique():
        for pair in [f"{tp * 100:.0f}/{sl * 100:.0f}" for tp, sl in PAIRS]:
            L.append(f"\n{kind}, take {pair.split('/')[0]}% / stop {pair.split('/')[1]}%:")
            for flt in ["(no filter)"] + list(R.columns):
                S = X[X.kind == kind] if flt == "(no filter)" else X[(X.kind == kind) & (X[flt] == True)]
                by = S.groupby("year")[pair].mean() * 100
                L.append(f"  {flt:38s} kept {len(S) / max(1, (X.kind == kind).sum()) * 100:4.0f}% | all {S[pair].mean() * 100:+.2f}% | " + " ".join(f"{y}:{by.get(y, np.nan):+.2f}" for y in yrs) + f" | years up {(by > 0).sum()}/{len(yrs)}")
    Path(__file__).with_name(f"short_regime_{label}.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))
