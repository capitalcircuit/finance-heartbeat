"""Which listed company stands behind a federal contractor's name. Patterns run top to bottom, first match wins.
From/until dates = when the stock's owner held that business, so old contracts aren't credited to a later buyer.
National laboratories run by contractors (Sandia, Los Alamos, ...) are left out: the money is the lab's budget, not the company's sales.

run() writes docs/gov.json once a day from USAspending.gov (official, public domain, no key): contract dollars per company over 12 months and the latest
actions of $25M+. Defense Department contracts appear there about 90 days late, so the 12 months end at the last month that is fully published
(September alone was $53B of defense contracts in 2025: a window that misses it is not comparable)."""
import json
import re
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .util import http

API = "https://api.usaspending.gov/api/v2/search/"
KINDS = ["A", "B", "C", "D"]   # contracts (no grants, loans or framework agreements)
PAGES = 15                     # recipients per year, 100 a page: down to about $55M

_T = [  # (pattern, ticker, from, until)
    (r"^SIKORSKY", "LMT", "2015-11-06", None), (r"^SIKORSKY", "RTX", None, "2015-11-06"), (r"^LOCKHEED MARTIN", "LMT", None, None),
    (r"^(THE )?BOEING|^INSITU|^MCDONNELL DOUGLAS", "BA", None, None),
    (r"^RAYTHEON (?!LOCKHEED)", "RTX", "2020-04-03", None), (r"^COLLINS AERO|^ROCKWELL COLLINS", "RTX", "2018-11-26", None), (r"^RTX|^UNITED TECHNOLOGIES|^PRATT (& |AND )?WHIT", "RTX", None, None),
    (r"^ELECTRIC BOAT|^BATH IRON|^NATIONAL STEEL AND SHIP|^GENERAL DYNAMICS|^GULFSTREAM|^GM GDLS", "GD", None, None), (r"^CSRA", "GD", "2018-04-03", None),
    (r"^NORTHROP", "NOC", None, None), (r"^(ALLIANT TECHSYSTEMS|ORBITAL SCIENCES|ORBITAL ATK)", "NOC", "2018-06-06", None),
    (r"^HUNTINGTON INGALLS|^HII |^NEWPORT NEWS SHIP|^INGALLS", "HII", "2011-03-31", None),
    (r"^L ?3 ?HARRIS|^HARRIS CORP|^EAGLE TECHNOLOGY", "LHX", None, None), (r"^L-?3 ", "LHX", "2019-06-29", None), (r"^AEROJET", "LHX", "2023-07-28", None),
    (r"^(GENERAL ELECTRIC|GE AVIATION|GE AEROSPACE)", "GE", None, None), (r"^LEIDOS|^QTC ", "LDOS", "2013-09-27", None),
    (r"^SCIENCE APPLICATIONS", "SAIC", "2013-09-27", None), (r"^BOOZ ALLEN", "BAH", "2010-11-17", None), (r"^CACI", "CACI", None, None),
    (r"^(KBR|KELLOGG BROWN|WYLE)", "KBR", None, None), (r"^(V2X|VECTRUS|VERTEX AEROSPACE)", "VVX", "2022-07-05", None), (r"^VECTRUS|^EXELIS SYSTEMS", "VVX", "2014-09-29", None),
    (r"^AMENTUM", "AMTM", "2024-09-30", None), (r"^PARSONS", "PSN", "2019-05-08", None), (r"^FLUOR (?!MARINE|-?BWXT)", "FLR", None, None), (r"^BWX", "BWXT", "2015-07-01", None),
    (r"^OSHKOSH", "OSK", None, None), (r"^BELL (TEXTRON|HELICOPTER)|^TEXTRON|^AAI CORP", "TXT", None, None), (r"^HONEYWELL (?!FED)", "HON", None, None),
    (r"^SPACE EXPLORATION", "SPCX", None, None), (r"^PALANTIR", "PLTR", "2020-09-30", None), (r"^KRATOS", "KTOS", None, None), (r"^AEROVIRONMENT", "AVAV", None, None),
    (r"^ROCKET LAB", "RKLB", "2021-08-25", None), (r"^INTUITIVE MACHINES", "LUNR", "2023-02-13", None), (r"^MERCURY SYS", "MRCY", None, None), (r"^MOOG", "MOG-A", None, None),
    (r"^GREAT LAKES DREDGE", "GLDD", None, None), (r"^TUTOR PERINI", "TPC", None, None), (r"^GRANITE CONSTR", "GVA", None, None), (r"^JACOBS", "J", None, None), (r"^AECOM", "ACM", None, None),
    (r"^MCKESSON", "MCK", None, None), (r"^AMERISOURCEBERGEN|^CENCORA", "COR", None, None), (r"^CARDINAL HEALTH", "CAH", None, None),
    (r"^OPTUM|^UNITEDHEALTH", "UNH", None, None), (r"^HUMANA", "HUM", None, None), (r"^HEALTH NET FED", "CNC", "2016-03-24", None), (r"^EXPRESS SCRIPTS", "CI", "2018-12-20", None),
    (r"^(MAXIMUS)", "MMS", None, None), (r"^VETERANS EVALUATION", "MMS", "2021-05-28", None), (r"^EMERGENT BIO", "EBS", None, None), (r"^SIGA ", "SIGA", None, None), (r"^NOVAVAX", "NVAX", None, None),
    (r"^PFIZER", "PFE", None, None), (r"^MODERNA", "MRNA", "2018-12-07", None), (r"^MERCK SHARP", "MRK", None, None), (r"^REGENERON", "REGN", None, None), (r"^ELI LILLY|^LILLY USA", "LLY", None, None),
    (r"^GILEAD", "GILD", None, None), (r"^JANSSEN|^JOHNSON & JOHNSON", "JNJ", None, None), (r"^ABBOTT", "ABT", None, None), (r"^GLAXO", "GSK", None, None), (r"^SANOFI", "SNY", None, None),
    (r"^(ORACLE)", "ORCL", None, None), (r"^CERNER GOV", "ORCL", "2022-06-08", None), (r"^DELL ", "DELL", "2018-12-28", None), (r"^ACCENTURE", "ACN", None, None),
    (r"^INTERNATIONAL BUSINESS MACH|^IBM", "IBM", None, None), (r"^MICROSOFT", "MSFT", None, None), (r"^AMAZON WEB", "AMZN", None, None), (r"^CGI FED", "GIB", None, None), (r"^UNISYS", "UIS", None, None),
    (r"^AT ?&? ?T (CORP|MOB|ENT)|^ATT MOB", "T", None, None), (r"^VERIZON", "VZ", None, None), (r"^(LUMEN|CENTURYLINK)", "LUMN", None, None), (r"^VIASAT", "VSAT", None, None),
    (r"^FEDERAL EXPRESS|^FEDEX", "FDX", None, None), (r"^UNITED PARCEL", "UPS", None, None), (r"^VALERO", "VLO", None, None), (r"^EXXON", "XOM", None, None), (r"^BP (PROD|WEST)", "BP", None, None),
    (r"^EQUILON|^SHELL OIL", "SHEL", None, None), (r"^GEO GROUP|^THE GEO GROUP", "GEO", None, None), (r"^CORECIVIC|^CORRECTIONS CORP", "CXW", None, None), (r"^ICF ", "ICFI", None, None),
    (r"^TELEDYNE", "TDY", None, None), (r"^CURTISS", "CW", None, None), (r"^FORD MOTOR", "F", None, None), (r"^GENERAL MOTORS|^GM DEFENSE", "GM", "2010-11-18", None), (r"^CATERPILLAR", "CAT", None, None),
]
_T = [(re.compile(p), t, a, b) for p, t, a, b in _T]


def ticker(name, day="9999"):
    n = re.sub(r"\s+", " ", (name or "").upper().replace(",", " ").replace("/", " ")).strip()
    for p, t, a, b in _T:
        if p.search(n) and (a is None or day >= a) and (b is None or day < b):
            return t
    return None


def _ask(path, body):
    return json.loads(http(API + path, data=body, timeout=90))["results"]


_KEEP = set("NASA ICE IT US USA USAF USCG DOD DHS VA HHS NIH FAA CBP IRS FBI GSA SLS ISS ICPS GEOXO AI II III IV UAV UAS FY FMS API ID IDIQ COVID EPA DOE AEGIS AMRAAM JASSM GMLRS HIMARS THAAD PATRIOT JSF SATCOM GPS LEO AWACS TRICARE".split())


def _say(w):
    """The database writes descriptions in capitals: sentence case, but names, codes and part numbers stay as they are."""
    w = re.sub(r"\s+", " ", w or "").strip()
    if w == w.upper():
        w = re.sub(r"[A-Z0-9][A-Z0-9\-/.]*", lambda m: m[0] if m[0].strip(".") in _KEEP or (re.search(r"\d", m[0]) and re.search(r"[A-Z]", m[0])) or not re.search(r"[AEIOUY]", m[0]) else m[0].lower(), w)
        w = re.sub(r"(^|[.!?] )([a-z])", lambda m: m[1] + m[2].upper(), w)
    return w if len(w) <= 150 else re.sub(r"\W*\s\S*$", "", w[:148]) + "…"


def _window(today):
    """First and last day of the latest 12 months whose defense contracts are all published."""
    e = (today - timedelta(days=95)).replace(day=1) if (today - timedelta(days=94)).day != 1 else today - timedelta(days=94)
    e -= timedelta(days=1)
    return date(e.year - (e.month < 12), e.month % 12 + 1, 1), e


def _year(a, b):
    """Contract dollars per ticker between two dates."""
    a, b, out = a.isoformat(), b.isoformat(), Counter()
    for n in range(1, PAGES + 1):
        r = _ask("spending_by_category/recipient/", {"filters": {"time_period": [{"start_date": a, "end_date": b}], "award_type_codes": KINDS}, "limit": 100, "page": n})
        for x in r:
            t = ticker(x["name"], b)
            if t:
                out[t] += x["amount"] or 0
        if len(r) < 100:
            break
    return out


def _latest(days=150, floor=25e6):
    a, b = (date.today() - timedelta(days=days)).isoformat(), date.today().isoformat()
    fields = ["Award ID", "Mod", "Recipient Name", "Action Date", "Transaction Amount", "Awarding Agency", "Awarding Sub Agency", "Transaction Description"]
    out = []
    for n in range(1, 40):
        r = _ask("spending_by_transaction/", {"filters": {"time_period": [{"start_date": a, "end_date": b}], "award_type_codes": KINDS, "award_amounts": [{"lower_bound": floor}]},
                                              "fields": fields, "limit": 100, "page": n, "sort": "Transaction Amount", "order": "desc"})
        for x in r:
            t = ticker(x["Recipient Name"], x["Action Date"])
            if t and (x["Transaction Amount"] or 0) >= floor:
                out.append({"d": x["Action Date"], "t": t, "a": round(x["Transaction Amount"]), "id": x["Award ID"], "new": x["Mod"] in ("0", "", None),
                            "ag": x["Awarding Sub Agency"] or x["Awarding Agency"], "dod": x["Awarding Agency"] == "Department of Defense",
                            "w": _say(x["Transaction Description"])})
        if len(r) < 100 or (r[-1]["Transaction Amount"] or 0) < floor:
            break
    return sorted(out, key=lambda x: (x["d"], x["a"]), reverse=True)


def run(docs, max_age=20):
    docs = Path(docs)
    path, now = docs / "gov.json", datetime.now(timezone.utc)
    if path.exists():
        old = json.loads(path.read_text())
        if now - datetime.fromisoformat(old["updated"]) < timedelta(hours=max_age):
            return old
    a, b = _window(date.today())
    cur, prev, aw = _year(a, b), _year(a.replace(year=a.year - 1), a - timedelta(days=1)), _latest()
    if len(cur) < 30 or len(prev) < 30 or not aw:
        raise ValueError(f"gov contracts: unexpected answer ({len(cur)}, {len(prev)}, {len(aw)})")
    info = {}
    try:
        J = json.loads((docs / "scan.json").read_text())
        c = {k: J["cols"].index(k) for k in ("s", "n", "cap", "ps", "co")}
        info = {r[c["s"]]: (r[c["n"]], r[c["cap"]], r[c["cap"]] / r[c["ps"]] if r[c["cap"]] and r[c["ps"]] and r[c["co"]] == "United States" else None) for r in J["rows"]}
    except Exception as e:
        print("  contractors: no scan data yet:", e)
    co = []
    for t, v in cur.most_common():
        if t in info and v > 0:
            n, cap, rev = info[t]
            co.append({"t": t, "n": n, "cap": cap, "c": round(v), "p": round(prev.get(t, 0)) or None, "sh": round(v / rev * 100, 1) if rev else None})
    J = {"updated": now.isoformat(timespec="seconds"), "from": a.isoformat(), "to": b.isoformat(), "dod_to": max((x["d"] for x in aw if x["dod"]), default=None),
         "co": co, "aw": [x for x in aw if x["t"] in info][:400]}
    path.write_text(json.dumps(J, separators=(",", ":")))
    print(f"  contractors: {len(co)} companies, {len(J['aw'])} contract actions")
    return J
