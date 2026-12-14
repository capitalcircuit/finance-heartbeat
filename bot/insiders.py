"""Insider trades from SEC EDGAR Form 4 filings (official, free)."""
import json
import os
import re
import time
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .util import http

FEED = ("https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=4&company=&dateb="
        "&owner=include&start={start}&count=100&output=atom")
ATOM = {"a": "http://www.w3.org/2005/Atom"}
# SEC asks automated clients to identify themselves. Set SEC_USER_AGENT to "Name email@domain".
UA = os.environ.get("SEC_USER_AGENT") or "FinanceHeartbeat/1.0 research-bot"
CODES = {"P": "BUY", "S": "SELL"}


def _get(url):
    time.sleep(0.12)  # stay well under SEC's 10 requests/second limit
    return http(url, {"User-Agent": UA, "Accept-Encoding": "gzip"}, timeout=30).decode("utf-8", "replace")


def _num(s):
    try:
        return float(str(s).replace(",", ""))
    except (TypeError, ValueError):
        return 0.0


def recent_filings(max_filings):
    """Newest Form 4 filings: list of (accession, txt_url, filed_at)."""
    out, seen = [], set()
    for start in (0, 100, 200):
        root = ET.fromstring(_get(FEED.format(start=start)))
        for e in root.findall("a:entry", ATOM):
            m = re.search(r"accession-number=([\d-]+)", e.findtext("a:id", "", ATOM))
            link = e.find("a:link", ATOM)
            if not m or link is None or m.group(1) in seen:
                continue
            acc = m.group(1)
            seen.add(acc)
            folder = link.get("href").rsplit("/", 1)[0]
            out.append((acc, f"{folder}/{acc}.txt", e.findtext("a:updated", "", ATOM)))
            if len(out) >= max_filings:
                return out
    return out


def parse_form4(text, acc, url):
    m = re.search(r"<XML>(.*?)</XML>", text, re.S | re.I)
    if not m:
        return []
    root = ET.fromstring(m.group(1).strip())
    g = lambda el, p: (el.findtext(p) or "").strip()
    if g(root, "documentType") not in ("4", "4/A"):
        return []
    ticker = g(root, "issuer/issuerTradingSymbol").upper()
    if ticker in ("N/A", "NA", "NONE", "-", "--"):  # private / non-traded issuers
        return []
    issuer = g(root, "issuer/issuerName")
    plan = g(root, "aff10b5One").lower() in ("1", "true")

    owners, roles = [], set()
    for ro in root.findall("reportingOwner"):
        owners.append(g(ro, "reportingOwnerId/rptOwnerName").title())
        rel = ro.find("reportingOwnerRelationship")
        if rel is None:
            continue
        yes = lambda t: g(rel, t).lower() in ("1", "true")
        if yes("isOfficer"):
            roles.add(g(rel, "officerTitle") or "Officer")
        if yes("isDirector"):
            roles.add("Director")
        if yes("isTenPercentOwner"):
            roles.add("10% Owner")
        if yes("isOther"):
            roles.add(g(rel, "otherText") or "Other")

    agg = {}
    for t in root.findall("nonDerivativeTable/nonDerivativeTransaction"):
        kind = CODES.get(g(t, "transactionCoding/transactionCode"))
        if not kind:
            continue
        sh = _num(g(t, "transactionAmounts/transactionShares/value"))
        px = _num(g(t, "transactionAmounts/transactionPricePerShare/value"))
        a = agg.setdefault(kind, {"shares": 0.0, "value": 0.0, "date": "", "after": 0.0})
        a["shares"] += sh
        a["value"] += sh * px
        a["date"] = max(a["date"], g(t, "transactionDate/value")[:10])
        a["after"] = _num(g(t, "postTransactionAmounts/sharesOwnedFollowingTransaction/value")) or a["after"]

    events = []
    for kind, a in agg.items():
        if a["shares"] <= 0 or a["value"] <= 0:
            continue
        before = a["after"] - a["shares"] if kind == "BUY" else a["after"] + a["shares"]
        events.append({
            "accession": acc, "url": url.replace(".txt", "-index.htm"),
            "ticker": ticker or "?", "issuer": issuer, "owner": " & ".join(owners)[:80],
            "roles": ", ".join(sorted(roles)) or "Insider", "type": kind,
            "shares": round(a["shares"]), "value": round(a["value"]),
            "avg_price": round(a["value"] / a["shares"], 2), "date": a["date"],
            "stake_change_pct": round(100 * a["shares"] / before, 1) if before > 0 else None,
            "planned_10b5_1": plan, "amended": g(root, "documentType") == "4/A",
            "filed": f"{f[1]}-{f[2]}-{f[3]}" if (f := re.search(r"FILED AS OF DATE:\s*(\d{4})(\d\d)(\d\d)", text)) else "",
            "ts": f"{t[1]}:{t[2]}" if (t := re.search(r"<ACCEPTANCE-DATETIME>\d{8}(\d\d)(\d\d)", text)) else "",
        })
    return events


# ---------------- the one-year log (docs/insiders.json, published on the `live` branch; it is also the bot's own memory) ----------------
COLS = ["ty", "t", "n", "o", "r", "v", "px", "sh", "st", "pl", "d", "f", "a", "am", "ts"]   # type, ticker, issuer, owner, roles, value, price, shares, stake %, 10b5-1 plan, traded, filed, accession,
# am = 1 when the figures come from a corrected report (Form 4/A) or a correction left them unchanged, ts = time the SEC accepted it (ET; "" when only the day is known)
KEEP_DAYS, MIN_BUY, MIN_SELL = 366, 25_000, 2_000_000
INDEX = "https://www.sec.gov/Archives/edgar/daily-index/{y}/QTR{q}/"


def row(e):
    return [e["type"][0], e["ticker"].replace(".", "-").replace("/", "-"), e["issuer"], e["owner"], e["roles"], e["value"], e["avg_price"], e["shares"], e["stake_change_pct"],
            int(e["planned_10b5_1"]), e["date"], e.get("filed") or "", f"{int(m[1])}/{e['accession']}" if (m := re.search(r"edgar/data/(\d+)/", e["url"])) else e["accession"],
            int(bool(e.get("amended"))), e.get("ts") or ""]


def load_log(path):
    J = json.loads(path.read_text()) if path.exists() else {}
    if J.get("cols") == COLS[:13]:   # the file from before 2026-12-14 had no amended flag and no time: both come from the SEC's own lists (bot/form4_seed.json)
        seed = json.loads(Path(__file__).with_name("form4_seed.json").read_text())
        fixed, ts = set(seed["am"]), seed["ts"]
        for r in J["rows"]:
            r[11] = r[11] or seed["f"].get(r[12].split("/")[-1], "")
        old = [r + [int(a in fixed), f"{ts[a][:2]}:{ts[a][2:]}" if a in ts else ""] for r in J["rows"] for a in [r[12].split("/")[-1]]]
        J = {**J, "cols": COLS, "days": [], "rows": [r for r in old if not r[13]]}   # no days done: the last two weeks are read again for corrections, which the old version skipped
        for r in sorted((r for r in old if r[13]), key=lambda r: r[11]):
            correct(J["rows"], r)
            J["rows"].append(r)
        print(f"  insiders: {len(fixed)} corrected reports marked, {len(old) - len(J['rows'])} originals they replace removed")
    return J if J.get("cols") == COLS else {"cols": COLS, "days": [], "rows": []}


def correct(rows, r):
    """A corrected report (4/A) repeats a trade we already list: drop the old version, keep its first filing date. Same person, stock, day and side, and
    shares or value of a similar size; otherwise the correction added a trade that was missing, and both stay."""
    near = lambda a, b: a and b and .5 <= a / b <= 2
    for x in rows:
        if x is not r and x[0] == r[0] and x[1] == r[1] and x[3] == r[3] and x[10] == r[10] and x[12] != r[12] and (near(x[7], r[7]) or near(x[5], r[5])):
            rows.remove(x)
            if x[11] and x[11] <= (r[11] or x[11]):
                r[11], r[14] = x[11], x[14]
            return True
    return False


def add_rows(J, events, today=None):
    """Add events, skipping ones we have and the same purchase reported by two related owners (a fund and its manager). Newest first, one year."""
    today = today or datetime.now(timezone.utc).date()
    have, accs = {}, {(r[0], r[12].split("/")[-1]) for r in J["rows"]}
    for r in J["rows"]:
        have.setdefault((r[0], r[1], r[10], r[7]), []).append(r)
    for e in events:
        r = row(e)
        if r[5] < (MIN_BUY if r[0] == "B" else MIN_SELL) or not re.fullmatch(r"[A-Z][A-Z0-9\-]{0,9}", r[1]) or not r[10] or (r[0], e["accession"]) in accs:
            continue
        if r[5] > 5e10 or (r[6] > 20_000 and r[1] != "BRK-A"):
            continue   # typing errors in the price (the total entered as the price per share)
        if r[13]:
            same = next((x for x in J["rows"] if x[0] == r[0] and x[1] == r[1] and x[3] == r[3] and x[10] == r[10] and x[7] == r[7] and x[5] == r[5]), None)
            if same:   # the correction changed something else: the figures stand
                same[13] = 1
                continue
            if correct(J["rows"], r):
                J["rows"].append(r); accs.add((r[0], e["accession"]))
                have.setdefault((r[0], r[1], r[10], r[7]), []).append(r)
                continue
        twin = have.setdefault((r[0], r[1], r[10], r[7]), [])
        if any(x[3] == r[3] or ((not is_person(x[4]) or not is_person(r[4])) and abs(x[6] - r[6]) < .02) for x in twin):
            continue
        if r[11] and not (0 <= (date.fromisoformat(r[11]) - date.fromisoformat(r[10])).days <= 400):
            continue   # typing errors in the trade date
        twin.append(r); accs.add((r[0], e["accession"])); J["rows"].append(r)
    cut = (today - timedelta(days=KEEP_DAYS)).isoformat()
    J["rows"] = sorted((r for r in J["rows"] if (r[11] or r[10]) >= cut), key=lambda r: (r[11] or r[10], r[5]), reverse=True)


def is_person(roles):
    """Officer or director, as opposed to a fund that only owns more than 10%."""
    return any(x.strip() not in ("10% Owner", "Insider", "Other", "") for x in roles.split(","))


def parties(owners):
    """How many separate buyers: filings that share a name (a fund family reporting in different combinations) are one."""
    groups = []
    for o in owners:
        names = {x.strip().lower() for x in o.split(" & ") if len(x.strip()) > 3}
        hit = [g for g in groups if g & names]
        groups = [g for g in groups if not g & names] + [set().union(names, *hit)]
    return len(groups)


def find_clusters(rows, days, today=None):
    """Stocks that 2+ officers or directors bought within the last `days`. Joint filings count once."""
    cut = ((today or datetime.now(timezone.utc).date()) - timedelta(days=days)).isoformat()
    by = {}
    for r in rows:
        if r[0] == "B" and r[10] >= cut and is_person(r[4]):
            by.setdefault(r[1], []).append(r)
    out = [{"ticker": t, "issuer": rs[0][2], "insiders": parties({r[3] for r in rs}), "total": sum(r[5] for r in rs), "last": max(r[10] for r in rs),
            "who": [[r[3], r[4], r[5], r[10]] for r in sorted(rs, key=lambda r: -r[5])[:6]]} for t, rs in by.items() if parties({r[3] for r in rs}) >= 2]
    return sorted(out, key=lambda c: (-c["insiders"], -c["total"]))


def catch_up(J, seen, budget_s=45, back=12):
    """The live feed shows only the newest few hundred filings, so a busy evening can slip past it. The SEC's daily index lists all of them."""
    start, today, out, n = time.time(), datetime.now(timezone.utc).date(), [], 0
    for k in range(back, 0, -1):
        d = today - timedelta(days=k)
        if d.weekday() > 4 or d.isoformat() in J["days"] or time.time() - start > budget_s:
            continue
        try:
            txt = http(INDEX.format(y=d.year, q=(d.month + 2) // 3) + f"form.{d:%Y%m%d}.idx", {"User-Agent": UA}, timeout=30, retries=1).decode("utf-8", "replace")
        except Exception:
            continue   # a holiday, or not posted yet
        left = {}
        for line in txt.splitlines():
            f = line.split()
            if len(f) > 4 and f[0] in ("4", "4/A"):
                left.setdefault(f[-1].split("/")[-1][:-4], "https://www.sec.gov/Archives/" + f[-1])
        for acc, url in left.items():
            if acc in seen:
                continue
            if time.time() - start > budget_s:
                break
            try:
                out += [{**e, "filed": d.isoformat()} for e in parse_form4(_get(url), acc, url)]
            except Exception as e:
                print(f"  skip {acc}: {e}")
            seen[acc] = 1; n += 1
        else:
            J["days"] = (J["days"] + [d.isoformat()])[-30:]
    if n:
        print(f"  insiders: {n} filings caught up from the daily index")
    return out


def fetch(cfg, state, path):
    """Return (new_buys, big sales of the last 30 days, clusters, filings_checked). clusters: c["fresh"] = someone bought in this run."""
    icfg = cfg["insider"]
    J = load_log(path)
    seen = dict.fromkeys(state.get("seen_accessions", []))
    filings = [f for f in recent_filings(icfg["max_filings_per_run"] * 2) if f[0] not in seen]
    filings = filings[: icfg["max_filings_per_run"]]

    events = []
    for acc, url, at in filings:
        try:
            events += [{**e, "filed": e["filed"] or at[:10]} for e in parse_form4(_get(url), acc, url)]
        except Exception as e:  # one bad filing never stops the run
            print(f"  skip {acc}: {e}")
        seen[acc] = 1
    late = catch_up(J, seen)
    state["seen_accessions"] = list(seen)[-12000:]
    add_rows(J, events + late)
    path.write_text(json.dumps(J, separators=(",", ":")))

    buys = sorted((e for e in events if e["type"] == "BUY" and e["value"] >= icfg["min_buy_usd"]), key=lambda e: -e["value"])
    ago = lambda n: (datetime.now(timezone.utc) - timedelta(days=n)).date().isoformat()
    as_event = lambda r: {"accession": r[12].split("/")[-1], "cik": r[12].split("/")[0], "ticker": r[1], "issuer": r[2], "owner": r[3], "roles": r[4], "type": "BUY" if r[0] == "B" else "SELL",
                          "value": r[5], "avg_price": r[6], "shares": r[7], "stake_change_pct": r[8], "planned_10b5_1": bool(r[9]), "date": r[10], "filed": r[11], "amended": bool(r[13]), "ts": r[14],
                          "url": "https://www.sec.gov/Archives/edgar/data/{}/{}/{}-index.htm".format(r[12].split("/")[0], r[12].split("/")[-1].replace("-", ""), r[12].split("/")[-1])}
    state["buy_log"] = [as_event(r) for r in J["rows"] if r[0] == "B" and r[10] >= ago(30)]
    sells = sorted((as_event(r) for r in J["rows"] if r[0] == "S" and r[10] >= ago(30) and r[5] >= icfg["big_sell_usd"]), key=lambda e: -e["value"])[:40]
    fresh = {e["ticker"].replace(".", "-") for e in buys}
    clusters = [{**c, "fresh": c["ticker"] in fresh} for c in find_clusters(J["rows"], icfg["cluster_days"])]
    return buys, sells, clusters, len(filings)
