"""Data check (page: /data-check, file docs/check.json): once a day, a random sample of our numbers is compared with the official documents, opened again and read by the separate
code in this file (nothing is imported from the modules being checked, so a parsing mistake there shows up here). What doesn't match is published, not hidden.
- Insider trades: 20 random rows of our log against their Form 4s, and 30 random Form 4s from one day's SEC index: did we catch every trade above our limits?
- House trades: 8 random reports from the Clerk's list against our trades.
- 13F: 3 managers' total and number of holdings against the cover page of their report.
- Prices: our last prices against Nasdaq's (only how many agree is published: the prices themselves are Nasdaq's).
The Senate's site is not sampled: it asks for few visits, and its trades are read from its own pages once."""
import io
import json
import os
import random
import re
import time
import xml.etree.ElementTree as ET
import zipfile
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from .util import BROWSER_UA, http

UA = {"User-Agent": os.environ.get("SEC_USER_AGENT") or "FinanceHeartbeat/1.0 research-bot"}
ARCH = "https://www.sec.gov/Archives/edgar/"
MIN_BUY, MIN_SELL = 25_000, 2_000_000   # what the insider page promises to show


def sec(url):
    time.sleep(.2)
    return http(url, UA, timeout=30, retries=2).decode("utf-8", "replace")


def form4(txt):
    """Open-market trades in a Form 4: {"B" or "S": [shares, value, last trade date]}, with the ticker."""
    one = lambda tag, s: (m[1].strip() if (m := re.search(rf"<{tag}>\s*(?:<value>)?\s*([^<]*)", s)) else "")
    out = {}
    for block in re.findall(r"<nonDerivativeTransaction>(.*?)</nonDerivativeTransaction>", txt, re.S):
        side = {"P": "B", "S": "S"}.get(one("transactionCode", block))
        if side:
            n, p = float(one("transactionShares", block) or 0), float(one("transactionPricePerShare", block) or 0)
            x = out.setdefault(side, [0, 0, ""])
            x[0] += n; x[1] += n * p; x[2] = max(x[2], one("transactionDate", block)[:10])
    return one("issuerTradingSymbol", txt).upper().replace(".", "-").replace("/", "-"), out


def insiders(docs, rnd):
    J = json.loads((docs / "insiders.json").read_text())
    R = [dict(zip(J["cols"], r)) for r in J["rows"]]
    res, miss = {"n": 0, "ok": 0, "bad": [], "eg": []}, {"n": 0, "ok": 0, "bad": [], "day": None}
    for r in rnd.sample(R, min(20, len(R))):
        cik, acc = r["a"].split("/")
        url = f"{ARCH}data/{cik}/{acc}.txt"
        try:
            t, x = form4(sec(url))
        except Exception as e:
            print(f"  check: {acc} not read: {e}")
            continue
        y = x.get(r["ty"]) or [0, 0, ""]
        pairs = [["Ticker", r["t"], t], ["Shares", r["sh"], round(y[0])], ["Value", r["v"], round(y[1])], ["Traded", r["d"], y[2]]]
        ok = t == r["t"] and abs(y[0] - r["sh"]) <= 1 and abs(y[1] - r["v"]) <= max(1, r["v"] * .001) and y[2] == r["d"]
        res["n"] += 1; res["ok"] += ok
        (res["eg"] if ok else res["bad"]).append({"w": f"{r['t']}, {r['o']}", "p": pairs, "u": f"{ARCH}data/{cik}/{acc.replace('-', '')}/{acc}-index.htm"})
    res["eg"] = res["eg"][:5]
    days = [d for d in J["days"] if date.fromisoformat(d) >= date.today() - timedelta(days=30)]
    if days:
        miss["day"] = d = rnd.choice(days)
        D = date.fromisoformat(d)
        idx = sec(f"{ARCH}daily-index/{D.year}/QTR{(D.month + 2) // 3}/form.{D:%Y%m%d}.idx")
        files = sorted({ln.split()[-1].rsplit("/", 1)[-1]: ln.split()[-1] for ln in idx.splitlines() if re.match(r"4(/A)?\s", ln)}.values())
        have = {(r["ty"], r["t"], r["d"], r["sh"]) for r in R} | {(r["ty"], r["a"].split("/")[-1]) for r in R}
        miss["read"] = 0
        for f in rnd.sample(files, min(30, len(files))):
            try:
                t, x = form4(sec("https://www.sec.gov/Archives/" + f))
            except Exception as e:
                print(f"  check: {f} not read: {e}")
                continue
            miss["read"] += 1
            for side, (n, v, dd) in x.items():
                if v < (MIN_BUY if side == "B" else MIN_SELL) or not re.fullmatch(r"[A-Z][A-Z0-9-]{0,9}", t) or t in ("NONE", "NA", "N-A"):
                    continue
                ok = (side, f.rsplit("/", 1)[-1][:-4]) in have or (side, t, dd, round(n)) in have   # the second: the same trade reported by a related owner is listed once
                miss["n"] += 1; miss["ok"] += ok
                if not ok:
                    miss["bad"].append({"w": f"{t}: {'bought' if side == 'B' else 'sold'} {round(n):,} shares for ${v:,.0f} on {dd}", "u": "https://www.sec.gov/Archives/" + f})
    return res, miss


def house(root, rnd):
    from pypdf import PdfReader
    H = json.loads((root / "data" / "congress_history.json").read_text())
    by = {}
    for t in H:
        by.setdefault(t["url"].rsplit("/", 1)[-1][:-4], []).append((t["ticker"], t["type"][0], t["date"]))
    today, L = date.today(), []
    for y in {today.year, (today - timedelta(days=120)).year}:
        z = zipfile.ZipFile(io.BytesIO(http(f"https://disclosures-clerk.house.gov/public_disc/financial-pdfs/{y}FD.zip", timeout=60)))
        for m in ET.fromstring(z.read(f"{y}FD.xml")).iter("Member"):
            f = datetime.strptime(m.findtext("FilingDate") or "1/1/1990", "%m/%d/%Y").date()
            if m.findtext("FilingType") == "P" and today - timedelta(days=120) <= f <= today - timedelta(days=2):
                L.append((m.findtext("DocID"), y, f"{m.findtext('First')} {m.findtext('Last')}".strip(), f.isoformat()))
    out = {"n": 0, "ok": 0, "bad": [], "eg": [], "reports": len(L), "paper": 0, "read": 0}
    for doc, y, name, filed in rnd.sample(L, min(8, len(L))):
        url = f"https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/{y}/{doc}.pdf"
        try:
            txt = " ".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(http(url, timeout=60))).pages).replace("\x00", "")
        except Exception as e:
            print(f"  check: House {doc} not read: {e}")
            continue
        if len(txt) < 200:   # a scanned paper form: no text in it, so neither we nor this check can read it
            out["paper"] += 1
            continue
        out["read"] += 1
        want, got, gone = [], list(by.get(doc, [])), 0
        for part in re.split(r"F\s*(?:iling)?\s*S\s*(?:tatus)?\s*:\s*", txt)[:-1]:   # every trade ends with its filing status
            tail = part[-400:]
            d = re.findall(r"\b([PSE])(?: \(partial\))?\s+(\d\d)/(\d\d)/(\d{4})\s*\d\d/\d\d/\d{4}", tail)
            tk = re.findall(r"\(([A-Z][A-Z0-9.\-]{0,6})\)", tail)
            if d and tk and d[-1][0] != "E":
                want.append((tk[-1], {"P": "B", "S": "S"}[d[-1][0]], f"{d[-1][3]}-{d[-1][1]}-{d[-1][2]}"))
        for w in want:
            out["n"] += 1
            if w in got:
                got.remove(w); out["ok"] += 1
            else:
                gone += 1
        (out["bad"] if gone else out["eg"]).append({"w": f"{name}, filed {filed}", "p": [["Stock trades", len(want) - gone, len(want)]], "u": url})
    return out


def managers(docs, rnd):
    F = [p for p in (docs / "inst").glob("[a-z0-9]*.json")]
    out = {"n": 0, "ok": 0, "bad": [], "eg": []}
    for p in rnd.sample(F, min(3, len(F))):
        J = json.loads(p.read_text())
        if not J.get("acc"):
            continue
        try:
            x = sec(f"{ARCH}data/{J['cik']}/{J['acc'].replace('-', '')}/primary_doc.xml")
            v, n, per = (re.search(rf"<(?:\w+:)?{k}>([^<]+)<", x)[1].strip() for k in ("tableValueTotal", "tableEntryTotal", "periodOfReport"))
        except Exception as e:
            print(f"  check: 13F {p.stem} not read: {e}")
            continue
        m, d, y = per.split("-")
        ok = abs(J["value"] / float(v) - 1) < .005 and J["period"] == f"{y}-{m}-{d}"
        out["n"] += 1; out["ok"] += ok
        (out["eg"] if ok else out["bad"]).append({"w": J["name"], "p": [["Total value", J["value"], int(float(v))], ["Quarter ended", J["period"], f"{y}-{m}-{d}"]], "u": f"{ARCH}data/{J['cik']}/{J['acc'].replace('-', '')}/{J['acc']}-index.htm"})
    return out


def prices(docs):
    J = json.loads((docs / "scan.json").read_text())
    ours = {r["s"]: r["p"] for r in (dict(zip(J["cols"], r)) for r in J["rows"]) if r.get("p")}
    rows = json.loads(http("https://api.nasdaq.com/api/screener/stocks?tableonly=false&limit=25&download=true", {"User-Agent": BROWSER_UA, "Accept": "application/json", "Accept-Language": "en-US,en"}, timeout=15, retries=1))["data"]["rows"]
    theirs = {r["symbol"].strip().replace("/", "-"): float(r["lastsale"].strip("$").replace(",", "") or 0) for r in rows}
    # Nasdaq's list has no date: late in the evening it can still show the day before. It belongs to the session it agrees with on most stocks.
    def compare(o):
        both = [(s, abs(o[s] / theirs[s] - 1)) for s in o if theirs.get(s)]
        return both, sorted((x for x in both if x[1] > .01), key=lambda x: -x[1])
    prev = {r["s"]: r["p"] / (1 + r["d1"] / 100) for r in (dict(zip(J["cols"], r)) for r in J["rows"]) if r.get("p") and r.get("d1") is not None and r["d1"] > -99}
    (both, off), old = min(((compare(o), k) for k, o in enumerate((ours, prev))), key=lambda x: len(x[0][1]) / max(1, len(x[0][0])))
    return {"n": len(both), "ok": len(both) - len(off), "sess": J.get("sess"), "prev": old, "bad": [{"w": s, "d": round(d * 100, 1)} for s, d in off[:15]]}


def run(docs, root=None, force=False):
    path, now = docs / "check.json", datetime.now(ZoneInfo("America/New_York"))
    J = json.loads(path.read_text()) if path.exists() else {"log": []}
    last = J.get("at", "")[:10]
    if not force and (last == now.date().isoformat() or (now.hour < 17 and last >= (now.date() - timedelta(days=1)).isoformat())):   # once a day, after the close
        return
    rnd, root = random.Random(), root or Path(__file__).resolve().parent.parent
    out = {}
    for k, fn in (("ins", lambda: insiders(docs, rnd)), ("house", lambda: house(root, rnd)), ("inst", lambda: managers(docs, rnd)), ("px", lambda: prices(docs))):
        try:
            r = fn()
            out.update({"ins": r[0], "miss": r[1]} if k == "ins" else {k: r})
        except Exception as e:   # a source that doesn't answer is shown as not checked
            print(f"  check: {k} failed: {e!r}")
    if not out:
        return
    day = now.date().isoformat()
    log = [x for x in J["log"] if x[0] != day] + [[day, {k: [v["ok"], v["n"]] for k, v in out.items()}]]
    path.write_text(json.dumps({"at": now.isoformat(timespec="minutes"), **out, "log": log[-90:]}, separators=(",", ":")))
    print("  check:", ", ".join(f"{k} {v['ok']}/{v['n']}" for k, v in out.items()))
