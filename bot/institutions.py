"""Institutional managers' holdings from SEC Form 13F (free, official; data.sec.gov + EDGAR archives).

Which managers: the ones Yahoo lists as top-10 holders of any S&P 500 stock (refreshed weekly), so every name in a stock
page's "Top institutional holders" table can open a page. Each name is matched to an SEC filer (EDGAR company search,
then the candidate that actually files 13F-HR), and its two latest 13F-HR reports are compared:
holdings, new / added / reduced / exited positions.

13F rows carry CUSIPs, not tickers. Rows are matched to our tickers by issuer name (13F names are abbreviated,
e.g. "INTERNATIONAL BUSINESS MACHS"), and a match is accepted only when the reported value per share is close to
the stock's current price, which also separates share classes. Unmatched rows are still listed, without a link.

Files: docs/inst/_index.json (directory) and docs/inst/<slug>.json (one manager). Work is queued: each run handles
managers with a new filing (or never fetched) within a time budget, so the first fill spreads over a few runs.
"""
import difflib
import io
import json
import re
import time
import urllib.parse
import xml.etree.ElementTree as ET
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import quotes
from .fundamentals import _sec, HDR
from .util import http

STOP = {"INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "LIMITED", "PLC", "LLC", "LP", "L", "P",
        "HOLDINGS", "HOLDING", "HLDGS", "HLDG", "GROUP", "GRP", "THE", "NEW", "DEL", "NV", "N", "V", "SA", "AG", "SE",
        "CL", "CLASS", "COM", "OF", "AND", "TR", "TRUST", "SHS", "ORD", "COMMON", "STOCK", "STK", "CAP", "A", "B", "C"}
CLASS_OF = {"GOOGL": "A", "GOOG": "C", "FOXA": "A", "FOX": "B", "NWSA": "A", "NWS": "B", "BRK-B": "B"}
# SEC's name search ranks bank subsidiaries and trusts above these holding companies
FIXED_CIK = {"BANK AMERICA": 70858, "BANK OF AMERICA": 70858, "JPMORGAN CHASE AND": 19617, "MORGAN STANLEY": 895421, "WELLS FARGO AND": 72971}
MGR_STOP = {"INC", "LLC", "LP", "LLP", "LTD", "CORP", "CORPORATION", "CO", "COMPANY", "THE", "L", "P", "PLC", "SA", "AG", "N", "A"}


GENERIC = {"BANK", "OF", "CAPITAL", "MANAGEMENT", "ASSET", "INVESTMENT", "INVESTMENTS", "FINANCIAL", "GROUP", "PARTNERS", "ADVISORS", "HOLDINGS", "INSURANCE", "TRUST", "GLOBAL", "FUND", "LIFE", "AND"}


def tidy(name):
    """One way of writing manager names: no SEC state codes, no shouting, "Price (T.Rowe) Associates Inc" the usual way round."""
    n = re.sub(r"\s+", " ", re.sub(r"\s*(/[A-Z]{2,3}/?|\\\\)\s*$", "", name or "")).strip()
    n = {"Price (T.Rowe) Associates Inc": "T. Rowe Price Associates, Inc.", "Shaw D.E. & Co., Inc.": "D. E. Shaw & Co., Inc.", "Blackrock Inc.": "BlackRock, Inc.", "FMR, LLC": "FMR LLC (Fidelity)"}.get(n, n)
    if n.startswith("UBS AM, a distinct"):
        return "UBS Asset Management Americas LLC"
    small = {"of", "the", "and", "de"}
    keep = {"LLC", "LP", "LLP", "L.P.", "L.P", "PLC", "AG", "AB", "SA", "SE", "UK", "US", "USA", "HK", "JPMORGAN", "BAMCO", "AQR", "ARK", "UBS", "PNC", "CIBC", "TCI", "XN", "LSV", "WCM", "GTCR", "DZ", "FMR", "FIL", "MUFG", "NORGES", "APG", "ECP", "CAS", "SRS", "ATLAS", "D1", "IM", "IX", "BB", "SEI", "MFS", "II", "III", "UFJ", "SC"}
    out = []
    for i, w in enumerate(n.split(" ")):
        b = w.strip(",.()")
        if b.upper() in {"LLC", "LP", "LLP", "PLC", "AG", "AB", "SA", "SE"}:
            w = w.replace(b, b.upper())
        elif b.upper() == "JPMORGAN":
            w = w.replace(b, "JPMorgan")
        elif b.isupper() and len(b) > 2 and b.upper() not in keep | {"GMBH"} or b in ("NORGES", "LTD", "INC", "CO") or b.isupper() and b.lower() in small:
            w = w.replace(b, b.lower() if i and b.lower() in small else b.capitalize())
        out.append(w)
    return re.sub(r"\bL P$", "L.P.", " ".join(out)).replace("&CO", "& Co").replace("Apg ", "APG ").replace("Dz Bank ", "DZ BANK ").replace("Sc Us (ttgp)", "SC US (TTGP)").replace("Srs ", "SRS ").replace("Bb ", "BB ")


def norm(s, stop=STOP):
    s = re.sub(r"[^A-Z0-9 ]", " ", (s or "").upper().replace("&", " AND "))
    return [w for w in s.split() if w not in stop]


def slug(name):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", name.lower())).strip("-")[:60]


# ---------- which managers ----------
def discover(symbols):
    """Yahoo top-10 institutional holders across the given stocks -> Counter of names."""
    op, crumb = quotes._session()

    def one(s):
        for _ in range(3):
            try:
                j = json.loads(op.open(f"https://query2.finance.yahoo.com/v10/finance/quoteSummary/{urllib.parse.quote(s)}"
                                       f"?modules=institutionOwnership&crumb={urllib.parse.quote(crumb)}", timeout=20).read())
                return [h["organization"] for h in j["quoteSummary"]["result"][0]["institutionOwnership"]["ownershipList"] if h.get("organization")]
            except Exception:
                time.sleep(1)
        return []
    with ThreadPoolExecutor(6) as ex:
        return Counter(n for lst in ex.map(one, symbols) for n in lst)


def _filings(cik):
    """13F-HR filings, newest period first: [(period, filed, accession)] (latest filing per period)."""
    d = _sec(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
    out = {}

    def scan(r):
        for i, form in enumerate(r["form"]):
            if form == "13F-HR":
                p = r["reportDate"][i]
                if p not in out or r["filingDate"][i] > out[p][0]:
                    out[p] = (r["filingDate"][i], r["accessionNumber"][i])
    scan(d["filings"]["recent"])
    # big banks file thousands of forms: their 13Fs can sit in the older pages
    for extra in d["filings"].get("files", [])[:3]:
        if len(out) >= 3:
            break
        scan(_sec("https://data.sec.gov/submissions/" + extra["name"]))
    return d.get("name"), sorted(((p, f, a) for p, (f, a) in out.items()), reverse=True)


def resolve(name):
    """Yahoo manager name -> (cik, SEC name) of the filer that actually files 13F-HR, or None."""
    if norm(name, MGR_STOP) and " ".join(norm(name, MGR_STOP)) in FIXED_CIK:
        cik = FIXED_CIK[" ".join(norm(name, MGR_STOP))]
        return cik, _filings(cik)[0]
    words = [w for w in re.sub(r"[().,]", " ", name).split() if w.upper() not in MGR_STOP]
    if re.search(r"distinct business unit of", name, re.I):
        words = name.split(" of ", 1)[1].split()
    want = set(norm(name, MGR_STOP))
    cutoff = (datetime.now() - timedelta(days=300)).strftime("%Y-%m-%d")
    for q in (" ".join(words), " ".join(words[:3]), " ".join(words[:2])):
        try:
            hits = json.loads(http("https://efts.sec.gov/LATEST/search-index?keysTyped=" + urllib.parse.quote(q), dict(HDR), timeout=30))["hits"]["hits"]
        except Exception:
            continue
        cands = sorted(hits[:8], key=lambda h: -len(want & set(norm(h["_source"].get("entity", ""), MGR_STOP))))
        for h in cands:
            have = set(norm(h["_source"].get("entity", ""), MGR_STOP))
            if len(want & have) < max(1, .6 * len(want)) or want & have <= GENERIC:   # "Bank of America" is not "Bank of Nova Scotia"
                continue
            try:
                sec_name, f = _filings(int(h["_id"]))
            except Exception:
                continue
            if f and f[0][0] >= cutoff:
                return int(h["_id"]), sec_name
    return None


# ---------- one filing ----------
def _infotable(cik, acc):
    a = acc.replace("-", "")
    idx = _sec(f"https://www.sec.gov/Archives/edgar/data/{cik}/{a}/index.json")
    xmls = [x for x in idx["directory"]["item"] if x["name"].lower().endswith(".xml") and x["name"] != "primary_doc.xml"]
    if not xmls:
        return {}
    f = max(xmls, key=lambda x: int(x.get("size") or 0))["name"]
    raw = http(f"https://www.sec.gov/Archives/edgar/data/{cik}/{a}/{f}", dict(HDR), timeout=180)
    rows = {}
    for _, el in ET.iterparse(io.BytesIO(raw)):
        if el.tag.rsplit("}", 1)[-1] != "infoTable":
            continue
        g = {c.tag.rsplit("}", 1)[-1]: c for c in el.iter()}
        txt = lambda k: (g[k].text or "").strip() if k in g else ""
        if txt("putCall") or txt("sshPrnamtType").upper() == "PRN":
            el.clear(); continue  # options and bonds are not share holdings
        cu = txt("cusip").upper()
        try:
            v, sh = float(txt("value") or 0), float(txt("sshPrnamt") or 0)
        except ValueError:
            el.clear(); continue
        r = rows.setdefault(cu, {"n": txt("nameOfIssuer"), "c": txt("titleOfClass"), "v": 0.0, "sh": 0.0})
        r["v"] += v; r["sh"] += sh
        el.clear()
    return rows


# ---------- CUSIP -> ticker ----------
class Matcher:
    def __init__(self, universe, known, alt=None):
        """universe: [(ticker, name, price)]; alt: {ticker: [more names]} (SEC's official names are closest to 13F's);
        known: {cusip: ticker} learned before (re-checked against price, and updated as rows are matched)."""
        self.u = [(t, norm(n), p) for t, n, p in universe if n and p]
        self.u += [(t, norm(n), p) for t, _, p in universe if p for n in (alt or {}).get(t, []) if n]
        self.by_first = {}
        for t, w, p in self.u:
            if w:
                self.by_first.setdefault("".join(w)[:4], []).append((t, w, p))
        self.price = {t: p for t, _, p in self.u}
        self.known = known

    def __call__(self, cusip, name, cls, v, sh):
        if not sh or not v:
            return None
        implied = v / sh
        # prices can double or halve between the quarter end and today: a strong name match gets a wide band
        ok = lambda t, wide=True: t in self.price and ((0.3 < self.price[t] / implied < 3.3) if wide else (0.5 < self.price[t] / implied < 2.0))
        if self.known.get(cusip) in self.price:
            return self.known[cusip]  # checked when it was first matched
        w = norm(name)
        if not w:
            return None
        cands = []
        for t, uw, p in self.by_first.get("".join(w)[:4], []) + self.by_first.get(w[-1][:4], []) * (len(w) == 2):
            if uw == w or "".join(uw) == "".join(w):  # "EXXON MOBIL" = "EXXONMOBIL"
                score = 1.0
            elif len(w) <= len(uw) and all(uw[i].startswith(x[:max(3, len(x) - 1)]) or x.startswith(uw[i]) for i, x in enumerate(w)):
                score = 0.9
            else:
                score = difflib.SequenceMatcher(None, " ".join(w), " ".join(uw)).ratio()
                if score < 0.86:
                    continue
            if ok(t, score >= 0.9):
                cands.append((score, t))
        if not cands:
            self.known.setdefault(cusip, "")
            return None
        best = max(s for s, _ in cands)
        cands = [t for s, t in cands if s == best]
        if len(cands) > 1:
            m = re.search(r"\bCL(?:ASS)?\s*([A-C])\b", (cls or "").upper())
            if m:
                cands = [t for t in cands if CLASS_OF.get(t) == m.group(1)] or cands
            cands.sort(key=lambda t: abs(self.price[t] / implied - 1))
        self.known[cusip] = cands[0]
        return cands[0]


def _by_ticker(rows, match):
    """Merge rows by ticker when matched (a company can change CUSIP, e.g. a new holding company), else by CUSIP."""
    out = {}
    for cu, r in rows.items():
        t = match(cu, r["n"], r["c"], r["v"], r["sh"])
        k = t or cu
        if k in out:
            out[k]["v"] += r["v"]; out[k]["sh"] += r["sh"]
        else:
            out[k] = {**r, "t": t, "cu": cu}
    return out


def _thousands(pairs, price):
    """Some filers still report 13F values in thousands of dollars (the rule since 2023 is dollars; Baupost's Q3 2026 13F showed $5.0M for ~$5B).
    pairs = [(ticker, value, shares)]: True when the median price / (value per share) is near 1,000."""
    from statistics import median
    r = [price[t] / (v / sh) for t, v, sh in pairs if t in price and v and sh]
    return len(r) >= 3 and 300 < median(r) < 3000


def _scale(rows, match):
    if _thousands([(match.known.get(cu), r["v"], r["sh"]) for cu, r in rows.items()], match.price):
        for r in rows.values():
            r["v"] *= 1000
    return rows


def build(cik, sec_name, yname, cur, prev, match, now, before):
    """cur/prev = (period, filed, accession); now/before = their parsed tables. Returns the manager's page data."""
    now, before = _scale(dict(now), match), _scale(dict(before), match)
    now, before = _by_ticker(now, match), _by_ticker(before, match)
    tick = {k: r["t"] for k, r in list(now.items()) + list(before.items())}
    total = sum(r["v"] for r in now.values()) or 1
    hold = []
    for cu, r in now.items():
        p = before.get(cu)
        hold.append({"t": r["t"], "n": r["n"].title()[:90], "cu": r["cu"], "sh": round(r["sh"]), "v": round(r["v"]),
                     "w": round(r["v"] / total * 100, 3), "psh": round(p["sh"]) if p else 0})
    hold.sort(key=lambda h: -h["v"])
    price_now = lambda h: h["v"] / h["sh"] if h["sh"] else 0
    moves = []
    for h in hold:
        d = h["sh"] - h["psh"]
        if prev and d:
            moves.append({**h, "dv": round(d * price_now(h)), "kind": "new" if not h["psh"] else "add" if d > 0 else "cut"})
    for cu, p in before.items():
        if cu not in now:
            moves.append({"t": p["t"], "n": p["n"].title()[:90], "cu": p["cu"], "sh": 0, "v": 0, "psh": round(p["sh"]),
                          "dv": -round(p["v"]), "kind": "exit"})
    buys = sorted((m for m in moves if m["dv"] > 0), key=lambda m: -m["dv"])[:60]
    sells = sorted((m for m in moves if m["dv"] < 0), key=lambda m: m["dv"])[:60]
    return {
        "name": yname, "sec_name": sec_name, "cik": cik, "period": cur[0], "filed": cur[1], "acc": cur[2],
        "prev_period": prev[0] if prev else None, "value": round(total), "count": len(now),
        "new": sum(1 for m in moves if m["kind"] == "new"), "exits": sum(1 for m in moves if m["kind"] == "exit"),
        "matched_pct": round(sum(h["v"] for h in hold if h["t"]) / total * 100, 1),
        "h": hold[:400], "buys": buys, "sells": sells,
    }


SPLITS = (2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 50, 1.5)


def fix_splits(out_dir):
    """A stock split between two filings looks like every manager bought. If at least 5 managers, and nearly half of all holders, show the same split-like ratio of new to
    old shares, the old count is multiplied by it. Also writes _moves.json: what the managers we follow bought and sold most last quarter."""
    from statistics import median
    files = {p: json.loads(p.read_text()) for p in Path(out_dir).glob("[a-z0-9]*.json")}
    parts = lambda J: J.get("h", []) + J.get("buys", []) + J.get("sells", [])
    R = {}
    for J in files.values():
        if not J.get("adj"):
            for t, r in {h["t"]: h["sh"] / h["psh"] for h in parts(J) if h.get("t") and h.get("sh") and h.get("psh")}.items():
                R.setdefault((J["period"], t), []).append(r)
    found = {}
    for (per, t), rs in R.items():
        m = median(rs)
        for k in (*SPLITS, *(1 / x for x in SPLITS)):
            if len(rs) >= 5 and abs(m / k - 1) < .03 and sum(abs(r / k - 1) < .1 for r in rs) / len(rs) >= .45:
                found.setdefault(per, {})[t] = k
    for p, J in files.items():
        F = J.get("adj") is None and found.get(J["period"]) or {}
        hit = {h["t"] for h in parts(J) if h.get("t") in F}
        if not hit:
            continue
        for h in parts(J):
            if h.get("t") in hit and h.get("psh"):
                h["psh"] = round(h["psh"] * F[h["t"]])
        moves = {}
        for h in J["buys"] + J["sells"] + [x for x in J["h"] if x.get("t") in hit]:
            if h.get("t") in hit:
                d = h["sh"] - (h["psh"] or 0)
                if not h["sh"] or not h["v"] or abs(d) < 1:
                    continue
                h = {**{k: v for k, v in h.items() if k != "w"}, "dv": round(d * h["v"] / h["sh"]), "kind": "new" if not h["psh"] else "add" if d > 0 else "cut"}
            moves[h.get("cu") or h["n"]] = h
        J["buys"] = sorted((m for m in moves.values() if m["dv"] > 0), key=lambda m: -m["dv"])[:60]
        J["sells"] = sorted((m for m in moves.values() if m["dv"] < 0), key=lambda m: m["dv"])[:60]
        J["adj"] = {t: F[t] for t in hit}
        p.write_text(json.dumps(J, separators=(",", ":")))
    # what the managers did, stock by stock (latest quarter only)
    per = max((J["period"] for J in files.values()), default="")
    M = {}
    for p, J in files.items():
        if J["period"] != per or not J.get("prev_period"):
            continue
        done = {}
        for h in J["h"] + J["buys"] + J["sells"]:
            if h.get("t"):
                done[h["t"]] = h
        for t, h in done.items():
            d, ps = h["sh"] - (h.get("psh") or 0), h.get("psh") or 0
            if ps and abs(d) / ps <= .02:
                continue
            dv = h["dv"] if "dv" in h else (d * h["v"] / h["sh"] if h["sh"] else -h["v"])
            m = M.setdefault(t, {"t": t, "n": h["n"], "up": 0, "dn": 0, "new": 0, "out": 0, "dv": 0, "top": []})
            m["up" if d > 0 else "dn"] += 1
            m["new"] += not ps; m["out"] += not h["sh"]; m["dv"] += dv; m["ab"] = m.get("ab", 0) + abs(dv); m["top"].append([p.stem, J["name"], round(dv)])
    for m in M.values():
        m["dv"], m["ab"] = round(m["dv"]), round(m["ab"]); m["top"] = sorted(m["top"], key=lambda x: -abs(x[2]))[:6]
    out = {"period": per, "managers": sum(J["period"] == per for J in files.values()), "splits": found.get(per) or {t: k for J in files.values() for t, k in (J.get("adj") or {}).items()}, "m": M}
    (Path(out_dir) / "_moves.json").write_text(json.dumps(out, separators=(",", ":")))
    return out


def run(universe, out_dir, cusip_path, stock_symbols, budget_s=150, refresh_days=7):
    out_dir, cusip_path = Path(out_dir), Path(cusip_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    idx_path = out_dir / "_index.json"
    idx = json.loads(idx_path.read_text()) if idx_path.exists() else {"inst": {}, "names": {}, "unresolved": []}
    now = datetime.now(timezone.utc)
    start = time.time()

    # 1. weekly: which managers (by Yahoo name) and their SEC filer
    for sl, m in list(idx["inst"].items()):
        if sl.startswith("bank-of-america") and m.get("cik") == 9631:   # matched to Bank of Nova Scotia until 2026-12-13
            del idx["inst"][sl]
            (out_dir / f"{sl}.json").unlink(missing_ok=True)
            idx["names"] = {k: v for k, v in idx.get("names", {}).items() if v != sl}
        elif m["name"] != tidy(m["name"]):
            m["name"] = tidy(m["name"])
            f = out_dir / f"{sl}.json"
            if f.exists():
                J = json.loads(f.read_text())
                J["name"] = m["name"]
                f.write_text(json.dumps(J, separators=(",", ":")))
    disc = idx.get("discovered")
    if not disc or (now - datetime.fromisoformat(disc)).days >= refresh_days:
        counts = discover(stock_symbols)
        idx["counts"] = dict(counts.most_common())
        idx["discovered"] = now.isoformat(timespec="seconds")
        print(f"  institutions: {len(counts)} managers named as top holders")
    names = idx.setdefault("names", {})  # yahoo name -> slug ("" = unresolved)
    for yname in idx.get("counts", {}):
        if yname in names or time.time() - start > budget_s * 0.4:
            continue
        r = resolve(yname)
        if not r:
            names[yname] = ""
            continue
        cik, sec_name = r
        same = next((s for s, m in idx["inst"].items() if m["cik"] == cik), None)
        sl = same or slug(yname)
        names[yname] = sl
        if not same:
            idx["inst"][sl] = {"name": tidy(yname), "sec_name": sec_name, "cik": cik, "acc": None, "checked": None}

    # 2. holdings: managers with a new filing (checked at most daily), most-cited first, within the time budget
    known = json.loads(cusip_path.read_text()) if cusip_path.exists() else {}
    alt = {}
    try:  # SEC's official names ("ELI LILLY & Co") are much closer to 13F issuer names than display names ("Lilly (Eli)")
        for v in _sec("https://www.sec.gov/files/company_tickers.json").values():
            alt.setdefault(v["ticker"].upper().replace(".", "-"), []).append(v["title"])
    except Exception as e:
        print(f"  institutions: no SEC names ({e})")
    match = Matcher(universe, known, alt)
    for sl, m in idx["inst"].items():   # pages saved before _scale() existed: rebuild the ones in thousands
        f = out_dir / f"{sl}.json"
        if m.get("acc") and f.exists() and _thousands([(h.get("t"), h["v"], h["sh"]) for h in json.loads(f.read_text()).get("h", [])[:60]], match.price):
            m["acc"] = None
    cited = idx.get("counts", {})
    order = sorted(idx["inst"].items(), key=lambda kv: (kv[1]["acc"] is not None, -sum(c for n, c in cited.items() if names.get(n) == kv[0])))
    done = 0
    for sl, m in order:
        if time.time() - start > budget_s:
            break
        if m.get("checked") and (now - datetime.fromisoformat(m["checked"])).total_seconds() < 20 * 3600 and m["acc"]:
            continue
        try:
            _, f = _filings(m["cik"])
            m["checked"] = now.isoformat(timespec="seconds")
            if not f or f[0][2] == m["acc"]:
                continue
            # the two latest filings with a real holdings table (some filers post an empty placeholder)
            got = []
            for fl in f[:4]:
                t = _infotable(m["cik"], fl[2])
                if sum(r["v"] for r in t.values()) > 0 and len(t) >= 1 and not (got and sum(r["v"] for r in t.values()) < 0.02 * sum(r["v"] for r in got[0][1].values())):
                    got.append((fl, t))
                if len(got) == 2:
                    break
            if not got:
                m["acc"] = f[0][2]; m["empty"] = True
                continue
            m.pop("empty", None)
            prev = got[1] if len(got) > 1 else (None, {})
            page = build(m["cik"], m["sec_name"], m["name"], got[0][0], prev[0], match, got[0][1], prev[1])
            page["acc"] = f[0][2]
        except Exception as e:
            print(f"  institution {sl}: {str(e)[:100]}")
            continue
        (out_dir / f"{sl}.json").write_text(json.dumps(page, separators=(",", ":")))
        m.update({"acc": page["acc"], "period": page["period"], "filed": page["filed"], "value": page["value"],
                  "count": page["count"], "top": [h["t"] or h["n"] for h in page["h"][:3]], "matched_pct": page["matched_pct"]})
        done += 1
    idx["unresolved"] = sorted(n for n, s in names.items() if not s)
    idx["updated"] = now.isoformat(timespec="seconds")
    idx_path.write_text(json.dumps(idx, separators=(",", ":")))
    cusip_path.write_text(json.dumps({k: v for k, v in known.items() if v}, separators=(",", ":"), sort_keys=True))
    ready = sum(1 for m in idx["inst"].values() if m.get("acc"))
    print(f"  institutions: {done} updated, {ready}/{len(idx['inst'])} ready, {len(idx['unresolved'])} unresolved")
    return idx
