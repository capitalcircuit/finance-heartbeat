"""Stress test of crypto cross-sectional momentum (from factor_search.py): rank coins by their past K-day return, buy the top fraction, short the bottom fraction,
rebalance every R days. Varies K, R, rebalance day, fraction, volume floor, costs; splits by year. Same data and accounting as factor_search.py.
    python research/momentum_check.py <folder of <COIN>.npz>  -> research/momentum_check.txt"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from factor_search import daily, stats


def mom(P, Vd, Fd, days, K=28, skip=0, R=7, off=0, frac=.2, floor=5e6, side=.00075, legs=(.5, .5)):
    m, nd = P.shape
    with np.errstate(invalid="ignore", divide="ignore"):
        Rr = np.full_like(P, np.nan); Rr[:, 1:] = P[:, 1:] / P[:, :-1] - 1
        lag = lambda k: np.concatenate([np.full((m, k), np.nan), P[:, :-k]], axis=1) if k else P
        sig = lag(skip) / lag(K) - 1
        age = np.cumsum(np.isfinite(P), axis=1); v30 = pd.DataFrame(Vd.T).rolling(30, min_periods=20).mean().to_numpy().T
        uni = (age >= 60) & (v30 >= floor) & np.isfinite(P) & np.isfinite(sig)
    Rn = np.nan_to_num(Rr); Fn = np.nan_to_num(Fd); w = np.zeros(m); out = np.zeros(nd); nl = []
    for d in range(60, nd - 1):
        cost = 0
        if (d - 60 - off) % R == 0 and uni[:, d].sum() >= 20:
            ix = np.flatnonzero(uni[:, d]); s = sig[ix, d]; q = np.quantile(s, [frac, 1 - frac]); new = np.zeros(m)
            top, bot = ix[s >= q[1]], ix[s <= q[0]]; new[top] = legs[0] / len(top); new[bot] = -legs[1] / len(bot); nl.append(len(top))
            cost = np.abs(new - w).sum() * side; w = new
        out[d + 1] = (w * Rn[:, d + 1]).sum() - (w * Fn[:, d + 1]).sum() - cost
    return pd.Series(out, index=days)[days[61]:], np.mean(nl)


if __name__ == "__main__":
    names, days, P, Vd, Fd = daily(sys.argv[1]); L = []
    f = lambda r: "yearly {ann:+6.1f}%  sharpe {sharpe:+.2f}  worst drop {mdd:6.1f}%  t {t:+.2f}".format(**stats(r))
    def line(lab, **kw):
        r, n = mom(P, Vd, Fd, days, **kw); y = " ".join(f"{k}:{v * 36500 / 365 * 365 / 100:+.0f}%" for k, v in r.groupby(r.index.year).apply(lambda x: x.mean() * 365).items())
        L.append(f"{lab:44s} {f(r)} | coins per leg {n:4.0f} | by year (yearly rate) {' '.join(f'{k}:{v * 100:+.0f}%' for k, v in r.groupby(r.index.year).apply(lambda x: x.mean() * 365).items())}"); print(L[-1], flush=True); return r
    base = line("28d, weekly, top/bottom 20%, $5M+ (base)")
    for K in (14, 21, 42, 56): line(f"lookback {K}d", K=K)
    line("28d skip last 7d", skip=7)
    for off in range(1, 7): line(f"rebalance day shifted +{off}", off=off)
    for fr in (.1, .3): line(f"top/bottom {fr:.0%}", frac=fr)
    for fl in (2e7, 1e8): line(f"volume ${fl / 1e6:.0f}M+", floor=fl)
    line("costs doubled (0.15% per side)", side=.0015)
    line("long leg only (winners, 50% of capital)", legs=(.5, 0))
    line("short leg only (losers, 50% of capital)", legs=(0, .5))
    Path(__file__).with_name("momentum_check.txt").write_text("\n".join(L) + "\n")
