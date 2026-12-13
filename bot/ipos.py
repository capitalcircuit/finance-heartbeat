"""Companies waiting to go public, from their own SEC filings: Nasdaq's calendar only lists deals once a date is set, and is often empty.
pend = [{s, n, x, lo, hi, v, d (newest filing), a (shares registered with an exchange), sp (SPAC), w (expected: a day, or the Monday of a week), wk, ref, fn}]
A company leaves the list when it trades, files a final prospectus (424B) or withdraws (RW). Cover pages are read once each and kept in filings.json ("ipod")."""
import html
import json
import re
import time
import urllib.request
from datetime import date, datetime, timedelta

from .insiders import UA
from .util import http

DAYS = 100      # a deal without a new filing for this long has usually stalled
M = r"\$\s*([\d,]+(?:\.\d+)?)"


def cover(cik, acc, fn):
    """Text of the first pages (a prospectus can be many megabytes)."""
    u = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{fn}"
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=30) as r:
        x = r.read(800_000).decode("utf-8", "replace")
    x = re.sub(r"<(style|script|ix:header)\b.*?</\1>", " ", x, flags=re.S | re.I)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x)).replace("\u200b", "").replace("“", '"').replace("”", '"'))[:30000]


def parse(c):
    """What the cover says: {ok, lo, hi, s, x, q}. ok = a first listing on a U.S. exchange, not a resale of shares."""
    num = lambda s: float(s.replace(",", ""))
    ex = re.search(r"(?:list|approv|appl|trad)\w*[^.]{0,250}?(Nasdaq|NYSE American|New York Stock Exchange|NYSE|Cboe)", c, re.I)
    sell, resale = re.search(r"(?:selling|registered|resale by)[^.]{0,60}(?:stock|share)holders?", c[:9000], re.I), re.search(r"\bresale\b", c[:9000], re.I)
    lo = hi = None
    for m in re.finditer(r"(?:price|between|range|from)[^.$]{0,120}?" + M + r"\s*(?:per [\w ]{3,40}?)?\s*(?:and|to|-|–|—)\s*" + M, c, re.I):
        a, b = num(m[1]), num(m[2])
        if 2 <= a < b <= a * 1.67 and b <= 500 and all(abs(v * 4 - round(v * 4)) < 1e-6 for v in (a, b)):   # real ranges use whole, half or quarter dollars
            lo, hi = a, b; break
    if lo is None:
        m = re.search(r"(?:offering price|price to the public)[^.$]{0,100}?" + M + r"(?: per|\s*\()", c, re.I)
        if m and 2 <= num(m[1]) <= 500:
            lo = hi = num(m[1])
    sy = re.search(r'symbols?[:,]?\s*(?:of\s*)?"\s*([A-Z]{2,5})[,.]?\s*"', c)
    q = re.search(r"(?<![$\d,])([\d,]{7,})\s+(?:\w+ ){0,4}?(?:shares|units|ADSs)", c, re.I)
    x = {"nasdaq": "Nasdaq", "nyse american": "NYSE American", "cboe": "Cboe"}.get(ex[1].lower(), "NYSE") if ex else ""
    return {"ok": int(bool(ex and re.search(r"initial public offering", c, re.I) and not (resale and sell and lo == hi))),
            "lo": lo, "hi": hi, "s": sy[1] if sy else "", "x": x, "q": num(q[1]) if q and not (sell and lo == hi) else None}


def dated():
    """Deals with an expected week, from the New York Stock Exchange's public calendar (it covers Nasdaq listings too)."""
    out = []
    for r in json.loads(http("https://www.nyse.com/api/ipo-center/calendar", timeout=25, retries=2)).get("calendarList") or []:
        m = re.search(r"(w/k of )?(\d\d)/(\d\d)/(\d{4})", r.get("expected_dt_report") or "")
        if r.get("deal_status_flg") != "E" or not m:
            continue
        p = [float(v) for v in re.findall(r"\d+(?:\.\d+)?", r.get("current_file_price_range_usd") or "")][:2]
        lo, hi = (p + p)[:2] if p else (None, None)
        x = {"NASDAQ": "Nasdaq", "NYSE": "NYSE"}.get(r.get("custom_group_exchange_nm") or "", (r.get("custom_group_exchange_nm") or "").title().replace("Nyse", "NYSE"))
        out.append({"s": r.get("symbol") or "", "n": (r.get("issuer_nm") or "")[:60], "x": x, "lo": lo, "hi": hi, "v": round((r.get("current_shares_filed") or 0) * (lo + hi) / 2) or None if lo else None,
                    "w": f"{m[4]}-{m[2]}-{m[3]}", "wk": int(bool(m[1]))})
    return out


def run(J, search, name, traded, budget=90):
    """Updates J["ipo"]["pend"]. search/name = filings._search/_name; traded = tickers already on an exchange."""
    t0, today = time.time(), date.today()
    a, b = (today - timedelta(days=DAYS)).isoformat(), today.isoformat()
    ex = {r[0]: r[3] for r in json.loads(http("https://www.sec.gov/files/company_tickers_exchange.json", {"User-Agent": UA}))["data"]}
    C = {}
    for form in ("S-1", "F-1"):
        for h in search(form, a, b, t0, budget):
            s = h["_source"]; n, k, cik = name(s["display_names"][0]); fn = h["_id"].split(":")[-1]
            if re.search(r"\bETF\b|\b(?:Fund|Trust)$", n) or ex.get(cik) in ("Nasdaq", "NYSE", "CBOE", "OTC") or not fn.lower().endswith((".htm", ".html")):
                continue
            o = C.setdefault(cik, {"n": n, "k": k, "d": "", "sp": 0})
            o["sp"] |= int("6770" in (s.get("sics") or []) or bool(re.search(r"acquisition|\bspac\b", n, re.I)))
            if s["file_date"] > o["d"]:
                o.update(d=s["file_date"], acc=s["adsh"], fn=fn)
    gone, reg = {}, {}
    for form, D in (("424B4", gone), ("424B1", gone), ("RW", gone), ("8-A12B", reg)):
        for h in search(form, a, b, t0, budget):
            s = h["_source"]; cik = name(s["display_names"][0])[2]; D[cik] = max(D.get(cik, ""), s["file_date"])
    old, memo, left, out = J.get("ipod", {}), {}, 0, []
    for cik, o in sorted(C.items(), key=lambda z: z[1]["d"], reverse=True):
        if gone.get(cik, "") >= o["d"]:
            continue
        p = old.get(o["acc"])
        if p is None:
            if time.time() - t0 > budget:
                left += 1; continue
            try:
                p = parse(cover(cik, o["acc"], o["fn"]))
            except Exception as e:
                print(f"  {o['n']}: {e}"); continue
            time.sleep(.12)
        memo[o["acc"]] = p; sy = p["s"] or o["k"]
        if not p["ok"] or sy in traded or o["k"] in traded:
            continue
        if o["sp"]:   # SPAC units are sold at $10; the small number on some covers is the over-allotment
            p = {**p, "lo": 10, "hi": 10, "q": p["q"] if (p["q"] or 0) >= 3e6 else None}
        mid = (p["lo"] + p["hi"]) / 2 if p["lo"] else None
        n = re.sub(r"\s*/[A-Z]{2}/?$", "", o["n"])
        out.append({"s": sy, "n": n, "x": p["x"], "lo": p["lo"], "hi": p["hi"], "v": round(mid * p["q"]) if mid and p["q"] else None, "d": o["d"], "a": reg.get(cik), "sp": o["sp"], "ref": f"{cik}/{o['acc']}", "fn": o["fn"]})
    by = {r["s"]: r for r in out if r["s"]}; key = lambda s: re.sub(r"[^a-z0-9]", "", s.lower()); nm = {key(r["n"]): r for r in out}
    for r in dated():
        if r["s"] in traded:
            continue
        o = by.get(r["s"]) or nm.get(key(r["n"]))
        o.update({k: v for k, v in r.items() if v and k not in ("n", "v") or k == "v" and v and not o["v"]}) if o else out.append(r)
    soon = (today - timedelta(days=5)).isoformat()   # deals whose week has passed go below the upcoming ones
    out.sort(key=lambda r: ((r["w"] if r["w"] >= soon else "8") if r.get("w") else "9", -(date.fromisoformat(r["a"]).toordinal() if r.get("a") else 0), not (r["lo"] and r["lo"] != r["hi"]), -date.fromisoformat(r.get("d") or a).toordinal()))
    J["ipo"]["pend"] = out; J["ipod"] = memo
    print(f"  IPOs: {len(out)} companies waiting, {sum(bool(r.get('w')) for r in out)} with a date, {sum(bool(r.get('lo')) and r['lo'] != r['hi'] for r in out)} with a price range, {left} filings left to read")
    return left
