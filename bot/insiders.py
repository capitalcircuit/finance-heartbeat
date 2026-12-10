"""Insider trades from SEC EDGAR Form 4 filings (official, free)."""
import os
import re
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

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
            "planned_10b5_1": plan,
        })
    return events


def fetch(cfg, state):
    """Return (new_buys, big_sells, clusters, filings_checked)."""
    icfg = cfg["insider"]
    seen = set(state.get("seen_accessions", []))
    filings = [f for f in recent_filings(icfg["max_filings_per_run"] * 2) if f[0] not in seen]
    filings = filings[: icfg["max_filings_per_run"]]

    events = []
    for acc, url, _ in filings:
        try:
            events += parse_form4(_get(url), acc, url)
        except Exception as e:  # one bad filing never stops the run
            print(f"  skip {acc}: {e}")
        seen.add(acc)
    state["seen_accessions"] = list(seen)[-5000:]

    buys = sorted((e for e in events if e["type"] == "BUY" and e["value"] >= icfg["min_buy_usd"]),
                  key=lambda e: -e["value"])
    sells = sorted((e for e in events if e["type"] == "SELL" and e["value"] >= icfg["big_sell_usd"]),
                   key=lambda e: -e["value"])

    # Rolling buy log -> cluster buys (2+ different insiders buying the same stock recently)
    keep = (datetime.now(timezone.utc) - timedelta(days=45)).date().isoformat()
    log = [e for e in state.get("buy_log", []) if e["date"] >= keep] + buys
    state["buy_log"] = log[-5000:]
    cutoff = (datetime.now(timezone.utc) - timedelta(days=icfg["cluster_days"])).date().isoformat()
    by_ticker = {}
    for e in (e for e in log if e["date"] >= cutoff):
        by_ticker.setdefault(e["ticker"], []).append(e)
    new_tickers = {e["ticker"] for e in buys}
    clusters = []
    for t, es in by_ticker.items():
        owners = {e["owner"] for e in es}
        if t in new_tickers and len(owners) >= 2:
            clusters.append({"ticker": t, "issuer": es[0]["issuer"], "insiders": len(owners),
                             "total": sum(e["value"] for e in es)})
    clusters.sort(key=lambda c: -c["total"])
    return buys, sells, clusters, len(filings)
