"""Calendars (Bloomberg ERN / DVD / ECO style) and the Treasury yield curve (GC), from free official/public sources.

- Earnings, dividends and economic events: Nasdaq's public calendar API, next few trading days
- Yield curve: U.S. Treasury daily par yield curve (official), today vs ~1 month and ~1 year ago
"""
import csv
import io
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from .util import http

NASDAQ = "https://api.nasdaq.com/api/calendar/{kind}?date={day}"
HDR = {"Accept": "application/json, text/plain, */*", "Accept-Language": "en-US,en;q=0.9", "Origin": "https://www.nasdaq.com", "Referer": "https://www.nasdaq.com/"}
TREASURY = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/"
            "{year}/all?type=daily_treasury_yield_curve&field_tdr_date_value={year}&page&_format=csv")
TENORS = ["1 Mo", "3 Mo", "6 Mo", "1 Yr", "2 Yr", "3 Yr", "5 Yr", "7 Yr", "10 Yr", "20 Yr", "30 Yr"]
# Economic events worth showing (others are noise for a US-focused site)
ECO_COUNTRIES = {"United States", "Euro Zone", "China", "Japan", "United Kingdom", "Germany", "Canada"}


def _money(s):
    s = (s or "").replace("$", "").replace(",", "").strip()
    neg = s.startswith("(") and s.endswith(")")
    try:
        v = float(s.strip("()"))
    except ValueError:
        return None
    return -v if neg else v


def _days(n):
    """The next n weekdays starting today (US/Eastern date is close enough for a calendar)."""
    d, out = datetime.now(ZoneInfo("America/New_York")).date(), []
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def _get(kind, day):
    try:
        j = json.loads(http(NASDAQ.format(kind=kind, day=day.isoformat()), headers=HDR, timeout=25, retries=2))
    except Exception as e:
        print(f"  nasdaq {kind} {day} failed: {e}")
        return []
    d = j.get("data") or {}
    return d.get("rows") or (d.get("calendar") or {}).get("rows") or []


def _earnings(day, known):
    out = []
    for r in _get("earnings", day):
        cap = _money(r.get("marketCap"))
        if not r.get("symbol") or (cap or 0) < 2e9 and r["symbol"] not in known:
            continue  # skip micro-caps unless we track them
        out.append({"date": day.isoformat(), "symbol": r["symbol"], "name": (r.get("name") or "")[:90], "cap": cap,
                    "time": {"time-pre-market": "Before open", "time-after-hours": "After close"}.get(r.get("time"), "Time not set"),
                    "eps_est": _money(r.get("epsForecast")), "eps_last_year": _money(r.get("lastYearEPS")),
                    "quarter": r.get("fiscalQuarterEnding"), "n_est": r.get("noOfEsts")})
    return sorted(out, key=lambda x: -(x["cap"] or 0))[:40]


def _dividends(day, known):
    out = []
    for r in _get("dividends", day):
        sym = r.get("symbol")
        if not sym:
            continue
        out.append({"date": day.isoformat(), "symbol": sym, "name": (r.get("companyName") or "")[:90],
                    "amount": r.get("dividend_Rate"), "annual": r.get("indicated_Annual_Dividend"),
                    "pay": r.get("payment_Date"), "record": r.get("record_Date"), "known": sym in known})
    # companies we track first, then the rest
    return sorted(out, key=lambda x: (not x["known"], x["symbol"]))[:40]


def _eco_shift(today):
    """Nasdaq files each economic event under the day AFTER it happens (seen 2026-12: jobless claims on Friday, 3-month bill
    auctions on Tuesday, Baker Hughes rig counts on Saturday). Checked on every run from last week's fixed-weekday
    events, so the dates stay right if Nasdaq ever corrects it. Returns 1 (late by a day) or 0."""
    fixed = {"Initial Jobless Claims": 3, "3-Month Bill Auction": 0, "U.S. Baker Hughes Oil Rig Count": 4}   # usual weekday, Monday = 0
    days = [today - timedelta(days=k) for k in range(1, 8)]
    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(lambda d: _get("economicevents", d), days))
    late = ontime = 0
    for d, rs in zip(days, rows):
        for name, wd in fixed.items():
            if any((r.get("eventName") or "").strip() == name for r in rs):
                late += d.weekday() == (wd + 1) % 7
                ontime += d.weekday() == wd
    if not late and not ontime:
        print("  economic calendar: couldn't confirm the day shift, assuming 1")
    return 0 if ontime > late else 1


def _economy(day, shift=1):
    out = []
    for r in _get("economicevents", day + timedelta(days=shift)):
        if r.get("country") not in ECO_COUNTRIES or "CFTC" in (r.get("eventName") or "") or "OPEC Crude" in (r.get("eventName") or "").replace("oil", "Oil"):
            continue  # skip the dozen per-country OPEC production lines
        clean = lambda v: (v or "").replace("&nbsp;", "").strip() or None
        # Nasdaq labels the time "gmt", but it's US Eastern (CPI shows 08:30)
        out.append({"date": day.isoformat(), "et": r.get("gmt"), "country": r.get("country"), "event": r.get("eventName"),
                    "actual": clean(r.get("actual")), "consensus": clean(r.get("consensus")), "previous": clean(r.get("previous"))})
    seen, uniq = set(), []
    for e in out:  # Nasdaq repeats some rows (e.g. "Core CPI" twice with the same numbers)
        k = (e["event"], e["consensus"], e["previous"])
        if k not in seen:
            seen.add(k)
            uniq.append(e)
    out = uniq
    us = [e for e in out if e["country"] == "United States"]
    return us[:30] + [e for e in out if e["country"] != "United States"][:12]


def calendars(known_symbols, days=5):
    known = set(known_symbols)
    ds = _days(days)
    with ThreadPoolExecutor(6) as ex:
        ern = list(ex.map(lambda d: _earnings(d, known), ds))
        dvd = list(ex.map(lambda d: _dividends(d, known), ds))
        shift = _eco_shift(ds[0])
        eco = list(ex.map(lambda d: _economy(d, shift), ds))
    return {"days": [d.isoformat() for d in ds],
            "earnings": [x for day in ern for x in day], "dividends": [x for day in dvd for x in day],
            "economy": [x for day in eco for x in day]}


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
