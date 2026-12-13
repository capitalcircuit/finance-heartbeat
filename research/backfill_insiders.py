"""One-time start for docs/insiders.json: a year of Form 4 trades from the SEC's quarterly bulk files plus already parsed daily filings.
Usage: python research/backfill_insiders.py out.json parsed.json state.json YYYYqN_form345.zip ...    (parsed.json = {accession: [events of bot.insiders.parse_form4]})"""
import json
import sys
import zipfile
from datetime import datetime
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bot import insiders  # noqa: E402


def quarter(zp):
    z = zipfile.ZipFile(zp)
    rd = lambda n, cols: pd.read_csv(z.open(n), sep="\t", usecols=lambda c: c in cols, dtype=str, quoting=3, on_bad_lines="skip").fillna("")
    sub = rd("SUBMISSION.tsv", ["ACCESSION_NUMBER", "FILING_DATE", "DOCUMENT_TYPE", "ISSUERCIK", "ISSUERNAME", "ISSUERTRADINGSYMBOL", "AFF10B5ONE"])
    own = rd("REPORTINGOWNER.tsv", ["ACCESSION_NUMBER", "RPTOWNERNAME", "RPTOWNER_RELATIONSHIP", "RPTOWNER_TITLE"])
    tr = rd("NONDERIV_TRANS.tsv", ["ACCESSION_NUMBER", "TRANS_DATE", "TRANS_CODE", "TRANS_SHARES", "TRANS_PRICEPERSHARE", "SHRS_OWND_FOLWNG_TRANS"])
    sub = sub[sub.DOCUMENT_TYPE.isin(["4", "4/A"])].set_index("ACCESSION_NUMBER")
    tr = tr[tr.TRANS_CODE.isin(["P", "S"]) & tr.ACCESSION_NUMBER.isin(sub.index)].copy()
    for c in ("TRANS_SHARES", "TRANS_PRICEPERSHARE", "SHRS_OWND_FOLWNG_TRANS"):
        tr[c] = pd.to_numeric(tr[c], errors="coerce").fillna(0)
    tr["val"] = tr.TRANS_SHARES * tr.TRANS_PRICEPERSHARE
    tr["d"] = pd.to_datetime(tr.TRANS_DATE, format="%d-%b-%Y", errors="coerce")
    people = {a: g for a, g in own[own.ACCESSION_NUMBER.isin(tr.ACCESSION_NUMBER)].groupby("ACCESSION_NUMBER")}
    out = []
    for (acc, code), g in tr.dropna(subset=["d"]).groupby(["ACCESSION_NUMBER", "TRANS_CODE"], sort=False):
        sh, v = g.TRANS_SHARES.sum(), g.val.sum()
        if v < (insiders.MIN_BUY if code == "P" else insiders.MIN_SELL) or sh <= 0:
            continue
        s, roles, names = sub.loc[acc], set(), []
        for o in people[acc].itertuples() if acc in people else []:
            names.append(o.RPTOWNERNAME.title()); rel = o.RPTOWNER_RELATIONSHIP
            if "Officer" in rel: roles.add(o.RPTOWNER_TITLE or "Officer")
            if "Director" in rel: roles.add("Director")
            if "TenPercent" in rel: roles.add("10% Owner")
        after = [x for x in g.SHRS_OWND_FOLWNG_TRANS if x]
        before = (after[-1] - sh if code == "P" else after[-1] + sh) if after else 0
        out.append({"type": insiders.CODES[code], "ticker": s.ISSUERTRADINGSYMBOL.upper().strip() or "?", "issuer": s.ISSUERNAME, "owner": " & ".join(names)[:80], "roles": ", ".join(sorted(roles)) or "Insider",
                    "value": round(v), "avg_price": round(v / sh, 2), "shares": round(sh), "stake_change_pct": round(100 * sh / before, 1) if before > 0 else None,
                    "planned_10b5_1": str(s.get("AFF10B5ONE", "")).lower() in ("1", "true"), "date": g.d.max().date().isoformat(), "filed": datetime.strptime(s.FILING_DATE, "%d-%b-%Y").date().isoformat(),
                    "accession": acc, "url": f"https://www.sec.gov/Archives/edgar/data/{int(s.ISSUERCIK)}/x"})
    return out


if __name__ == "__main__":
    out, parsed, state, *zips = sys.argv[1:]
    J = {"cols": insiders.COLS, "days": [], "rows": []}
    for z in zips:
        E = quarter(z); insiders.add_rows(J, E); print(z, len(E), len(J["rows"]), flush=True)
    P = json.load(open(parsed)); E = [e for L in P.values() for e in L]
    insiders.add_rows(J, E); print("daily filings", len(E), len(J["rows"]))
    L = [{**e, "filed": e.get("filed") or None} for e in json.load(open(state)).get("buy_log", []) if "url" in e]
    insiders.add_rows(J, L); print("bot log", len(L), len(J["rows"]))
    Path(out).write_text(json.dumps(J, separators=(",", ":")))
    print("clusters", [(c["ticker"], c["insiders"], c["total"]) for c in insiders.find_clusters(J["rows"], 14)][:20])
