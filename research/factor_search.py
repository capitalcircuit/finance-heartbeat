"""Cross-sectional and trend rules for crypto perps (the kinds of signals with a published record: momentum, short-term reversal, carry, low volatility, size).
Data: 873 Binance USDT perpetuals incl. delisted, hourly candles + real funding, Dec 2023 - Nov 2026, turned into daily bars (UTC).
Universe each day: 60+ days of history and $5M+ average daily volume over the last 30 days.
Each rule ranks the universe at the daily close; weights are set for the next day and kept R days (1 or 7).
  long-short = buy the top fifth, short the bottom fifth (0.5 + 0.5 of capital, market-neutral)
  long-only  = buy the top fifth (1.0); compared with buying every coin in the universe equally
Costs: 0.075% per side on every change of weight (fees + slippage); real funding paid or received every day.
Train Dec 2023 - Jun 2025, test Jul 2025 - Nov 2026.
    python research/factor_search.py <folder of <COIN>.npz>   -> research/factor_search.txt"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from screen_search import load

SIDE = .00075; SPLIT = pd.Timestamp("2025-07-01")


def daily(folder):
    names, T, O, H, L, C, V, FU = load(folder); m, n = O.shape
    d0 = int((T[0] // 3_600_000) % 24); s = (24 - d0) % 24; nd = (n - s) // 24   # first full UTC day
    idx = s + np.arange(nd) * 24
    P = C[:, idx + 23].astype(np.float64)                     # daily close
    Vd = np.add.reduceat(np.nan_to_num(V[:, s:s + nd * 24]), np.arange(0, nd * 24, 24), axis=1)
    Fd = FU[:, idx + 24] - FU[:, idx]                         # funding paid during the day
    days = pd.to_datetime(T[idx], unit="ms").normalize()
    return names, days, P, Vd, Fd


def stats(r):
    r = pd.Series(r).dropna()
    if len(r) < 30: return dict(ann=np.nan, vol=np.nan, sharpe=np.nan, mdd=np.nan, t=np.nan)
    eq = (1 + r).cumprod(); mdd = (eq / eq.cummax() - 1).min()
    return dict(ann=r.mean() * 365 * 100, vol=r.std() * 365 ** .5 * 100, sharpe=r.mean() / r.std() * 365 ** .5, mdd=mdd * 100, t=r.mean() / r.std() * len(r) ** .5)


def run(names, days, P, Vd, Fd):
    m, nd = P.shape
    with np.errstate(invalid="ignore", divide="ignore"):
        R = np.full_like(P, np.nan); R[:, 1:] = P[:, 1:] / P[:, :-1] - 1
        age = np.cumsum(np.isfinite(P), axis=1)
        v30 = pd.DataFrame(Vd.T).rolling(30, min_periods=20).mean().to_numpy().T
        uni = (age >= 60) & (v30 >= 5e6) & np.isfinite(P)
        lag = lambda k: np.concatenate([np.full((m, k), np.nan), P[:, :-k]], axis=1)
        SIG = {f"momentum {k}d": P / lag(k) - 1 for k in (7, 14, 28, 56)}
        SIG["momentum 28d skip 7d"] = lag(7) / lag(28) - 1
        SIG.update({f"reversal {k}d": -(P / lag(k) - 1) for k in (1, 3)})
        SIG["low funding (carry)"] = -pd.DataFrame(Fd.T).rolling(7, min_periods=5).mean().to_numpy().T
        SIG["low volatility 30d"] = -pd.DataFrame(R.T).rolling(30, min_periods=20).std().to_numpy().T
        SIG["small volume (size)"] = -np.log(v30)
        SIG["big volume"] = np.log(v30)
    Rn = np.nan_to_num(R); Fn = np.nan_to_num(Fd)
    rows, curves = [], {}
    # benchmark: every coin in the universe, equal weight, rebalanced daily
    for name, sig in SIG.items():
        for reb in (1, 7):
            for kind in ("long-short", "long-only"):
                w = np.zeros(m); out = np.zeros(nd); ew_out = np.zeros(nd)
                for d in range(60, nd - 1):
                    u = uni[:, d] & np.isfinite(sig[:, d])
                    if (d - 60) % reb == 0 and u.sum() >= 20:
                        s = sig[u, d]; q = np.quantile(s, [.2, .8]); new = np.zeros(m); ix = np.flatnonzero(u)
                        top = ix[s >= q[1]]; bot = ix[s <= q[0]]
                        if kind == "long-short": new[top] = .5 / len(top); new[bot] = -.5 / len(bot)
                        else: new[top] = 1 / len(top)
                        cost = np.abs(new - w).sum() * SIDE; w = new
                    else: cost = 0
                    out[d + 1] = (w * Rn[:, d + 1]).sum() - (w * Fn[:, d + 1]).sum() - cost
                    if kind == "long-only":
                        e = uni[:, d]; ew_out[d + 1] = Rn[e, d + 1].mean() - Fn[e, d + 1].mean() if e.any() else 0
                r = pd.Series(out, index=days)[days[61]:]; tr, ts = r[r.index < SPLIT], r[r.index >= SPLIT]
                rec = {"rule": name, "kind": kind, "rebalance": f"{reb}d"}
                for nm, part in (("train", tr), ("test", ts)): rec.update({f"{k}_{nm}": v for k, v in stats(part).items()})
                if kind == "long-only":
                    ex = r - pd.Series(ew_out, index=days)[days[61]:]
                    rec["excess_train"] = ex[ex.index < SPLIT].mean() * 36500; rec["excess_test"] = ex[ex.index >= SPLIT].mean() * 36500
                    curves["all coins equal weight"] = pd.Series(ew_out, index=days)[days[61]:]
                rows.append(rec); curves[f"{name} | {kind} | {reb}d"] = r
        print(name, flush=True)
    return pd.DataFrame(rows), curves


if __name__ == "__main__":
    names, days, P, Vd, Fd = daily(sys.argv[1])
    print(len(names), "coins", len(days), "days", days[0].date(), days[-1].date())
    D, curves = run(names, days, P, Vd, Fd)
    pd.to_pickle((D, curves), "/tmp/claude-1000/s/672103586184/scratchpad/factor_curves.pkl")
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
    b = curves["all coins equal weight"]
    L = [f"{len(names)} coins, {days[0].date()} to {days[-1].date()}. Yearly %, Sharpe, worst drop %, t (daily). Train to Jun 2025, test from Jul 2025.",
         f"Benchmark, all universe coins equal weight (long only): train {stats(b[b.index < SPLIT])}, test {stats(b[b.index >= SPLIT])}", ""]
    c = ["rule", "kind", "rebalance", "ann_train", "sharpe_train", "mdd_train", "t_train", "ann_test", "sharpe_test", "mdd_test", "t_test", "excess_train", "excess_test"]
    L.append(D.sort_values(["kind", "sharpe_train"], ascending=[True, False])[c].round(2).to_string(index=False))
    Path(__file__).with_name("factor_search.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))
