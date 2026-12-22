"""Calendars (Bloomberg ERN / DVD / ECO style) and the Treasury yield curve (GC).

- Earnings and economic events: Yahoo Finance's calendars (yfinance). Until 2026-12-22 this was Nasdaq's calendar API, which
  stopped answering GitHub's servers on 2026-12-17.
- Ex-dividend dates, last year's EPS: the scanner's daily company stats (docs/scan_state.json, bot/scan.py one_stats)
- Yield curve: U.S. Treasury daily par yield curve (official), today vs ~1 month and ~1 year ago
"""
import csv
import io
import json
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from .util import http

ET = ZoneInfo("America/New_York")
TREASURY = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/"
            "{year}/all?type=daily_treasury_yield_curve&field_tdr_date_value={year}&page&_format=csv")
TENORS = ["1 Mo", "3 Mo", "6 Mo", "1 Yr", "2 Yr", "3 Yr", "5 Yr", "7 Yr", "10 Yr", "20 Yr", "30 Yr"]
# Economic events worth showing (others are noise for a US-focused site): Yahoo's region code -> name on the page
ECO_REGIONS = {"US": "United States", "EU": "Euro Zone", "CN": "China", "JP": "Japan", "GB": "United Kingdom", "DE": "Germany", "CA": "Canada"}
# Yahoo's short names -> (readable name, unit). Yahoo sends bare numbers, so a unit is only added where it is known.
US_EVENTS = {
    "FOMC Decision Fed Funds Tgt Rate": ("Fed Interest Rate Decision", "%"), "Non-Farm Payrolls": ("Nonfarm Payrolls", "K"), "Unemployment Rate": ("Unemployment Rate", "%"),
    "CPI MM, SA": ("CPI (MoM)", "%"), "CPI YY, NSA": ("CPI (YoY)", "%"), "Core CPI MM, SA": ("Core CPI (MoM)", "%"), "Core CPI YY, NSA": ("Core CPI (YoY)", "%"),
    "PPI Final Demand MM": ("PPI (MoM)", "%"), "PPI Final Demand YY": ("PPI (YoY)", "%"), "PPI exFood/Energy MM": ("Core PPI (MoM)", "%"), "PPI exFood/Energy YY": ("Core PPI (YoY)", "%"),
    "PCE Price Index MM": ("PCE Price Index (MoM)", "%"), "PCE Price Index YY": ("PCE Price Index (YoY)", "%"),
    "Core PCE Price Index MM": ("Core PCE Price Index (MoM)", "%"), "Core PCE Price Index YY": ("Core PCE Price Index (YoY)", "%"),
    "GDP Advance": ("GDP, first estimate (annual rate)", "%"), "GDP 2nd Estimate": ("GDP, second estimate (annual rate)", "%"), "GDP Final": ("GDP, final (annual rate)", "%"),
    "Retail Sales MM": ("Retail Sales (MoM)", "%"), "Retail Sales Ex-Autos MM": ("Retail Sales ex-Autos (MoM)", "%"), "Retail Control": ("Retail Sales Control Group (MoM)", "%"),
    "Initial Jobless Clm": ("Initial Jobless Claims", "K"), "Cont Jobless Clm": ("Continuing Jobless Claims", "M"),
    "Personal Income MM": ("Personal Income (MoM)", "%"), "Consumption, Adjusted MM": ("Personal Spending (MoM)", "%"),
    "Durable Goods": ("Durable Goods Orders (MoM)", "%"), "Durables Ex-Transport": ("Durable Goods ex-Transportation (MoM)", "%"),
    "Consumer Confidence": ("Consumer Confidence", ""), "U Mich Sentiment Prelim": ("Michigan Consumer Sentiment, preliminary", ""), "U Mich Sentiment Final": ("Michigan Consumer Sentiment, final", ""),
    "U Mich 1Yr Inf Prelim": ("Michigan 1-Year Inflation Expectations, preliminary", "%"), "U Mich 1Yr Inf Final": ("Michigan 1-Year Inflation Expectations, final", "%"),
    "New Home Sales-Units": ("New Home Sales", "M"), "Existing Home Sales": ("Existing Home Sales", "M"), "Pending Sales Change MM": ("Pending Home Sales (MoM)", "%"),
    "Housing Starts Number": ("Housing Starts", "M"), "Building Permits: Number": ("Building Permits", "M"), "NAHB Housing Market Indx": ("NAHB Housing Market Index", ""),
    "Industrial Production MM": ("Industrial Production (MoM)", "%"), "Capacity Utilization SA": ("Capacity Utilization", "%"), "Business Inventories MM": ("Business Inventories (MoM)", "%"),
    "NY Fed Manufacturing": ("NY Empire State Manufacturing Index", ""), "Philly Fed Business Indx": ("Philadelphia Fed Manufacturing Index", ""),
    "KC Fed Manufacturing": ("Kansas City Fed Manufacturing Index", ""), "Rich Fed Comp. Index": ("Richmond Fed Manufacturing Index", ""), "Dallas Fed Mfg Bus Idx": ("Dallas Fed Manufacturing Index", ""),
    "ISM Manufacturing PMI": ("ISM Manufacturing PMI", ""), "ISM N-Mfg PMI": ("ISM Services PMI", ""), "Leading Index Chg MM": ("Leading Index (MoM)", "%"),
    "EIA Wkly Crude Stk": ("EIA Crude Oil Inventories, weekly change", "M"), "MBA 30-Yr Mortgage Rate": ("MBA 30-Year Mortgage Rate", "%"),
    "Import Prices MM": ("Import Prices (MoM)", "%"), "Export Prices MM": ("Export Prices (MoM)", "%"), "JOLTS Job Openings": ("JOLTS Job Openings", "M"),
}
US_FIRST = re.compile(r"^(Fed Interest|Nonfarm|Unemployment|CPI|Core CPI|PCE|Core PCE|PPI|GDP|Retail Sales \(|Initial Jobless|ISM)")
ABROAD_INDEX = re.compile(r"\b(PMI|ZEW|Ifo|GfK|Sentiment|Confidence)\b", re.I)


def _days(n):
    """The next n weekdays starting today (US/Eastern date is close enough for a calendar)."""
    d, out = datetime.now(ZoneInfo("America/New_York")).date(), []
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def _pages(fetch, most=15):
    """All rows of a Yahoo calendar (it hands out 100 at a time)."""
    out = []
    for i in range(most):
        df = fetch(limit=100, offset=100 * i)
        rows = df.reset_index().to_dict("records")
        out += rows
        if len(rows) < 100:
            break
    return out


def _val(v):
    return None if v is None or v != v else v     # NaN -> None


def _when(v):
    return v.to_pydatetime().astimezone(ET)


def _earnings(cal, days, known, U, st):
    out, seen = [], set()
    for r in _pages(lambda **k: cal.get_earnings_calendar(market_cap=3e8, filter_most_active=False, **k)):
        s, cap = (_val(r.get("Symbol")) or "").strip(), _val(r.get("Marketcap"))
        if _val(r.get("Event Start Date")) is None or s in seen or not (s in known or s in U and (cap or 0) >= 2e9):
            continue  # Yahoo also lists foreign over-the-counter shares: only stocks on our list
        d, x = _when(r["Event Start Date"]).date().isoformat(), st.get(s) or {}
        if d not in days:
            continue
        seen.add(s)
        usd = x.get("cur") in (None, "USD")       # foreign companies' estimates are in their own currency
        # the same quarter a year earlier ended about a year plus the reporting delay before this report
        lag = (date.fromisoformat(d) - datetime.fromtimestamp(x["yq"], timezone.utc).date()).days if x.get("yq") else None
        q = re.match(r"(Q[1-4]|H[12]|FY) (\d{4})", _val(r.get("Event Name")) or "")
        out.append({"date": d, "symbol": s, "name": (_val(r.get("Company")) or "")[:90], "cap": cap,
                    "time": {"BMO": "Before open", "AMC": "After close"}.get(r.get("Timing"), "Time not set"),
                    "eps_est": _val(r.get("EPS Estimate")) if usd else None, "eps_last_year": x.get("ye") if usd and lag is not None and 368 <= lag <= 465 else None,
                    "quarter": f"{q[1]} {q[2]}" if q else "", "n_est": None})
    by = {d: sorted((e for e in out if e["date"] == d), key=lambda e: -(e["cap"] or 0))[:40] for d in days}
    return [e for d in days for e in by[d]]


def _dividends(days, known, U, st):
    out = []
    for s, x in st.items():
        d = datetime.fromtimestamp(x["xd"], timezone.utc).date().isoformat() if x.get("xd") else None
        if d in days and s in U:
            pay = datetime.fromtimestamp(x["pd"], timezone.utc).date() if x.get("pd") else None
            out.append({"date": d, "symbol": s, "name": U[s][0], "amount": x.get("ld") if x.get("ldd") == x["xd"] else None, "annual": x.get("dr"),
                        "pay": f"{pay.month}/{pay.day}/{pay.year}" if pay and pay.isoformat() >= d else None, "known": s in known})
    # companies we track first, then the rest
    return [e for d in days for e in sorted((e for e in out if e["date"] == d), key=lambda x: (not x["known"], x["symbol"]))[:40]]


def _event(region, raw):
    """(readable name, unit) or None to leave the event out."""
    n = re.sub(r"\s+", " ", raw.replace("*", "")).strip()
    if region == "US":
        return US_EVENTS.get(n)
    m = re.search(r"\)?\s?\b(MM|YY|QQ)\b", n)
    if m:
        return re.sub(r"\s+", " ", re.sub(r"\s?\b(MM|YY|QQ|SA|NSA)\b", "", n)).strip(" ,") + {"MM": " (MoM)", "YY": " (YoY)", "QQ": " (QoQ)"}[m[1]], "%"
    if re.search(r"(Bank|Refinancing|Deposit|Unemployment|Jobless|Interest|Prime|Policy)\b.*\bRate\b", n) and "Chg" not in n:
        return n, "%"
    return (n, "") if ABROAD_INDEX.search(n) else None


def _economy(cal, days):
    out, seen = [], set()
    for r in _pages(lambda **k: cal.get_economic_events_calendar(**k)):
        reg = r.get("Region")
        ev = _event(reg, _val(r.get("Event")) or "") if reg in ECO_REGIONS and _val(r.get("Event Time")) is not None else None
        if not ev:
            continue
        t = _when(r["Event Time"]); d = t.date().isoformat()
        if d not in days or (d, reg, ev[0]) in seen:
            continue
        seen.add((d, reg, ev[0]))
        num = lambda v: None if _val(v) is None else f"{v:,.2f}".rstrip("0").rstrip(".") + ev[1]
        out.append({"date": d, "et": f"{t:%H:%M}", "country": ECO_REGIONS[reg], "event": ev[0],
                    "actual": num(r.get("Actual")), "consensus": num(r.get("Expected")), "previous": num(r.get("Revised")) or num(r.get("Last"))})
    res = []
    for d in days:
        us = sorted((e for e in out if e["date"] == d and e["country"] == "United States"), key=lambda e: (not US_FIRST.search(e["event"]), e["et"]))[:30]
        res += sorted(us, key=lambda e: (e["et"], not US_FIRST.search(e["event"]))) + sorted((e for e in out if e["date"] == d and e["country"] != "United States"), key=lambda e: e["et"])[:12]
    return res


def calendars(known_symbols, days=5, docs=None, state=None):
    """state["calendar"] keeps the last good answer: a part that can't be read shows that instead of going empty."""
    import yfinance as yf
    ds = [d.isoformat() for d in _days(days)]
    known, old = set(known_symbols), (state or {}).get("calendar") or {}
    try:
        S = json.loads((Path(docs or "docs") / "scan_state.json").read_text())
    except Exception as e:
        print(f"  calendar: no scanner data ({e})"); S = {}
    U, st = S.get("u") or {}, S.get("st") or {}
    cal = yf.Calendars(start=ds[0], end=(date.fromisoformat(ds[-1]) + timedelta(days=1)).isoformat())
    out = {"days": ds}
    for k, fn in (("earnings", lambda: _earnings(cal, ds, known, U, st)), ("dividends", lambda: _dividends(ds, known, U, st)), ("economy", lambda: _economy(cal, ds))):
        try:
            out[k], note = fn(), ""
            if not out[k] and k != "dividends":
                raise RuntimeError("no rows")
        except Exception as e:
            out[k], note = [r for r in old.get(k) or [] if r.get("date") in ds], f" (kept from before: {str(e)[:80]})"
        print(f"  calendar: {len(out[k])} {k}{note}")
    if state is not None:
        state["calendar"] = out
    return out


def yield_curve():
    """{"tenors": [...], "curves": [{"label": "Today", "date": "...", "y": [...]}, ...]} from Treasury.gov."""
    rows = []
    this_year = datetime.now(ZoneInfo("America/New_York")).year
    for year in (this_year - 1, this_year):
        try:
            text = http(TREASURY.format(year=year), timeout=30, retries=2).decode("utf-8-sig")
        except Exception as e:
            print(f"  treasury {year} failed: {e}")
            continue
        for r in csv.DictReader(io.StringIO(text)):
            try:
                d = datetime.strptime(r["Date"], "%m/%d/%Y").date()
            except (KeyError, ValueError):
                continue
            rows.append((d, [float(r[t]) if r.get(t) not in (None, "") else None for t in TENORS]))
    if not rows:
        return {}
    rows.sort()
    latest = rows[-1]

    def back(days):
        target = latest[0] - timedelta(days=days)
        older = [r for r in rows if r[0] <= target]
        return older[-1] if older else None

    curves = [("Today", latest), ("1 month ago", back(30)), ("1 year ago", back(365))]
    prev = [("1 day", rows[-2] if len(rows) > 1 else None), ("1 week", back(7)), ("1 month", back(30)), ("3 months", back(91)), ("This year", next((r for r in reversed(rows) if r[0].year < latest[0].year), None)), ("1 year", back(365))]
    pack = lambda L: [{"label": l, "date": r[0].isoformat(), "y": r[1]} for l, r in L if r]
    return {"tenors": TENORS, "curves": pack(curves), "back": pack(prev)}
