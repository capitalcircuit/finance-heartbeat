"""Short only: take profit at -3%, stop loss at +35%, out after 30 days at the latest. Which entry works best, per coin and overall?
873 Binance USDT perpetuals incl. delisted, hourly candles + real funding (shorts receive positive rates), Dec 2023 - Nov 2026. $2M+ traded in the 24 h before the signal.
Entry at the next hour's open; if target and stop are both inside one hour, it counts as the stop. 0.15% per trade. One trade per coin per rule at a time.
Each coin's best entry is picked on TRAIN (Dec 2023 - Jun 2025) and judged on TEST (Jul 2025 - Nov 2026).
Break-even win rate: (35 + 0.15) / (3 + 35) = 92.5%.
    python research/short_tp3_sl35.py <folder of <COIN>.npz>  -> research/short_tp3_sl35.txt"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd

HR = 3_600_000; TP = .03; SL = .35; MAXH = 720; COST = .0015; VOL = 2e6
SPLIT = pd.Timestamp("2025-07-01").value // 10 ** 6


def outcomes(o, h, l, F):
    """For an entry at the open of every hour e: (exit hour, net result of the short)."""
    n = len(o); ex = np.full(n, -1); res = np.full(n, np.nan)
    hh = np.nan_to_num(h, nan=-np.inf); ll = np.nan_to_num(l, nan=np.inf)
    todo = np.flatnonzero(np.isfinite(o))
    for win in (48, MAXH):
        if not len(todo): break
        todo = todo[todo + win < n]
        idx = todo[:, None] + np.arange(win)[None, :]; p = o[todo][:, None]
        tp = ll[idx] <= p * (1 - TP); sl = hh[idx] >= p * (1 + SL)
        a = np.where(tp.any(1), tp.argmax(1), 10 ** 9); b = np.where(sl.any(1), sl.argmax(1), 10 ** 9)
        done = (a < 10 ** 9) | (b < 10 ** 9) | (win == MAXH)
        for k in np.flatnonzero(done):
            e = todo[k]
            if b[k] <= a[k] and b[k] < 10 ** 9: x, r = e + b[k], -SL
            elif a[k] < 10 ** 9: x, r = e + a[k], TP
            else:
                x = e + MAXH; r = -(o[x] / o[e] - 1) if np.isfinite(o[x]) else np.nan
            ex[e] = x; res[e] = r + (F[x + 1] - F[e]) - COST
        todo = todo[~done]
    return ex, res


def coin(f):
    z = np.load(f); k = z["k"]
    if len(k) < 2000 or f.stem in ("BTCDOMUSDT", "USDCUSDT"): return None
    k = k[np.argsort(k[:, 0])]; k = k[np.r_[True, np.diff(k[:, 0]) > 0]]
    T = np.arange(k[0, 0], k[-1, 0] + HR, HR); n = len(T); ix = ((k[:, 0] - T[0]) // HR).astype(int)
    o, h, l, c, v = (np.full(n, np.nan) for _ in range(5))
    for A, j in ((o, 1), (h, 2), (l, 3), (c, 4), (v, 5)): A[ix] = k[:, j]
    F = np.zeros(n + 1); fu = z["f"]
    if len(fu): np.add.at(F, np.clip(((fu[:, 0] - T[0]) // HR).astype(int), 0, n - 1) + 1, fu[:, 1])
    F = np.cumsum(F)
    v24 = pd.Series(np.nan_to_num(v)).rolling(24).sum().to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        G = c > o; z_ = np.arange(n); g = z_ - np.maximum.accumulate(np.where(~G, z_, -1))
        sh = lambda a, s: np.r_[np.full(s, np.nan), a[:-s]]
        r1 = c / o - 1; r4 = c / sh(c, 4) - 1; r24 = c / sh(c, 24) - 1
        hi7 = pd.Series(h).rolling(168, min_periods=160).max().to_numpy(); f8 = F[1:] - np.r_[np.full(8, np.nan), F[1:-8]]
        S = {"any hour": np.ones(n, bool), **{f"{q} green hours in a row": g == q for q in (3, 4, 5, 6)},
             **{f"up {x:.0%} in 1 h": r1 >= x for x in (.02, .03, .05, .10)}, **{f"up {x:.0%} in 4 h": r4 >= x for x in (.05, .10, .20)},
             **{f"up {x:.0%} in 24 h": r24 >= x for x in (.10, .20, .30)}, "new 7-day high": h >= hi7, "funding high": f8 > .0003, "down 10% in 24 h": r24 <= -.10}
    ex, res = outcomes(o, h, l, F); rows = []
    for name, sig in S.items():
        cand = np.flatnonzero(sig & (v24 >= VOL)); free = -1
        for i in cand:
            e = i + 1
            if e <= free or e >= n or ex[e] < 0 or not np.isfinite(res[e]): continue
            free = ex[e]; rows.append((f.stem, name, T[i] >= SPLIT, res[e], ex[e] - e))
    return pd.DataFrame(rows, columns=["coin", "rule", "test", "r", "hours"])


def main(folder):
    cache = Path("/tmp/claude-1000/s/672103586184/scratchpad/tp3sl35.pkl")
    if "reuse" in sys.argv and cache.exists(): X = pd.read_pickle(cache)
    else:
        with ProcessPoolExecutor(12) as ex: X = pd.concat([x for x in ex.map(coin, sorted(Path(folder).glob("*.npz"))) if x is not None], ignore_index=True)
        X.to_pickle(cache)
    X["test"] = X.test.astype(bool)
    L = [f"{X.coin.nunique()} coins, {len(X):,} trades. Short, take +3%, stop -35%, max 30 days, 0.15% + funding. Break-even win rate 92.5%. Train to Jun 2025, test from Jul 2025.", ""]
    s = lambda d: f"trades {len(d):7,d} | won {(d.r > 0).mean() * 100:5.1f}% | stopped {(d.r < -.3).mean() * 100:4.1f}% | avg {d.r.mean() * 100:+.2f}% | median hours {d.hours.median():.0f}"
    L.append("SAME ENTRY FOR ALL COINS:")
    for rule, d in X.groupby("rule"): L.append(f"  {rule:26s} train: {s(d[~d.test])}\n  {'':26s} test:  {s(d[d.test])}")
    # per coin: best rule on train (10+ trades), judged on test
    tr = X[~X.test].groupby(["coin", "rule"]).r.agg(["mean", "size"]).reset_index(); tr = tr[tr["size"] >= 10]
    best = tr.sort_values("mean").groupby("coin").tail(1).set_index("coin")
    te = X[X.test].set_index(["coin", "rule"]); picked = te.loc[te.index.isin(list(best.reset_index()[["coin", "rule"]].itertuples(index=False, name=None)))]
    anyr = X[X.test & (X.rule == "any hour")]
    L += ["", f"BEST ENTRY PER COIN (picked on train, {len(best)} coins with 10+ train trades):",
          f"  in train (where it was picked): avg {best['mean'].mean() * 100:+.2f}% per trade, {(best['mean'] > 0).mean() * 100:.0f}% of coins profitable",
          f"  in test (new data):            {s(picked.reset_index())}",
          f"  coins whose pick made money in test: {(picked.groupby(level=0).r.mean() > 0).mean() * 100:.0f}% of {picked.index.get_level_values(0).nunique()}",
          f"  same coins, 'any hour' entry in test: {s(anyr[anyr.coin.isin(best.index)])}",
          "  most picked entries: " + ", ".join(f"{k} ({v})" for k, v in best['rule'].value_counts().head(6).items())]
    by = X[X.rule == "any hour"].assign(y=lambda d: d.test.map({False: "train", True: "test"}))
    Path(__file__).with_name("short_tp3_sl35.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
