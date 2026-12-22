"""SEC filings other than Form 4 and 13F, plus the IPO calendar -> docs/filings.json (on the `live` branch; like insiders.json it is also the bot's memory).
  ev  = 8-K company news, 30 days: [filed, ticker, company, [item codes], "cik/accession"]
  own = 13D (activist or intends to influence) and 13G (passive) stakes over 5%, 180 days: [filed, ticker, company, holder, "D"|"G", amended, % of class, shares, "cik/accession"]
  ipo = {priced, upcoming, filed, withdrawn} from Nasdaq's calendar, pend = companies waiting to list (ipos.py)
Lists come from the SEC's full-text search index (has tickers and 8-K item numbers), stakes from each filing's own XML."""
import json
import re
import time
from datetime import date, datetime, timedelta, timezone
from urllib.parse import urlencode

from . import ipos
from .insiders import UA
from .util import http

SEARCH = "https://efts.sec.gov/LATEST/search-index?"
HDR = {"Accept": "application/json, text/plain, */*", "Accept-Language": "en-US,en;q=0.9", "Origin": "https://www.nasdaq.com", "Referer": "https://www.nasdaq.com/"}
EV_DAYS, OWN_DAYS = 30, 180
# 8-K item numbers in plain words (same list in the page)
K8 = { "1.01": "Signed a major agreement", "1.02": "Ended a major agreement", "1.03": "Bankruptcy", "1.05": "Cybersecurity incident", "2.01": "Completed a purchase or sale", "2.02": "Earnings results", "2.03": "Took on new debt", "2.04": "Debt called early", "2.05": "Restructuring or layoffs", "2.06": "Asset write-down", "3.01": "Delisting notice", "3.02": "Sold unregistered shares", "3.03": "Changed shareholder rights",
      "4.01": "Changed auditor", "4.02": "Past financials can't be relied on", "5.01": "Change of control", "5.02": "Executive or director change", "5.03": "Changed bylaws", "5.07": "Shareholder vote results", "5.08": "Shareholder nominations", "7.01": "Investor update", "8.01": "Other news" }


def _search(form, a, b, start, budget):
    """Every filing of one form type between two dates."""
    out, at = [], 0
    while time.time() - start < budget:
        j = json.loads(http(SEARCH + urlencode({"forms": form, "dateRange": "custom", "startdt": a, "enddt": b, "from": at}), {"User-Agent": UA}, timeout=30, retries=2))
        H = j["hits"]["hits"]; out += H; at += len(H)
        if len(H) < 100 or at >= min(j["hits"]["total"]["value"], 9900):
            return out
        time.sleep(.2)
    return out


def _name(s):
    """'Apple Inc.  (AAPL)  (CIK 0000320193)' -> (Apple Inc., AAPL, 320193)"""
    m = re.match(r"(.*?)\s*(?:\(([A-Z0-9 ,.\-]+)\))?\s*\(CIK (\d+)\)\s*$", s)
    return (m[1].strip(), (m[2] or "").split(",")[0].strip(), int(m[3])) if m else (s, "", 0)


def _stake(cik, acc):
    """Issuer, reporting holder with the largest stake, % of class and shares from a 13D/13G filing."""
    x = http(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/primary_doc.xml", {"User-Agent": UA}, timeout=20, retries=2).decode("utf-8", "replace")
    tag = lambda names, t: next((m[1].strip() for n in names for m in [re.search(rf"<(?:\w+:)?{n}>([^<]*)<", t)] if m), "")
    num = lambda s: float(s.replace(",", "")) if re.fullmatch(r"[\d,.]+", s or "") and s.strip(".,") else None
    best = None
    for p in re.findall(r"<(?:\w+:)?(?:reportingPersonInfo|coverPageHeaderReportingPersonDetails)>(.*?)</", x, re.S) and re.split(r"<(?:\w+:)?(?:reportingPersonInfo|coverPageHeaderReportingPersonDetails)>", x)[1:]:
        r = (num(tag(["percentOfClass", "classPercent"], p)), num(tag(["aggregateAmountOwned", "reportingPersonBeneficiallyOwnedAggregateNumberOfShares"], p)), tag(["reportingPersonName"], p))
        if r[0] is not None and (best is None or r[0] > best[0]):
            best = r
    return int(tag(["issuerCIK", "issuerCik"], x) or 0), tag(["issuerName"], x), best


def _clean(s):
    s = re.sub(r"&amp;", "&", s or "")
    return re.sub(r"\s+", " ", s).strip()[:80]


def _ipos():
    out = {"priced": [], "upcoming": [], "filed": [], "withdrawn": []}
    t = date.today().replace(day=1); months = [(t - timedelta(days=1)).strftime("%Y-%m"), t.strftime("%Y-%m"), (t + timedelta(days=32)).strftime("%Y-%m")]
    iso = lambda s: datetime.strptime(s, "%m/%d/%Y").date().isoformat() if re.fullmatch(r"\d+/\d+/\d{4}", s or "") else None
    num = lambda s: float(re.sub(r"[$,]", "", s)) if re.fullmatch(r"\$?[\d,.]+", s or "") else None
    for m in months:
        d = json.loads(http(f"https://api.nasdaq.com/api/ipo/calendar?date={m}", HDR, timeout=8, retries=1)).get("data") or {}
        for k in out:
            b = d.get(k) or {}; b = b.get("upcomingTable") or {} if k == "upcoming" else b
            for r in b.get("rows") or []:
                out[k].append({"s": r.get("proposedTickerSymbol") or "", "n": (r.get("companyName") or "")[:60], "x": (r.get("proposedExchange") or "").replace("NASDAQ", "Nasdaq"), "p": r.get("proposedSharePrice") or "",
                               "q": num(r.get("sharesOffered")), "v": num(r.get("dollarValueOfSharesOffered")), "d": iso(r.get("pricedDate") or r.get("expectedPriceDate") or r.get("withdrawDate") or r.get("filedDate"))})
    for k, L in out.items():
        seen = {(r["n"], r["d"]): r for r in L if r["d"]}
        out[k] = sorted(seen.values(), key=lambda r: r["d"], reverse=k != "upcoming")[:80]
    return out


def run(docs, budget=60, tickers=None):
    p, t0, today = docs / "filings.json", time.time(), datetime.now(timezone.utc).date()
    try:
        J = json.loads(p.read_text())
    except Exception:
        J = {"ev": [], "own": [], "ipo": {}, "through": {}}
    if tickers is None:
        try:   # CIK -> ticker for filings whose index entry has none
            tickers = {v["cik_str"]: v["ticker"] for v in reversed(json.loads(http("https://www.sec.gov/files/company_tickers.json", {"User-Agent": UA}, timeout=30)).values())}
        except Exception as e:
            print("  ticker list:", e); tickers = {}
    day = lambda n: (today - timedelta(days=n)).isoformat()
    since = lambda k, n: max(day(n), (date.fromisoformat(J["through"][k]) - timedelta(days=3)).isoformat()) if J["through"].get(k) else day(n)
    added = {"ev": 0, "own": 0}
    try:
        have = {r[4] for r in J["ev"]}
        for h in _search("8-K", since("ev", EV_DAYS), today.isoformat(), t0, budget):
            s = h["_source"]; n, t, cik = _name(s["display_names"][0]); ref = f"{cik}/{s['adsh']}"; t = tickers.get(cik) or t
            if t and ref not in have:
                have.add(ref); J["ev"].append([s["file_date"], t, n[:60], s.get("items") or [], ref]); added["ev"] += 1
        J["through"]["ev"] = today.isoformat()
    except Exception as e:
        print("  8-K:", e)
    have, done = {r[8].split("/")[-1] for r in J["own"]} | set(J.get("skip", [])), True
    for form, kind in (("SCHEDULE 13D", "D"), ("SCHEDULE 13G", "G")):
        try:
            for h in _search(form, since("own", OWN_DAYS), today.isoformat(), t0, budget):
                s = h["_source"]; acc = s["adsh"]
                if acc in have:
                    continue
                if time.time() - t0 > budget:
                    done = False; break
                have.add(acc)
                try:
                    cik, issuer, best = _stake(int(s["ciks"][0]), acc)
                except Exception as e:
                    print(f"  {acc}: {e}"); continue
                time.sleep(.12); t = tickers.get(cik)
                if not t or not best or best[0] > 100:
                    J["skip"] = (J.get("skip", []) + [acc])[-4000:]; continue
                J["own"].append([s["file_date"], t, _clean(issuer), _clean(best[2]), kind, int(s["form"].endswith("/A")), best[0], round(best[1] or 0), f"{cik}/{acc}"]); added["own"] += 1
        except Exception as e:
            done = False; print(f"  {form}:", e)
    if done:
        J["through"]["own"] = today.isoformat()
    if time.time() - max(J.get("ipo_at", 0), J.get("ipo_try", 0)) > 6 * 3600:   # Nasdaq hangs on GitHub's servers since 2026-12-17: one short try every 6 h
        J["ipo_try"] = int(time.time())
        try:
            J["ipo"] = {**_ipos(), "pend": J["ipo"].get("pend") or []}; J["ipo_at"] = int(time.time())
        except Exception as e:
            print("  IPO calendar:", e)
    if time.time() - J.get("pend_at", 0) > 3 * 3600:
        try:
            S = json.loads((docs / "scan.json").read_text()) if (docs / "scan.json").exists() else {"cols": ["s"], "rows": []}
            k = S["cols"].index("s"); traded = {r[k] for r in S["rows"]} | {r["s"] for r in J["ipo"].get("priced") or []}
            if not ipos.run(J, _search, _name, traded):
                J["pend_at"] = int(time.time())
        except Exception as e:
            print("  IPOs waiting:", e)
    J["ev"] = sorted((r for r in J["ev"] if r[0] >= day(EV_DAYS)), key=lambda r: r[0], reverse=True)
    J["own"] = sorted((r for r in J["own"] if r[0] >= day(OWN_DAYS)), key=lambda r: r[0], reverse=True)
    p.write_text(json.dumps(J, separators=(",", ":"), ensure_ascii=False))
    print(f"  filings: {len(J['ev'])} 8-Ks (+{added['ev']}), {len(J['own'])} stakes (+{added['own']}), {sum(len(v) for v in J['ipo'].values())} IPO rows")
    return J
