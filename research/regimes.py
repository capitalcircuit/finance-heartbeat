"""Do the stock signals work better in some markets? Every signal of the Scorecard that is about single S&P 500 stocks, split by the market on the day it became public:
S&P 500 above / below its 200-day average, VIX under / over 20, 3-month Treasury bills under / over 2%. Also: insiders AND members of Congress buying the same stock.

Measured like bot/flow.py: bought at the first close after the signal is public, held 21 trading days, minus the average S&P 500 stock over the same days (so a market that rises or
falls doesn't decide the result). One case per stock per 21 trading days. t = average by month / its standard error, because cases in one month move together.
Survivorship: today's S&P 500 members, but both sides of the comparison have it.

Usage: python research/regimes.py prices.pkl form345_dir data/congress_history.json px_market.pkl   -> bot/evidence_regimes.json
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backtest_insiders import read_quarter  # noqa: E402
from backtest_signals import load  # noqa: E402

H = 21


def main(prices, d345, cong, mk):
    C, _, spy, _ = load(prices)
    idx = C.index = C.index.tz_localize(None).normalize()
    spy.index = idx
    v, N, col = C.values, len(C), {c: k for k, c in enumerate(C.columns)}
    M = pickle.load(open(mk, "rb"))["Close"]
    M.index = pd.to_datetime(M.index).tz_localize(None).normalize()
    vix, bill = (M[c].dropna().groupby(level=0).last().reindex(idx, method="ffill").values for c in ("^VIX", "^IRX"))
    m200 = spy.rolling(200).mean()
    REG = {"up": (spy > m200).values, "down": (spy <= m200).values & m200.notna().values, "calm": vix < 20, "vol": vix >= 20, "low": bill < 2, "high": bill >= 2}

    def fwd(h):
        f = np.full(v.shape, np.nan)
        f[:-h] = v[h:] / v[:-h] - 1
        return f - np.nanmean(f, axis=1, keepdims=True)
    F = {h: fwd(h) for h in (21, 63)}
    after = lambda d: idx.searchsorted(pd.to_datetime(d), side="right")
    first = lambda on: np.vstack([np.zeros((1, on.shape[1]), bool), on[1:] & ~on[:-1]])

    def keep(ev, h=H):
        out, seen = [], {}
        for i, k in sorted(set(ev)):
            if 201 <= i < N - h and not np.isnan(F[h][i, k]) and i - seen.get(k, -999) >= h:
                out.append((i, k)); seen[k] = i
        return out

    def stat(K, on=None, h=H):
        K = [(i, k) for i, k in K if on is None or on[i - 1]]   # the market on the day before the purchase: known when buying
        if len(K) < 30:
            return {"n": len(K)}
        x = pd.Series([F[h][i, k] * 100 for i, k in K]); mo = x.groupby([idx[i].to_period("M") for i, _ in K]).mean()
        return {"n": len(K), "ex": round(float(x.mean()), 2), "beat": round(float((x > 0).mean()) * 100), "t": round(float(mo.mean() / mo.std() * len(mo) ** .5), 1), "mo": len(mo)}

    d = C.diff()

    def rsi(n):
        u, w = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(), (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
        return 100 - 100 / (1 + u / w.replace(0, np.nan))
    E = {"oversold": [(i + 1, k) for i, k in zip(*np.where(first((C / C.shift(21) - 1 <= -.15).values)))], "rsi": [(i + 1, k) for i, k in zip(*np.where(first((rsi(14) < 30).values)))]}
    m50, m2 = C.rolling(50).mean(), C.rolling(200).mean()
    E["setups"] = [(i + 1, k) for i, k in zip(*np.where(first(((m50 > m2) & m2.notna()).values) | first((C >= C.rolling(252, min_periods=240).max()).values)))]
    R = pd.concat([read_quarter(p) for p in sorted(Path(d345).glob("*_form345.zip"))], ignore_index=True)
    R["sym"] = R.ISSUERTRADINGSYMBOL.str.upper().str.strip().str.replace(".", "-", regex=False)
    R = R[R.sym.isin(col)].copy()
    R["val"] = pd.to_numeric(R.TRANS_SHARES, errors="coerce") * pd.to_numeric(R.TRANS_PRICEPERSHARE, errors="coerce")
    R["fd"] = pd.to_datetime(R.FILING_DATE, format="mixed", errors="coerce")
    R = R[(R.val > 0) & R.fd.notna()]
    E["insider"] = list(zip(after(R.fd), [col[t] for t in R.sym]))
    cl = []
    for t, g in R.groupby("sym"):
        for fd in g.fd.unique():
            if g[(g.fd <= fd) & (g.fd > fd - pd.Timedelta(days=14))].RPTOWNERCIK.nunique() >= 2:
                cl.append((int(after([fd])[0]), col[t]))
    E["cluster"] = cl
    T = pd.DataFrame(json.load(open(cong)))
    T["t"], T["fd"] = T.ticker.str.replace(".", "-", regex=False), pd.to_datetime(T.filed)
    T = T[T.t.isin(col)]
    B, S = T[T.type == "BUY"], T[T.type == "SELL"]
    E["congress"] = list(zip(after(B.fd), [col[t] for t in B.t]))
    out = {"from": str(idx[201].date()), "to": str(idx[N - H - 1].date()), "rows": {}}
    for k, ev in E.items():
        K = keep(ev)
        out["rows"][k] = {"all": stat(K), **{r: stat(K, on) for r, on in REG.items()}, "from": str(idx[K[0][0]].date())}
        print(f"{k:10}", out["rows"][k]["from"], {a: (b.get("ex"), b.get("t"), b["n"]) for a, b in out["rows"][k].items() if a != "from"})

    # agreement: an insider purchase and buys by members of Congress, both public within `win` days of each other; a case starts on the day the second one is public
    R2 = R[R.fd >= T.fd.min()]
    print("\nInsiders + Congress buying the same stock, from", T.fd.min().date())
    tog = {}
    for win in (30, 90):
        for need in (1, 2):
            ev, base = [], []
            for t in sorted(set(R2.sym) & set(B.t)):
                I, G, X = sorted(R2[R2.sym == t].fd.unique()), B[B.t == t], S[S.t == t]
                for day in sorted(set(I) | set(G.fd.unique())):
                    lo = day - pd.Timedelta(days=win); g = G[(G.fd > lo) & (G.fd <= day)]; s = X[(X.fd > lo) & (X.fd <= day)]
                    if any(lo < i <= day for i in I) and g.politician.nunique() >= need and g.politician.nunique() > s.politician.nunique():
                        ev.append((int(after([day])[0]), col[t]))
            for h in (21, 63):
                tog[f"{win}d/{need}+/{h}"] = r = stat(keep(ev, h), None, h); print(f"  within {win} days, {need}+ members net buying, held {h} days:", r)
    for h in (21, 63):
        print("  either alone, same period:", h, "insiders", stat(keep(list(zip(after(R2.fd), [col[t] for t in R2.sym])), h), None, h), "Congress", stat(keep(E["congress"], h), None, h))
    out["together"] = tog
    json.dump(out, open(Path(__file__).resolve().parents[1] / "bot" / "evidence_regimes.json", "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:5])
