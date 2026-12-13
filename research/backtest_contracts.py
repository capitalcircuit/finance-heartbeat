"""Do stocks beat the market after their company wins a big U.S. government contract? And did owning the top contractors pay?

Usage: python research/backtest_contracts.py contracts.json scan.json prices.pkl   (contracts.json from fetch_contracts.py; prices.pkl is a cache)

Event = one company, one day: all new contracts (modification 0) signed that day, added up. Entry: first close AFTER the signing day (the Defense
Department announces awards of $7.5M+ the same afternoon). Held 5 / 21 / 63 trading days. Compared with SPY and with ITA (aerospace and defense ETF,
for defense names). t-stats: events averaged per month, divided by sqrt(holding months) when windows overlap. "Share of company value" uses today's
share count times the price then (split-adjusted), so it is rough. Only companies still listed today: bought-out contractors are missing.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bot.contractors import ticker  # noqa: E402

DEF = "LMT BA RTX GD NOC HII LHX LDOS SAIC BAH CACI KBR VVX AMTM PSN BWXT OSK TXT KTOS AVAV PLTR MRCY".split()


def main(contracts, scan, cache):
    R = pd.DataFrame(json.load(open(contracts)), columns=["d", "name", "amt", "mod", "id", "ag"])
    R["t"] = [ticker(n, d) for n, d in zip(R.name, R.d)]
    print(f"{len(R)} contract actions of $25M+, {R.amt.sum() / 1e12:.2f}T; matched to listed companies: {R.t.notna().sum()} ({R[R.t.notna()].amt.sum() / R.amt.sum():.0%} of dollars), {R.t.nunique()} stocks")
    R = R[R.t.notna()]
    if not Path(cache).exists():
        import yfinance as yf
        p = yf.download(sorted(set(R.t)) + ["SPY", "ITA", "XAR", "PPA", "RSP"], start="2009-09-01", auto_adjust=False, progress=False)
        p.to_pickle(cache)
    P = pd.read_pickle(cache)
    A, C = P["Adj Close"].dropna(how="all"), P["Close"].dropna(how="all")
    A = A[A.SPY.notna()].dropna(axis=1, how="all")
    R = R[R.t.isin(A.columns)].copy()
    C, idx = C.reindex(A.index), A.index.tz_localize(None).normalize()
    J = json.load(open(scan)); q = {r[J["cols"].index("s")]: r for r in J["rows"]}
    sh = {t: q[t][J["cols"].index("cap")] / q[t][J["cols"].index("p")] for t in set(R.t) if t in q and q[t][J["cols"].index("cap")]}
    col = {c: k for k, c in enumerate(A.columns)}
    v, spy, ita = A.values, A.SPY.values, A.ITA.values

    def events(X):
        E = X.groupby(["t", "d"], as_index=False).amt.sum()
        E = E[E.t.isin(col)]
        E["i"] = idx.searchsorted(pd.to_datetime(E.d), side="right")
        E = E[(E.i > 1) & (E.i < len(idx))].copy()
        k = E.t.map(col).values
        c0 = np.array([C[t].values[i - 2] if i >= 2 else np.nan for t, i in zip(E.t, E.i)])
        E["w"] = E.amt / (c0 * E.t.map(sh).values)
        E["jump"] = v[E.i, k] / v[E.i - 2, k] - spy[E.i] / spy[E.i - 2]   # close before the signing day to the entry
        for H in (5, 21, 63):
            j = np.minimum(E.i.values + H, len(idx) - 1); ok = E.i.values + H < len(idx)
            E[f"r{H}"] = np.where(ok, v[j, k] / v[E.i, k] - 1, np.nan)
            E[f"s{H}"] = np.where(ok, spy[j] / spy[E.i] - 1, np.nan)
            E[f"a{H}"] = np.where(ok & E.t.isin(DEF).values, ita[j] / ita[E.i] - 1, np.nan)
        return E

    new = events(R[R["mod"].isin(["0", None, ""])]); every = events(R)
    print(f"new-contract events: {len(new)}, {new.t.nunique()} stocks, {new.d.min()} .. {new.d.max()}\n")
    print(f"{'':44}{'hold':>4} {'n':>5} {'avg':>7} {'SPY':>7} {'vs SPY':>7} {'beat':>5} {'t':>5} | {'vs ITA':>7} {'t':>5} | vs SPY: to 2017, 2018+ | 2 days around signing")
    for nm, g in (("New contracts, $25M+", new), ("New contracts, $100M+", new[new.amt >= 1e8]), ("New contracts, $500M+", new[new.amt >= 5e8]), ("New contracts, $1B+", new[new.amt >= 1e9]),
                  ("Worth 1%+ of the company", new[new.w >= .01]), ("Worth 5%+ of the company", new[new.w >= .05]), ("Any action (incl. changes), $500M+", every[every.amt >= 5e8]),
                  ("Defense companies, $100M+", new[(new.amt >= 1e8) & new.t.isin(DEF)]), ("Small companies (<$10B now), $25M+", new[new.t.map(lambda t: sh.get(t, 1e99) * C[t].dropna().iloc[-1] < 1e10)])):
        for H in (5, 21, 63):
            x = g.dropna(subset=[f"r{H}"]); e = x[f"r{H}"] - x[f"s{H}"]; m = e.groupby(x.d.str[:7]).mean(); f = np.sqrt(max(1, H / 21))
            y = x.dropna(subset=[f"a{H}"]); ea = y[f"r{H}"] - y[f"a{H}"]; ma = ea.groupby(y.d.str[:7]).mean()
            t = lambda z: z.mean() / z.std() * np.sqrt(len(z)) / f if len(z) > 5 else np.nan
            print(f"{nm if H == 5 else '':44}{H:>4} {len(x):>5} {x[f'r{H}'].mean():>7.2%} {x[f's{H}'].mean():>7.2%} {e.mean():>+7.2%} {(e > 0).mean():>5.0%} {t(m):>5.1f} | {ea.mean():>+7.2%} {t(ma):>5.1f} | "
                  f"{e[x.d < '2018'].mean():>+6.2%} {e[x.d >= '2018'].mean():>+6.2%}" + (f" | {x.jump.mean():+.2%}" if H == 5 else ""))
    # --- yearly portfolios: formed on the first session of January from the fiscal year that ended in September (defense data arrive 90 days late)
    print("\nPortfolios, equal weight, rebalanced each January, dividends included, no costs")
    R["fy"] = pd.to_datetime(R.d).dt.year + (pd.to_datetime(R.d).dt.month >= 10)
    F = R.groupby(["fy", "t"]).amt.sum().unstack(fill_value=0)
    ret = A.pct_change(fill_method=None)
    out = {k: [] for k in ("Top 10 by contract dollars", "Top 20 by contract dollars", "Top 15 by dollars / company value", "Top 15 by growth in dollars")}
    for y in range(2011, 2027):
        a = idx.searchsorted(pd.Timestamp(y, 1, 1)); b = min(idx.searchsorted(pd.Timestamp(y + 1, 1, 1)), len(idx) - 1)
        f = F.loc[y - 1]; f = f[[t for t in f.index if f[t] > 0 and t in A and pd.notna(A[t].values[a])]]
        cap = pd.Series({t: C[t].values[a] * sh.get(t, np.nan) for t in f.index}); w = (f / cap).dropna().sort_values(ascending=False)
        pf = F.loc[y - 2] if y - 2 in F.index else None
        gr = (f / pf.reindex(f.index))[(pf.reindex(f.index) > 2e8)].sort_values(ascending=False) if pf is not None else pd.Series(dtype=float)
        for nm, L in zip(out, (f.sort_values(ascending=False).index[:10], f.sort_values(ascending=False).index[:20], w.index[:15], gr.index[:15])):
            if len(L) >= 8:
                g = (1 + ret[list(L)].iloc[a + 1:b + 1].fillna(0)).cumprod(); out[nm].append(g.mean(axis=1) / g.mean(axis=1).shift(1).fillna(1) - 1)
    S = {k: pd.concat(x) for k, x in out.items() if x}
    base = S["Top 10 by contract dollars"].index
    for k in ("SPY", "RSP", "ITA", "XAR", "PPA"):
        S[k] = ret[k].reindex(base).dropna()
    cagr = lambda s: (1 + s).prod() ** (252 / len(s)) - 1
    print(f"{'':36}{'from':>8} {'a year':>7} {'vol':>6} {'worst':>6} | {'to 2017':>8} {'2018-21':>8} {'2022+':>8}")
    for k, s in S.items():
        c = (1 + s).cumprod(); p = [s[:"2017"], s["2018":"2021"], s["2022":]]
        print(f"{k:36}{s.index[0].strftime('%Y-%m'):>8} {cagr(s):>7.1%} {s.std() * 252 ** .5:>6.1%} {(c / c.cummax() - 1).min():>6.0%} | " + " ".join(f"{cagr(z):>8.1%}" for z in p))
    print("\nTop 10 in the latest year:", ", ".join(f"{t} ${x / 1e9:.1f}B" for t, x in F.iloc[-1 if F.index[-1] == 2026 else -2].sort_values(ascending=False)[:12].items()))
    un = pd.DataFrame(json.load(open(contracts)), columns=["d", "name", "amt", "mod", "id", "ag"]); un = un[[ticker(n, d) is None for n, d in zip(un.name, un.d)]]
    print("Largest unmatched:", ", ".join(un.groupby("name").amt.sum().sort_values(ascending=False).index[:14]))


if __name__ == "__main__":
    main(*sys.argv[1:4])
