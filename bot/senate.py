"""Stock trades of U.S. senators from the Senate's own disclosure site (efdsearch.senate.gov).
The site asks every visitor to accept the legal limits on using the reports (5 U.S.C. 13107: no commercial use other than by news and communications
media for dissemination to the general public, no credit ratings, no soliciting money). The owner of this site read that and approved accepting it on
2026-12-13; each session sends the same form. Checked at most once an hour, one request at a time. If the site refuses us, we stop: no workarounds."""
import html
import http.cookiejar
import json
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta

BASE = "https://efdsearch.senate.gov"
UA = "FinanceHeartbeat/1.0 research-bot"
PAUSE = 1.0
TYPE = {"Purchase": "BUY", "Sale (Full)": "SELL", "Sale (Partial)": "SELL", "Sale": "SELL", "Exchange": "EXCHANGE"}
OWNER = {"Spouse": "Spouse", "Joint": "Joint", "Child": "Child", "Dependent Child": "Child"}
KINDS = {"Stock"}   # shares and funds; options and bonds would be misread as buying or selling the stock


class Site:
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))
        self.op.addheaders = [("User-Agent", UA)]
        page = self.get("/search/home/")
        tok = re.search(r'csrfmiddlewaretoken" value="([^"]+)', page)
        if not tok:
            raise RuntimeError("Senate site: no agreement form")
        self.get("/search/home/", {"prohibition_agreement": "1", "csrfmiddlewaretoken": tok[1]})
        self.tok = next((c.value for c in self.jar if c.name == "csrftoken"), tok[1])

    def get(self, path, data=None, headers=None):
        time.sleep(PAUSE)
        r = urllib.request.Request(BASE + path, urllib.parse.urlencode(data).encode() if data else None, {"Referer": BASE + "/search/home/", **(headers or {})})
        with self.op.open(r, timeout=45) as x:
            return x.read().decode("utf-8", "replace")

    def reports(self, days):
        """Senators' (and former senators') periodic transaction reports, oldest first: [{id, name, filed, path, title}]."""
        out, start = [], 0
        since = (datetime.now() - timedelta(days=days)).strftime("%m/%d/%Y 00:00:00")
        while True:
            j = json.loads(self.get("/search/report/data/", {"draw": "1", "start": start, "length": "100", "report_types": "[11]", "filer_types": "[1, 5]", "submitted_start_date": since,
                                    "submitted_end_date": "", "candidate_state": "", "senator_state": "", "office_id": "", "first_name": "", "last_name": "", "csrfmiddlewaretoken": self.tok},
                                    {"X-CSRFToken": self.tok, "X-Requested-With": "XMLHttpRequest", "Referer": BASE + "/search/"}))
            for first, last, shown, link, filed in j["data"]:
                m = re.search(r'href="(/search/view/(ptr|paper)/([0-9a-f-]+)/)"[^>]*>([^<]*)', link)
                if m:
                    if ", " in shown:   # some former senators are only called "Former Senator" here: then the filer's own name fields
                        last, _, first = re.sub(r"\s*\(.*\)$", "", shown).partition(", ")
                    out.append({"id": "S" + m[3], "name": _name(first, last), "filed": datetime.strptime(filed, "%m/%d/%Y").date().isoformat(),
                                "path": m[1], "paper": m[2] == "paper", "title": html.unescape(m[4])})
            start += 100
            if start >= j["recordsFiltered"] or not j["data"]:
                return sorted(out, key=lambda r: r["filed"])


def _name(first, last):
    """('A. Mitchell Jr.', 'McConnell') -> the name people know."""
    suf = re.search(r",? (Jr|Sr|II|III)\.?$", first)
    n = f"{first[:suf.start()] if suf else first} {last}{' ' + suf[1] + ('.' if suf[1] in ('Jr', 'Sr') else '') if suf else ''}".strip()
    return {"A. Mitchell McConnell Jr.": "Mitch McConnell", "James Conley Justice II": "Jim Justice", "Bernardo Moreno": "Bernie Moreno", "James E. Banks": "Jim Banks"}.get(n, n)


FORMER = {"Markwayne Mullin": "OK", "Alan Armstrong": "OK", "Marco Rubio": "FL", "Thomas R. Carper": "DE"}


def _states():
    """{last name, or first + last name when two share it: state} of sitting senators, from senate.gov."""
    r = urllib.request.Request("https://www.senate.gov/general/contact_information/senators_cfm.xml", headers={"User-Agent": UA})
    s = urllib.request.urlopen(r, timeout=30).read().decode("utf-8", "replace")
    tag = lambda m, t: html.unescape((re.search(rf"<{t}>(.*?)</{t}>", m, re.S) or [0, ""])[1]).strip()
    L = [(tag(m, "first_name"), tag(m, "last_name"), tag(m, "state")) for m in re.findall(r"<member>(.*?)</member>", s, re.S)]
    dup = {b for _, b, _ in L if sum(x[1] == b for x in L) > 1}
    return {f"{a} {b}" if b in dup else b: st for a, b, st in L}


def trades(page, r, state=""):
    low = lambda a: int(re.sub(r"\D", "", re.findall(r"\$[\d,]+", a)[0])) if "$" in a else 0
    out = []
    for tr in re.findall(r"<tr>(.*?)</tr>", page, re.S):
        raw = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(raw) < 8:
            continue
        c = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip() for x in raw]
        if c[5] not in KINDS or c[6] not in TYPE:
            continue
        asset = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<div.*", "", raw[4], flags=re.S)))).strip()
        # the ticker column can be empty with the ticker in the name: "AAPL - Apple Inc.", "Electronic Arts Inc. (EA)", "WBD"
        tick = re.match(r"([A-Z][A-Z0-9.\-]{0,6})\b", c[3]) or re.match(r"([A-Z]{1,5}) ?- ", asset) or re.search(r"\(([A-Z]{1,5})\)$", asset) or re.fullmatch(r"([A-Z]{2,5})", asset)
        if not tick or c[6] == "Exchange":
            continue
        out.append({"chamber": "Senate", "politician": r["name"], "district": state, "owner": OWNER.get(c[2], "Self"), "ticker": tick[1], "asset": asset[:90], "type": TYPE[c[6]],
                    "date": datetime.strptime(c[1], "%m/%d/%Y").date().isoformat(), "filed": r["filed"], "amount": c[7], "amount_low": low(c[7]), "url": BASE + r["path"]})
    return out


def fetch(seen, days=30, max_new=40):
    """Trades in reports not in `seen` (ids are added to it). Paper reports are scans and can't be read; they are only counted."""
    fetch.refused = False
    site, new, paper, read, where = Site(), [], 0, 0, None
    for r in [r for r in site.reports(days) if r["id"] not in seen][:max_new]:
        if r["paper"]:
            paper += 1; seen.add(r["id"]); continue
        if where is None:
            try:
                where = _states()
            except Exception as e:
                print(f"  senators' states: {e}"); where = {}
        try:
            last = re.sub(r",? (Jr|Sr|III|II)\.?$", "", r["name"])
            rows = trades(site.get(r["path"]), r, FORMER.get(r["name"]) or next((st for n, st in where.items() if (" " + last).endswith(" " + n)), ""))
        except Exception as e:
            if getattr(e, "code", 0) in (401, 403, 429):   # refused: stop asking, keep what was read; congress.fetch waits a day
                print(f"  senate: refused ({e.code}), stopping"); fetch.refused = True; break
            print(f"  senate report {r['id']} skipped: {e}"); continue
        if "amend" in r["title"].lower():   # an amended report repeats the trades of the first one
            k = lambda t: (t["politician"], t["ticker"], t["date"], t["type"], t["amount"], t["owner"])
            have = {k(t) for t in new}
            rows = [{**t, "am": 1} for t in rows if k(t) not in have]
        new += rows; read += 1; seen.add(r["id"])
    print(f"  senate: {read} reports read, {paper} on paper (not readable), {len(new)} stock trades")
    return new
