"""Politician stock trades from OFFICIAL U.S. House disclosures (free, public, no login); the Senate part is in senate.py.

Source: Clerk of the House periodic transaction reports (PTRs) - disclosures-clerk.house.gov
The STOCK Act allows up to 45 days to disclose, so trades are always somewhat delayed.
"""
import io
import re
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timedelta

from . import senate
from .util import http


def clean_name(n):
    """House filings put the title in the middle: 'John J Mr McGuire' -> 'John J McGuire' (for display; stored names are unchanged)."""
    n = re.sub(r",?\s*\b(?:MD|M\.D\.|FACS|DDS|PhD|DVM)\b,?", "", re.sub(r"\b(?:Mr|Mrs|Ms|Dr|Hon)\.? (?=\S)", "", n or ""), flags=re.I)
    n = re.sub(r"\b(\w+)( \1)+\b", r"\1", re.sub(r"\s+", " ", n)).strip()   # "Scott Scott Franklin"
    n = re.sub(r"(?<= )([A-Z])(?= )", r"\1.", n)
    return {"Robert For Onder": "Robert Onder"}.get(n, n)


def canonical(trades):
    """{name as filed: one name per person}: 'John J Mr McGuire' and 'John McGuire' (same state) are the same member."""
    G = {}
    for t in trades:
        c = clean_name(t.get("politician"))
        w = re.sub(r",? (Jr|Sr|II|III|IV)\.?$", "", c).split()
        if w:
            G.setdefault((w[0], w[-1], (t.get("district") or "")[:2]), {})[t["politician"]] = c
    return {raw: min(g.values(), key=lambda c: (len(c), c)) for g in G.values() for raw in g}


HOUSE_ZIP = "https://disclosures-clerk.house.gov/public_disc/financial-pdfs/{y}FD.zip"
HOUSE_PDF = "https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/{y}/{doc}.pdf"
TYPE = {"P": "BUY", "S": "SELL", "S (PARTIAL)": "SELL", "E": "EXCHANGE"}
OWNER = {"SP": "Spouse", "JT": "Joint", "DC": "Child", "": "Self"}

STATUS = re.compile(r"F\s*(?:iling)?\s*S\s*(?:tatus)?\s*:\s*(\w+)")   # "F S: New", "Amended" or "Deleted" under each trade

# One transaction line in an electronically filed House PTR, e.g.
# "SP Apple Inc. - Common Stock (AAPL) [ST] P 11/15/2026 11/18/2026 $1,001 - $15,000"; a long name can push "(AAPL) [ST]" to its own line (missed until 2026-12-14)
ROW = re.compile(
    r"(?:(SP|JT|DC)\s+)?(?P<asset>[^\n$]{2,160}?)\s*\((?P<ticker>[A-Z][A-Z0-9.\-]{0,6})\)\s*"
    r"\[(?P<atype>[A-Z]{2})\]\s*(?P<type>S \(partial\)|P|S|E)\s+"
    r"(?P<date>\d{2}/\d{2}/\d{4})\s*(?P<notif>\d{2}/\d{2}/\d{4})\s*"
    r"(?P<amt>Over \$[\d,]+|\$[\d,]+\s*-\s*\$[\d,]+|\$[\d,]+)", re.S)


# a trade can be cut by the end of a page: the page's heading lands inside it, and the name's last line with the ticker comes after the dates and the amount
HEAD = re.compile(r"\s*(?:Filing ID #\d+\s*)?ID\s+Owner\s+Asset\s+Transaction\s*Type\s*Date\s+Notification\s*Date\s*Amount\s+Cap\.\s*Gains\s*>\s*\$200\?")
CUT = re.compile(r"(?P<row>(?:S \(partial\)|P|S|E)\s+\d{2}/\d{2}/\d{4}\s*\d{2}/\d{2}/\d{4}\s*(?:Over \$[\d,]+|\$[\d,]+\s*-\s*\$[\d,]+|\$[\d,]+(?:\s*-)?))\s*\n"
                 r"(?P<rest>(?:(?!F\s*S\s*:)[^\n$]*\n?){1,3}?\([A-Z][A-Z0-9.\-]{0,6}\)\s*\[[A-Z]{2}\])(?P<top>\s*\$[\d,]+)?(?=\s*F\s*S\s*:)")


def joined(text):
    return CUT.sub(lambda m: f"{m['rest']} {m['row']} {(m['top'] or '').strip()}", HEAD.sub("", text.replace("\x00", "")))


def _amount_low(a):
    nums = [int(n.replace(",", "")) for n in re.findall(r"\$([\d,]+)", a or "")]
    return nums[0] if nums else 0


def filings(days):
    now = datetime.now()
    cutoff = now - timedelta(days=days)
    out = []
    for year in range(cutoff.year, now.year + 1):
        z = zipfile.ZipFile(io.BytesIO(http(HOUSE_ZIP.format(y=year), timeout=60)))
        root = ET.fromstring(z.read(f"{year}FD.xml"))
        for m in root.findall("Member"):
            if m.findtext("FilingType") != "P":
                continue
            filed = datetime.strptime(m.findtext("FilingDate"), "%m/%d/%Y")
            if filed < cutoff:
                continue
            out.append({"id": "H" + m.findtext("DocID"), "doc": m.findtext("DocID"), "year": year,
                        "name": " ".join(filter(None, [m.findtext("First"), m.findtext("Last")])),
                        "district": m.findtext("StateDst") or "", "filed": filed.date().isoformat()})
    out.sort(key=lambda f: f["filed"], reverse=True)
    return out


def trades(f):
    from pypdf import PdfReader  # installed by the GitHub Actions workflow
    url = HOUSE_PDF.format(y=f["year"], doc=f["doc"])
    pdf = PdfReader(io.BytesIO(http(url, timeout=60)))
    return parse("\n".join((p.extract_text() or "") for p in pdf.pages), f, url)


def parse(text, f, url):
    text, out = joined(text), []
    found = list(ROW.finditer(text))
    for i, m in enumerate(found):
        st = STATUS.search(text, m.end(), found[i + 1].start() if i + 1 < len(found) else len(text))
        st = (st[1] if st else "New").lower()
        out.append({
            "chamber": "House", "politician": f["name"], "district": f["district"],
            "owner": OWNER.get(m.group(1) or "", m.group(1)), "ticker": m.group("ticker"),
            "asset": re.sub(r"\s+", " ", m.group("asset")).strip(" -")[:70],
            "type": TYPE.get(m.group("type").upper(), m.group("type")),
            "date": datetime.strptime(m.group("date"), "%m/%d/%Y").date().isoformat(),
            "filed": f["filed"], "amount": re.sub(r"\s+", " ", m.group("amt")),
            "amount_low": _amount_low(m.group("amt")), "url": url, **({"am": 1} if st == "amended" else {"del": 1} if st == "deleted" else {}),
        })
    return out


def fetch(state, days=30, max_new=40):
    """New politician trades since last run; keeps a 120-day rolling log in state."""
    seen = set(state.get("seen_congress", []))
    new, parsed, scanned = [], 0, 0
    try:
        for f in [f for f in filings(days) if f["id"] not in seen][:max_new]:
            scanned += 1
            try:
                t = trades(f)
                new += t
                parsed += bool(t)
                seen.add(f["id"])
            except Exception as e:
                print(f"  house PTR {f['doc']} skipped: {e}")
    except Exception as e:
        print(f"  house index failed: {e}")
    # the Senate, at most once an hour; the first time four months, so the recent lists start complete (and those aren't announced as new)
    old_senate = []
    if datetime.now().timestamp() - state.get("senate_at", 0) > 3300:
        first = "senate_at" not in state
        try:
            s = senate.fetch(seen, 120 if first else days, 80 if first else max_new)
            state["senate_at"] = int(datetime.now().timestamp())
            if first:
                old_senate = s
            else:
                new += s
            if senate.fetch.refused:
                state["senate_at"] += 86400
        except Exception as e:
            print(f"  senate skipped: {e}")
            if not first:   # try again in an hour; if the site refused us, in a day
                state["senate_at"] = int(datetime.now().timestamp()) + (86400 if getattr(e, "code", 0) in (401, 403, 429) else 0)
    print(f"  congress: {scanned} new filings, {parsed} with readable trades, {len(new)} trades")

    state["seen_congress"] = sorted(seen)[-5000:]
    cutoff = (datetime.now() - timedelta(days=120)).date().isoformat()
    if state.get("congress_v") != 2:   # 2026-12-14: 28% of House trades had been missed (see ROW); the repaired history replaces the running list once
        import json
        from pathlib import Path
        state["congress_log"] = json.loads((Path(__file__).resolve().parent.parent / "data" / "congress_history.json").read_text())
        state["congress_v"] = 2
    log = [t for t in state.get("congress_log", []) if t["filed"] >= cutoff]
    for t in new + old_senate:
        if t.get("am") or t.get("del"):
            log = corrected(log, t)
        if not t.get("del"):
            log.append(t)
    state["congress_log"] = log
    new.sort(key=lambda t: (-t["amount_low"], t["date"]))
    return new, state["congress_log"]


# ---------- two-year history + politician portfolios ----------
HIST_DAYS = 730


def _mid(a):
    nums = [int(n.replace(",", "")) for n in re.findall(r"\$([\d,]+)", a or "")]
    if len(nums) >= 2:
        return (nums[0] + nums[1]) / 2
    return nums[0] * 1.5 if nums else 0  # "Over $X"


def history(new, path):
    """Append new trades to data/congress_history.json (deduplicated, last 2 years by trade date)."""
    import json
    from pathlib import Path
    path = Path(path)
    h = json.loads(path.read_text()) if path.exists() else []
    key = lambda t: (t["url"], t["ticker"], t["date"], t["type"], t["amount"], t["owner"])
    have = {key(t) for t in h}
    same = lambda t: (t["politician"], t["ticker"], t["date"], t["type"], t["amount"], t["owner"])
    known = {same(t) for t in h}   # an amended Senate report ("am") repeats the first one
    for t in new:
        if key(t) in have or (t.get("am") and same(t) in known):
            continue
        if t.get("am") or t.get("del"):   # a correction replaces the trade it corrects; a deletion only removes it
            h = corrected(h, t)
        if not t.get("del"):
            h.append(t)
    cut = (datetime.now() - timedelta(days=HIST_DAYS)).date().isoformat()
    h = sorted((t for t in h if t["date"] >= cut), key=lambda t: (t["filed"], t["date"]), reverse=True)
    path.write_text(json.dumps(h, separators=(",", ":")))
    return h


def corrected(h, t):
    """The history without the older version of trade `t` (same member, stock, day, side and owner, in another report; the closest amount when there are several)."""
    old = [x for x in h if x["url"] != t["url"] and all(x.get(k) == t.get(k) for k in ("politician", "ticker", "date", "type", "owner"))]
    if not old:
        return h
    gone = min(old, key=lambda x: abs(x["amount_low"] - t["amount_low"]))
    return [x for x in h if x is not gone]


def backfill(path, days=HIST_DAYS, workers=6):
    """One-off: parse every House PTR of the last `days` into the history file."""
    import json
    from concurrent.futures import ThreadPoolExecutor
    from pathlib import Path
    path = Path(path)
    h = json.loads(path.read_text()) if path.exists() else []
    done = {t["url"] for t in h}
    todo = [f for f in filings(days) if HOUSE_PDF.format(y=f["year"], doc=f["doc"]) not in done]
    print(f"  backfill: {len(todo)} filings to read")

    def one(f):
        try:
            return trades(f)
        except Exception:
            return []
    with ThreadPoolExecutor(workers) as ex:
        got = [t for lst in ex.map(one, todo) for t in lst]
    return history(got, path)


def _slug(n):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", n.lower())).strip("-")


def portfolios(hist, out_path, max_age_h=20):
    """docs/congress.json: per politician, disclosed trades and an ESTIMATED position per ticker
    (net of disclosed buys minus sells at range midpoints), plus each stock's move since the trade."""
    import json
    from pathlib import Path
    import yfinance as yf
    out_path = Path(out_path)
    if out_path.exists():
        old = json.loads(out_path.read_text())
        age = (datetime.now() - datetime.fromisoformat(old["updated"])).total_seconds() / 3600
        if age < max_age_h and old.get("n") == len(hist) and old.get("v") == 4:
            return old
    who = canonical(hist)
    hist = [{**t, "politician": who.get(t["politician"], t["politician"]), "ticker": (t.get("ticker") or "").replace(".", "-")} for t in hist]  # BRK.B -> BRK-B (Yahoo + our links)
    tick = sorted({t["ticker"] for t in hist if t.get("ticker") and t.get("asset_type", "ST") == "ST"})
    px = {}
    if tick:
        df = yf.download(tick, period="2y", interval="1d", group_by="ticker", progress=False, auto_adjust=True, threads=True)
        for s in tick:
            try:
                c = df[s]["Close"].dropna() if len(tick) > 1 else df["Close"].dropna()
                if len(c):
                    px[s] = c
            except KeyError:
                pass

    def ret(s, d):
        c = px.get(s)
        if c is None:
            return None
        before = c[c.index.strftime("%Y-%m-%d") <= d]
        if not len(before):
            return None
        return round((float(c.iloc[-1]) / float(before.iloc[-1]) - 1) * 100, 2)

    people = {}
    for t in hist:
        p = people.setdefault(t["politician"], {"name": t["politician"], "slug": _slug(t["politician"]), "district": t.get("district", ""),
                                                "chamber": t.get("chamber", "House"), "trades": 0, "buys": 0, "sells": 0,
                                                "vol": 0.0, "last": "", "pos": {}})
        m = _mid(t["amount"])
        p["trades"] += 1
        p["vol"] += m
        p["last"] = max(p["last"], t["filed"])
        if t["type"] not in ("BUY", "SELL"):
            continue
        p["buys" if t["type"] == "BUY" else "sells"] += 1
        q = p["pos"].setdefault(t["ticker"], {"t": t["ticker"], "a": t.get("asset", "")[:90], "net": 0.0, "b": 0, "s": 0, "first": t["date"], "last": t["date"]})
        q["net"] += m if t["type"] == "BUY" else -m
        q["b" if t["type"] == "BUY" else "s"] += 1
        q["first"], q["last"] = min(q["first"], t["date"]), max(q["last"], t["date"])
    rows = []
    for p in people.values():
        pos = sorted(p.pop("pos").values(), key=lambda q: -abs(q["net"]))
        for q in pos:
            q["net"] = round(q["net"])
            q["chg"] = ret(q["t"], q["first"])
            q["px"] = round(float(px[q["t"]].iloc[-1]), 2) if q["t"] in px else None
        p["pos"] = pos[:80]
        p["est"] = round(sum(q["net"] for q in pos if q["net"] > 0))
        p["vol"] = round(p["vol"])
        rows.append(p)
    rows.sort(key=lambda p: -p["vol"])
    trades = [{"p": t["politician"], "t": t["ticker"], "a": t.get("asset", "")[:90], "ty": t["type"], "d": t["date"], "f": t["filed"],
               "amt": t["amount"], "o": t.get("owner", ""), "u": (re.search(r"ptr-pdfs/(\d+/\d+)\.pdf", t.get("url") or "") or re.search(r"senate\.gov/search/view/(ptr/[0-9a-f-]+)", t.get("url") or "") or [0, None])[1], "r": ret(t["ticker"], t["date"]) if t["type"] == "BUY" else None, **({"am": 1} if t.get("am") else {})} for t in hist]
    out = {"updated": datetime.now().isoformat(timespec="seconds"), "v": 4, "n": len(hist), "people": rows, "trades": trades}
    out_path.write_text(json.dumps(out, separators=(",", ":")))
    print(f"  congress portfolios: {len(rows)} members, {len(hist)} trades, {len(px)} priced tickers")
    return out
