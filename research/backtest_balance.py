"""Does a strong balance sheet change what oversold S&P 500 stocks do next?

Usage: python research/backtest_balance.py prices.pkl bal_hist.json [out.json]
  bal_hist.json comes from research/fetch_balance_history.py (SEC XBRL, every value with its FILED date).

Point in time: on each signal day a company's balance sheet is the latest one FILED BEFORE that day (a filing counts from the
next day, so nothing that wasn't public yet is used). Balance-sheet items = latest quarter; cash flow and profit = latest fiscal
year (10-K). Banks/insurers/most REITs have no current assets/liabilities split: they get no current ratio and are reported
as their own group. Events and returns are exactly as in backtest_oversold.py (entry next close, 5/10/21 trading days).
"""
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backtest_signals import load, tstat  # noqa: E402
from backtest_oversold import first_triggers, rule_masks, events, START, HS  # noqa: E402
from bot.fundamentals import CONCEPTS  # noqa: E402

INSTANT = ["cash", "cur_assets", "cur_liab", "assets", "liab", "ltdebt", "equity"]
ANNUAL = ["ocf", "capex", "netinc", "revenue"]


def pit_series(rows, key):
    """Step series: value known from (filed + 1 day), using the newest period end seen so far (better tag wins ties)."""
    rank = {t: i for i, t in enumerate(CONCEPTS[key])}
    use = []
    for tag, end, start, filed, val, form in rows:
        if key in INSTANT:
            if start:
                continue
        else:
            if not start or not (340 <= (date.fromisoformat(end) - date.fromisoformat(start)).days <= 390):
                continue
        use.append((filed, end, -rank.get(tag, 99), val))
    use.sort()
    best, out = None, {}
    for filed, end, r, val in use:
        k = (end, r)
        if best is None or k >= best:
            best = k
            out[date.fromisoformat(filed) + timedelta(days=1)] = (val, end)
    if not out:
        return None, None
    s = pd.DataFrame(out.values(), index=pd.to_datetime(list(out.keys())), columns=["v", "end"])
    s = s[~s.index.duplicated(keep="last")]
    return s.v.astype(float), pd.to_datetime(s.end)


def frames(B, idx, syms):
    """dates x stocks frames for every item, forward-filled from filing dates; values older than 15 months dropped."""
    F = {}
    for key in INSTANT + ANNUAL:
        cols = {}
        for s in syms:
            if s not in B:
                continue
            v, e = pit_series(B[s].get(key, []), key)
            if v is None:
                continue
            u = v.index.union(idx)
            vv = v.reindex(u).ffill().reindex(idx)
            ee = e.reindex(u).ffill().reindex(idx)
            age = (idx.to_series() - ee).dt.days
            cols[s] = vv.where(age <= (550 if key in ANNUAL else 460))
        F[key] = pd.DataFrame(cols).reindex(columns=syms)
    return F


def groups(F):
    """Balance-sheet filters (True/False frames). NaN = unknown, never counted in either side."""
    fin = F["cur_assets"].isna() & F["assets"].notna()
    eq = F["equity"]
    debt = F["ltdebt"]
    liab = F["liab"].fillna(F["assets"] - eq)
    fcf = F["ocf"] - F["capex"].abs().fillna(0)
    cr = F["cur_assets"] / F["cur_liab"]
    de = debt / eq
    netcash = (F["cash"] - debt) / F["assets"]
    G = {}
    nf = ~fin
    def tri(cond, known):
        return cond.where(known & nf)
    G["Positive free cash flow (last fiscal year)"] = tri(fcf > 0, fcf.notna())
    G["Profitable (last fiscal year)"] = tri(F["netinc"] > 0, F["netinc"].notna())
    G["More cash than long-term debt"] = tri(netcash > 0, netcash.notna())
    G["Low debt: debt/equity under 0.5"] = tri((de < 0.5) & (eq > 0), debt.notna() & eq.notna())
    G["Current ratio 1.5+"] = tri(cr >= 1.5, cr.notna())
    G["Liabilities under 50% of assets"] = tri(liab / F["assets"] < 0.5, liab.notna() & F["assets"].notna())
    # combined: strong = all four basics; weak = two or more fail
    basics = [fcf > 0, F["netinc"] > 0, (de < 1) & (eq > 0), cr >= 1.2]
    known = fcf.notna() & F["netinc"].notna() & debt.notna() & eq.notna() & cr.notna()
    passed = sum(b.astype(int) for b in basics)
    G["STRONG (FCF+, profitable, D/E<1, curr. ratio 1.2+)"] = tri(passed == 4, known)
    G["WEAK (fails 2+ of those 4)"] = tri(passed <= 2, known)
    return G, fin


def summarize(f, sp, av, dates):
    E = pd.DataFrame({"date": dates, "f": f, "vs_avg": f - av, "vs_spy": f - sp})
    per_m = E.groupby(E.date.dt.to_period("M")).vs_avg.mean()
    return dict(n=len(E), avg=E.f.mean(), med=E.f.median(), up=(E.f > 0).mean(), beat_spy=(E.vs_spy > 0).mean(),
                vs_avg=E.vs_avg.mean(), t=tstat(per_m), p10=E.f.quantile(0.10))


def main(prices, bal, out=None):
    C, V, spy, sec = load(prices)
    idx, syms = C.index, list(C.columns)
    B = json.load(open(bal))
    F = frames(B, idx, syms)
    G, fin = groups(F)
    masks = rule_masks(C, spy)
    b30 = C / C.rolling(30).mean() - 1
    masks = {"10%+ below 30-day avg": b30 <= -0.10, "down 15%+ in 30 days": masks["down 15%+ in 30 days"],
             "down 25%+ in 30 days": masks["down 25%+ in 30 days"]}
    trig = {k: first_triggers(m) for k, m in masks.items()}
    cov = {k: float(g.loc[idx >= START].notna().mean().mean()) for k, g in G.items()}
    print(f"{len(B)} companies; known share of stock-days per filter: " + ", ".join(f"{k[:22]} {v*100:.0f}%" for k, v in cov.items()))
    res = {}
    hdr = f"{'':66} {'n':>6} {'avg':>7} {'median':>7} {'%up':>5} {'beatSPY':>7} {'vsAvg':>6} {'t':>5} {'worst10%':>8}"
    for H in HS:
        fwd, spy_fwd, avg_fwd = events(C, spy, H)
        win = (idx >= START) & (np.arange(len(idx)) <= len(idx) - 2 - H)
        fv, sv, av = fwd.values, spy_fwd.values, avg_fwd.values
        bd = np.nonzero(win)[0][::5]
        print(f"\n=================== next {H} trading days ===================")
        for rk, tm in list(trig.items()) + [("ALL stocks, any day (sampled weekly)", None)]:
            print(f"\n--- {rk} ---\n{hdr}")
            if tm is None:
                M = np.zeros(C.shape, bool); M[bd, :] = True
            else:
                M = tm.values & win[:, None]
            def row(label, extra):
                ii, kk = np.nonzero(M & extra)
                ok = ~np.isnan(fv[ii, kk]); ii, kk = ii[ok], kk[ok]
                if len(ii) < 30:
                    return
                r = summarize(fv[ii, kk], sv[ii], av[ii], idx[ii])
                res.setdefault(rk, {}).setdefault(label, {})[H] = r
                print(f"{label[:66]:66} {r['n']:6d} {r['avg']*100:+6.2f}% {r['med']*100:+6.2f}% {r['up']*100:4.0f}% "
                      f"{r['beat_spy']*100:6.0f}% {r['vs_avg']*100:+5.2f}% {r['t']:+5.1f} {r['p10']*100:+7.1f}%")
            row("all", np.ones(C.shape, bool))
            row("  banks/insurers/REITs (no current-asset split)", fin.values)
            for k, g in G.items():
                gv = g.values
                row(f"  {k}: YES", gv == 1)
                row(f"  {k}: NO", gv == 0)
    # robustness: first half vs second half of the decade, 21 days, 10%+ below and down 15%+
    print("\n=== Robustness (21 days): 2016-12..2021-06 vs 2021-07..2026 ===")
    fwd, spy_fwd, avg_fwd = events(C, spy, 21)
    fv, sv, av = fwd.values, spy_fwd.values, avg_fwd.values
    win = (idx >= START) & (np.arange(len(idx)) <= len(idx) - 23)
    cut = pd.Timestamp("2021-07-01")
    for rk in ("10%+ below 30-day avg", "down 15%+ in 30 days"):
        for k in ("STRONG (FCF+, profitable, D/E<1, curr. ratio 1.2+)", "WEAK (fails 2+ of those 4)",
                  "Positive free cash flow (last fiscal year)", "Profitable (last fiscal year)",
                  "Current ratio 1.5+", "Liabilities under 50% of assets"):
            for val, lab in ((1, "YES"), (0, "NO")):
                parts = []
                for a, b in ((START, cut), (cut, idx[-1] + pd.Timedelta(days=1))):
                    per = ((idx >= a) & (idx < b))[:, None]
                    ii, kk = np.nonzero(trig[rk].values & win[:, None] & per & (G[k].values == val))
                    ok = ~np.isnan(fv[ii, kk]); ii, kk = ii[ok], kk[ok]
                    if len(ii) < 20:
                        parts.append("   n<20"); continue
                    r = summarize(fv[ii, kk], sv[ii], av[ii], idx[ii])
                    parts.append(f"n {r['n']:5d} avg {r['avg']*100:+5.2f}% vsAvg {r['vs_avg']*100:+5.2f}% worst10 {r['p10']*100:+6.1f}%")
                print(f"{rk[:20]:20} | {k[:40]:40} {lab:3} | " + " | ".join(parts))
    if out:
        json.dump(res, open(out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(*sys.argv[1:4])
