"""Independent re-check of the 28-day momentum long-short (factor_search.py / momentum_check.py), written separately with pandas, week by week.
Every 7 days: universe = 60+ days of history and $5M+ average daily volume over 30 days; rank by the close-to-close return of the last 28 days;
long the top fifth, short the bottom fifth, equal weight, 0.5 of capital per side, held 7 days as bought (prices drift, no daily rebalancing).
A coin that stops trading during the week exits at its last close. Funding: the sum of the real rates paid during the week (longs pay positive rates).
Cost: 0.075% per side on each change of weight. Also: entry one day late, extreme weeks capped, the biggest winners removed, funding sign check.
    python research/momentum_verify.py <folder of <COIN>.npz>  -> research/momentum_verify.txt"""
import sys
from pathlib import Path
import numpy as np, pandas as pd

SIDE = .00075


def frames(folder):
    C, V, F = {}, {}, {}
    for f in sorted(Path(folder).glob("*.npz")):
        if f.stem in ("BTCDOMUSDT", "USDCUSDT"): continue
        z = np.load(f); k = z["k"]
        if len(k) < 500: continue
        d = pd.DataFrame(k[:, 1:6], index=pd.to_datetime(k[:, 0], unit="ms"), columns=list("ohlcv")).sort_index()
        d = d[~d.index.duplicated()]
        C[f.stem] = d.c.resample("1D").last(); V[f.stem] = d.v.resample("1D").sum(min_count=1)
        fu = z["f"]
        if len(fu): F[f.stem] = pd.Series(fu[:, 1], index=pd.to_datetime(fu[:, 0], unit="ms")).resample("1D").sum()
    return pd.DataFrame(C), pd.DataFrame(V), pd.DataFrame(F).reindex(columns=list(C)).fillna(0)


def backtest(C, V, F, delay=0, cap=None, drop_top=0, fund_sign=1, K=28, frac=.2, floor=5e6):
    age = C.notna().cumsum(); v30 = V.rolling(30, min_periods=20).mean(); mom = C / C.shift(K) - 1
    dates = C.index[60::7]; rows = []; w_old = pd.Series(dtype=float); picks = []
    for i, t in enumerate(dates[:-1]):
        u = (age.loc[t] >= 60) & (v30.loc[t] >= floor) & C.loc[t].notna() & mom.loc[t].notna()
        s = mom.loc[t][u]
        if len(s) < 20: continue
        lo, hi = s.quantile(frac), s.quantile(1 - frac); top, bot = s[s >= hi].index, s[s <= lo].index
        a = C.index.get_loc(t) + delay; b = min(a + 7, len(C.index) - 1)
        if a >= len(C.index) - 1: break
        seg = C.iloc[a:b + 1]
        last = seg.ffill().iloc[-1]; r = last / seg.iloc[0] - 1                        # bought at the entry close, out at the last close in the week
        if cap: r = r.clip(-cap, cap)
        fd = F.iloc[a + 1:b + 1].sum() * fund_sign
        w = pd.concat([pd.Series(.5 / len(top), index=top), pd.Series(-.5 / len(bot), index=bot)])
        turn = w.sub(w_old, fill_value=0).abs().sum(); w_old = w
        L = r[top] - fd[top]; S = -(r[bot]) + fd[bot]
        rows.append({"t": C.index[a], "long": L.mean(), "short": S.mean(), "ret": .5 * L.mean() + .5 * S.mean() - turn * SIDE, "turn": turn, "n": len(top), "contrib": pd.concat([.5 * L / len(top), .5 * S / len(bot)])})
        picks.append((C.index[a], list(top[:5]), list(bot[:5])))
    D = pd.DataFrame(rows).set_index("t")
    if drop_top:
        allc = pd.concat([c.rename(i) for i, c in zip(D.index, D.contrib)], axis=1).stack().dropna()   # coin-week contributions
        hi, lo = allc.quantile(1 - drop_top), allc.quantile(drop_top)   # both tails, so the test is fair to either side
        D["ret"] = D.ret - D.contrib.apply(lambda c: c[(c > hi) | (c < lo)].sum())
    return D, picks


def summ(r):
    eq = (1 + r).cumprod(); yrs = len(r) / 52
    return f"{len(r)} weeks | total {eq.iloc[-1] * 100 - 100:+.0f}% | per year {(eq.iloc[-1] ** (1 / yrs) - 1) * 100:+.1f}% (compounded) | average week {r.mean() * 100:+.2f}% | weeks up {(r > 0).mean() * 100:.0f}% | worst drop {((eq / eq.cummax()) - 1).min() * 100:.1f}% | t {r.mean() / r.std() * len(r) ** .5:+.2f}"


if __name__ == "__main__":
    C, V, F = frames(sys.argv[1]); L = [f"{C.shape[1]} coins, {C.index[0].date()} to {C.index[-1].date()}"]
    D, picks = backtest(C, V, F)
    L += ["", "BASE (28 days, top/bottom fifth, weekly, $5M+): " + summ(D.ret), "  long side alone (winners): " + summ(D.long * .5), "  short side alone (losers): " + summ(D.short * .5)]
    L.append("  by year: " + "  ".join(f"{y}: {((1 + g).prod() - 1) * 100:+.0f}%" for y, g in D.ret.groupby(D.index.year)))
    L.append("  average turnover per week: " + f"{D.turn.mean():.2f} of capital (cost {D.turn.mean() * SIDE * 52 * 100:.1f}% a year)")
    L.append("\nMonth by month (%):"); M = D.ret.groupby(D.index.to_period("M")).apply(lambda g: ((1 + g).prod() - 1) * 100)
    L.append(M.round(1).to_frame("ret").T.to_string()); L.append(f"months up: {(M > 0).sum()} of {len(M)}")
    for lab, kw in (("entry 1 day late", {"delay": 1}), ("entry 2 days late", {"delay": 2}), ("each coin's week capped at +-50%", {"cap": .5}),
                    ("best and worst 1% of coin-weeks removed", {"drop_top": .01}), ("funding sign flipped (should be worse if funding helped)", {"fund_sign": -1}),
                    ("no funding at all", {"fund_sign": 0}), ("$20M+ volume", {"floor": 2e7}), ("lookback 14 days", {"K": 14})):
        d, _ = backtest(C, V, F, **kw); L.append(f"\n{lab}: " + summ(d.ret)); L.append("  by year: " + "  ".join(f"{y}: {((1 + g).prod() - 1) * 100:+.0f}%" for y, g in d.ret.groupby(d.index.year)))
    L.append("\nSample picks (first 5 of each side):")
    for t, a, b in picks[::26]: L.append(f"  {t.date()}  long {', '.join(a)}  |  short {', '.join(b)}")
    Path(__file__).with_name("momentum_verify.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))
