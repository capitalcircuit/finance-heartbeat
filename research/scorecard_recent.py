"""Recent record of the stock signals on the Signal Scorecard, all measured the same way: buy at the first close after the signal is public, hold 21 trading
days, subtract SPY over the same days; averages over signals from the last 1, 3 and 5 years. One event per stock per 21 trading days. Survivorship: today's
S&P 500 members, which flatters every row, so "any stock, any day" (the same stocks, no signal) is the fair yardstick.

Usage: python research/scorecard_recent.py prices.pkl form345_dir data/congress_history.json contracts.json   -> bot/evidence_recent.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backtest_insiders import read_quarter  # noqa: E402
from backtest_signals import load  # noqa: E402
from bot.contractors import ticker  # noqa: E402

H = 21


def main(prices, d345, cong, contracts):
    C, _, spy, _ = load(prices)
    idx = C.index.tz_localize(None).normalize()
    v, s = C.values, spy.values
    fwd = np.full(v.shape, np.nan)
    fwd[:-H] = (v[H:] / v[:-H] - 1) - (s[H:] / s[:-H] - 1)[:, None]
    col = {c: k for k, c in enumerate(C.columns)}
    last = idx[-H - 1]
    since = {y: last - pd.DateOffset(years=y) for y in (1, 3, 5)}
    out = {}

    def record(name, ev):   # ev: [(row of entry day, column)]
        keep, seen = [], {}
        for i, k in sorted(set(ev)):
            if i < len(idx) - H and not np.isnan(fwd[i, k]) and i - seen.get(k, -99) >= H:
                keep.append((i, k)); seen[k] = i
        x = np.array([fwd[i, k] for i, k in keep]); d = idx[[i for i, _ in keep]]
        out[name] = {}
        for y, a in since.items():
            m = d >= a
            full = idx[0] <= a and len(d) and d.min() <= a + pd.Timedelta(days=120)
            out[name][str(y)] = {"ex": round(float(x[m].mean()) * 100, 2), "beat": round(float((x[m] > 0).mean()) * 100), "n": int(m.sum())} if full and m.sum() >= 30 else None
        print(f"{name:12}", out[name])
    after = lambda dates: idx.searchsorted(pd.to_datetime(dates), side="right")

    r21 = C / C.shift(21) - 1
    on = (r21 <= -.15).values
    record("oversold", [(i + 1, k) for i, k in zip(*np.where(on & ~np.vstack([on[:1], on[:-1]])))])
    d = C.diff(); up, dn = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean(), (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    on = ((100 - 100 / (1 + up / dn)) < 30).to_numpy(copy=True); on[:60] = False
    record("rsi", [(i + 1, k) for i, k in zip(*np.where(on & ~np.vstack([on[:1], on[:-1]])))])

    R = pd.concat([read_quarter(p) for p in sorted(Path(d345).glob("*_form345.zip"))], ignore_index=True)
    R["sym"] = R.ISSUERTRADINGSYMBOL.str.upper().str.strip().str.replace(".", "-", regex=False)
    R = R[R.sym.isin(col)].copy()
    R["val"] = pd.to_numeric(R.TRANS_SHARES, errors="coerce") * pd.to_numeric(R.TRANS_PRICEPERSHARE, errors="coerce")
    R["fd"] = pd.to_datetime(R.FILING_DATE, format="mixed", errors="coerce")
    R = R[(R.val > 0) & R.fd.notna()]
    record("insider", [(i, col[t]) for i, t in zip(after(R.fd), R.sym)])
    ev = []
    for t, g in R.groupby("sym"):
        for fd in g.fd.unique():
            if g[(g.fd <= fd) & (g.fd > fd - pd.Timedelta(days=14))].RPTOWNERCIK.nunique() >= 2:
                ev.append((int(after([fd])[0]), col[t]))
    record("cluster", ev)

    T = pd.DataFrame(json.load(open(cong)))
    T["t"] = T.ticker.str.replace(".", "-", regex=False)
    T = T[(T.type == "BUY") & T.t.isin(col)]
    record("congress", [(i, col[t]) for i, t in zip(after(T.filed), T.t)])
    G = [(d, ticker(n, d)) for d, n, a, m, *_ in json.load(open(contracts)) if m in ("0", "", None) and d >= "2021"]
    G = [(d, t) for d, t in G if t in col]
    record("contracts", [(i, col[t]) for i, t in zip(after([d for d, _ in G]), [t for _, t in G])])
    out["_any"] = {}
    for y, a in since.items():
        x = fwd[(idx >= a)]
        out["_any"][str(y)] = {"ex": round(float(np.nanmean(x)) * 100, 2), "beat": round(float((x[~np.isnan(x)] > 0).mean()) * 100), "n": int((~np.isnan(x)).sum())}
    print("any stock   ", out["_any"])
    json.dump({"to": str(last.date()), "rows": out}, open(Path(__file__).resolve().parents[1] / "bot" / "evidence_recent.json", "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:5])
