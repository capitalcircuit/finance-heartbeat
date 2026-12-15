"""Short-only rules (no buying at all) on crypto perps. 904 Binance USDT perpetuals incl. delisted, daily closes from hourly candles, Dec 2023 - Nov 2026, real funding (shorts receive positive rates).
All capital on the short side (1x), equal weight, 0.075% per side on every change of weight. Universe: 60+ days of history, $5M+ average daily volume over 30 days.
Rules: always short everything / the 28-day losers / the 28-day winners / the highest-funding fifth; the same only while Bitcoin is below its 50-day average (else cash);
and Bitcoin, Ether alone with that trend filter. Weekly picks for baskets, the trend filter checked daily.
    python research/short_only.py <folder of <COIN>.npz>  -> research/short_only.txt"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from momentum_verify import frames

SIDE = .00075; SPLIT = pd.Timestamp("2025-07-01")


def run(C, V, F, pick, trend=False, reb=7):
    R = C.pct_change(fill_method=None).fillna(0); Fn = F.reindex(C.index).fillna(0)
    age = C.notna().cumsum(); v30 = V.rolling(30, min_periods=20).mean(); m28 = C / C.shift(28) - 1; f7 = Fn.rolling(7).mean()
    btc = C["BTCUSDT"]; down = btc < btc.rolling(50).mean()
    w = pd.Series(0.0, index=C.columns); out = []; base = None
    for i in range(60, len(C.index) - 1):
        t = C.index[i]; cost = 0
        if (i - 60) % reb == 0 or base is None:
            u = (age.loc[t] >= 60) & (v30.loc[t] >= 5e6) & C.loc[t].notna()
            base = pick(u, m28.loc[t], f7.loc[t])
        tgt = pd.Series(0.0, index=C.columns)
        if base is not None and len(base) and (not trend or down.loc[t]): tgt[base] = -1 / len(base)
        cost = (tgt - w).abs().sum() * SIDE; w = tgt
        nx = C.index[i + 1]; out.append((nx, (w * R.loc[nx]).sum() - (w * Fn.loc[nx]).sum() - cost))
    return pd.Series(dict(out))


def summ(r):
    eq = (1 + r).cumprod(); yrs = len(r) / 365
    by = "  ".join(f"{y}: {((1 + g).prod() - 1) * 100:+.0f}%" for y, g in r.groupby(r.index.year))
    tr, ts = r[r.index < SPLIT], r[r.index >= SPLIT]
    return (f"per year {(eq.iloc[-1] ** (1 / yrs) - 1) * 100:+6.1f}% | worst drop {((eq / eq.cummax()) - 1).min() * 100:6.1f}% | t {r.mean() / r.std() * len(r) ** .5:+.2f} | "
            f"first half {((1 + tr).prod() - 1) * 100:+.0f}%, second half {((1 + ts).prod() - 1) * 100:+.0f}% | {by}")


if __name__ == "__main__":
    C, V, F = frames(sys.argv[1]); L = [f"{C.shape[1]} coins {C.index[0].date()} to {C.index[-1].date()}. Short only, 1x, costs + real funding. First half to Jun 2025."]
    fifth = lambda s, lo: s.index[s <= s.quantile(.2)] if lo else s.index[s >= s.quantile(.8)]
    P = {"everything": lambda u, m, f: u.index[u],
         "28-day losers (bottom fifth)": lambda u, m, f: fifth(m[u].dropna(), True),
         "28-day winners (top fifth)": lambda u, m, f: fifth(m[u].dropna(), False),
         "highest funding (top fifth)": lambda u, m, f: fifth(f[u].dropna(), False),
         "Bitcoin": lambda u, m, f: pd.Index(["BTCUSDT"]), "Ether": lambda u, m, f: pd.Index(["ETHUSDT"]), "Bitcoin + Ether": lambda u, m, f: pd.Index(["BTCUSDT", "ETHUSDT"])}
    for nm, fn in P.items():
        for tr in (False, True):
            r = run(C, V, F, fn, trend=tr); L.append(f"{('short ' + nm + (' | only while BTC < 50-day avg' if tr else ' | always')):72s} {summ(r)}"); print(L[-1], flush=True)
    b = C["BTCUSDT"].pct_change().dropna(); L.append(f"{'(for reference) Bitcoin price itself':72s} {summ(b[b.index >= C.index[61]])}")
    Path(__file__).with_name("short_only.txt").write_text("\n".join(L) + "\n"); print(L[-1])
