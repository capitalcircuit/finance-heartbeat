"""Does insider buying predict a stock's next ~30 days? Backtest on SEC Form 4 bulk data (2012-2026).

Usage: python research/backtest_insiders.py prices.pkl form345_dir [out.json]
  prices.pkl  from research/fetch_prices.py (S&P 500 members, daily bars since 2008)
  form345_dir the SEC "Insider Transactions Data Sets" quarterly zips (YYYYqN_form345.zip)

Event = open-market purchases (Form 4, code P) of a stock's common shares, grouped by stock and FILING date (the day the
public could see it). Entry = the close of the first trading day AFTER the filing date (filings often arrive after the close,
so this never peeks). Outcome = the next 21 trading days, vs the average S&P 500 stock and vs SPY. One event per stock per
21 trading days, so overlapping filings don't count twice. t-stats are clustered by month (events in the same month count as one
observation). Chosen on 2012-2019, judged on 2019-09 onward (out-of-sample).
"""
import json
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backtest_signals import load, tstat  # noqa: E402

H = int(__import__("os").environ.get("BT_H", "21"))
SPLIT = pd.Timestamp("2019-09-18")


def read_quarter(zp):
    z = zipfile.ZipFile(zp)
    rd = lambda n, cols: pd.read_csv(z.open(n), sep="\t", usecols=cols, dtype=str, quoting=3, on_bad_lines="skip")
    sub = rd("SUBMISSION.tsv", ["ACCESSION_NUMBER", "FILING_DATE", "DOCUMENT_TYPE", "ISSUERTRADINGSYMBOL"])
    own = rd("REPORTINGOWNER.tsv", ["ACCESSION_NUMBER", "RPTOWNERCIK", "RPTOWNER_RELATIONSHIP", "RPTOWNER_TITLE"])
    tr = rd("NONDERIV_TRANS.tsv", ["ACCESSION_NUMBER", "TRANS_CODE", "TRANS_SHARES", "TRANS_PRICEPERSHARE",
                                   "TRANS_ACQUIRED_DISP_CD", "SHRS_OWND_FOLWNG_TRANS", "DIRECT_INDIRECT_OWNERSHIP"])
    tr = tr[(tr.TRANS_CODE == "P") & (tr.TRANS_ACQUIRED_DISP_CD == "A")]
    sub = sub[sub.DOCUMENT_TYPE.isin(["4", "4/A"])]
    own = own.drop_duplicates("ACCESSION_NUMBER")  # first reporting owner per filing
    return tr.merge(sub, on="ACCESSION_NUMBER").merge(own, on="ACCESSION_NUMBER", how="left")


def roles(rel, title):
    rel, title = str(rel or ""), str(title or "").lower()
    ceo = bool(re.search(r"\bceo\b|chief executive|president", title))
    cfo = bool(re.search(r"\bcfo\b|chief financial|treasurer", title))
    return ceo, cfo, "Director" in rel, "Officer" in rel, "TenPercentOwner" in rel or "10%" in rel


def main(prices, d345, out=None):
    C, V, spy, sec = load(prices)
    idx = C.index
    raw = pd.concat([read_quarter(p) for p in sorted(Path(d345).glob("*_form345.zip"))], ignore_index=True)
    raw["sym"] = raw.ISSUERTRADINGSYMBOL.str.upper().str.strip().str.replace(".", "-", regex=False)
    raw = raw[raw.sym.isin(C.columns)].copy()
    for c in ("TRANS_SHARES", "TRANS_PRICEPERSHARE", "SHRS_OWND_FOLWNG_TRANS"):
        raw[c] = pd.to_numeric(raw[c], errors="coerce")
    raw["value"] = raw.TRANS_SHARES * raw.TRANS_PRICEPERSHARE
    raw["fdate"] = pd.to_datetime(raw.FILING_DATE, errors="coerce", format="mixed")
    raw = raw.dropna(subset=["fdate", "value"])
    raw = raw[raw.value > 0]
    R = raw.apply(lambda r: roles(r.RPTOWNER_RELATIONSHIP, r.RPTOWNER_TITLE), axis=1, result_type="expand")
    raw[["ceo", "cfo", "dir", "off", "ten"]] = R
    raw["stake"] = raw.TRANS_SHARES / (raw.SHRS_OWND_FOLWNG_TRANS - raw.TRANS_SHARES).where(lambda x: x > 0)
    print(f"Open-market purchases in S&P 500 stocks: {len(raw):,} transactions, {raw.sym.nunique()} stocks, "
          f"{raw.fdate.min().date()} .. {raw.fdate.max().date()}")

    # one row per stock + filing date
    g = raw.groupby(["sym", "fdate"])
    ev = g.agg(value=("value", "sum"), n_ins=("RPTOWNERCIK", "nunique"), ceo=("ceo", "max"), cfo=("cfo", "max"),
               dir=("dir", "max"), off=("off", "max"), ten=("ten", "max"), stake=("stake", "max")).reset_index()
    ev = ev.sort_values(["sym", "fdate"])
    # cluster: distinct insiders buying the same stock within the 14 days up to this filing
    cl = []
    for s, d in ev.groupby("sym"):
        rows = raw[raw.sym == s][["fdate", "RPTOWNERCIK"]]
        for fd in d.fdate:
            w = rows[(rows.fdate <= fd) & (rows.fdate > fd - pd.Timedelta(days=14))]
            cl.append(w.RPTOWNERCIK.nunique())
    ev["cluster"] = cl
    # entry day = first trading day after the filing date; outcome over the next H days
    pos = idx.searchsorted(ev.fdate.values, side="right")
    ev = ev[pos + H < len(idx)].copy()
    ev["i"] = idx.searchsorted(ev.fdate.values, side="right")
    Ca, spya = C.values, spy.values
    col = {s: k for k, s in enumerate(C.columns)}
    avg_fwd = (C.shift(-H) / C - 1).mean(axis=1).values
    r1m = (C / C.shift(21) - 1)
    out_rows = []
    for r in ev.itertuples():
        k, i = col[r.sym], r.i
        p0, p1 = Ca[i, k], Ca[i + H, k]
        if not (p0 > 0 and p1 > 0):
            continue
        f = p1 / p0 - 1
        out_rows.append(dict(sym=r.sym, date=idx[i], fwd=f, exr=f - avg_fwd[i], vs_spy=f - (spya[i + H] / spya[i] - 1),
                             r1m=r1m.iat[i, k], value=r.value, n_ins=r.n_ins, cluster=r.cluster, ceo=r.ceo, cfo=r.cfo,
                             dir=r.dir, off=r.off, ten=r.ten, stake=r.stake))
    E = pd.DataFrame(out_rows).sort_values("date")
    # one event per stock per H trading days (the first one), so overlapping windows don't double count
    keep, last = [], {}
    pos_of = {d: n for n, d in enumerate(idx)}
    for r in E.itertuples():
        p = pos_of[r.date]
        if r.sym not in last or p - last[r.sym] >= H:
            keep.append(r.Index); last[r.sym] = p
    E = E.loc[keep]
    E["month"] = E.date.dt.to_period("M")
    print(f"Events (one per stock per {H} trading days): {len(E):,}\n")

    tests = {
        "any purchase": E.value > 0,
        "$100K+": E.value >= 1e5,
        "$1M+": E.value >= 1e6,
        "CEO or CFO buying": E.ceo | E.cfo,
        "CEO/CFO, $100K+": (E.ceo | E.cfo) & (E.value >= 1e5),
        "director only (no officer)": E.dir & ~E.off & ~E.ten,
        "cluster: 2+ insiders in 14 days": E.cluster >= 2,
        "cluster 3+": E.cluster >= 3,
        "stake +10% or more": E.stake >= 0.10,
        "after a 10%+ 1-month drop": E.r1m <= -0.10,
        "cluster 2+ after a 10% drop": (E.cluster >= 2) & (E.r1m <= -0.10),
        "CEO/CFO $100K+ after a 10% drop": (E.ceo | E.cfo) & (E.value >= 1e5) & (E.r1m <= -0.10),
        "10% owner (funds)": E.ten,
    }
    res = {}
    print(f"{'setup':36} {'n is':>5} {'avg is':>7} {'hit is':>7} {'t is':>6} | {'n oos':>5} {'avg oos':>8} {'hit oos':>8} "
          f"{'t oos':>6} {'vs SPY':>7} {'beat SPY':>9}")
    for k, m in tests.items():
        row = {}
        for part, sel in (("is", E.date < SPLIT), ("oos", E.date >= SPLIT)):
            x = E[m & sel]
            per_m = x.groupby("month").exr.mean()
            row[part] = dict(n=int(len(x)), ex=float(x.exr.mean()) if len(x) else np.nan, hit=float((x.exr > 0).mean()) if len(x) else np.nan,
                             t=tstat(per_m), ex_spy=float(x.vs_spy.mean()) if len(x) else np.nan,
                             hit_spy=float((x.vs_spy > 0).mean()) if len(x) else np.nan, med=float(x.exr.median()) if len(x) else np.nan)
        res[k] = row
        a, b = row["is"], row["oos"]
        print(f"{k:36} {a['n']:5d} {a['ex']*100:+6.2f}% {a['hit']*100:6.1f}% {a['t']:+6.2f} | {b['n']:5d} {b['ex']*100:+7.2f}% "
              f"{b['hit']*100:7.1f}% {b['t']:+6.2f} {b['ex_spy']*100:+6.2f}% {b['hit_spy']*100:8.1f}%")
    print("\n'avg' = average return minus the average S&P 500 stock over the next 21 trading days; 'hit' = share that beat it.")
    if out:
        json.dump({"horizon": H, "split": str(SPLIT.date()), "n_events": int(len(E)), "tests": res}, open(out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
