"""Financial statements from SEC XBRL "company facts" (official, public domain, free).

Once a day the data run downloads each S&P 500 company's facts, keeps the last 6 fiscal years and 8 quarters of the key
income-statement, balance-sheet and cash-flow lines, and writes docs/fin/<TICKER>.json (served as a static file; the stock
page reads it). It also returns one summary row per stock (TTM numbers + ratios) for the stock screener.
"""
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .util import http

UA = os.environ.get("SEC_USER_AGENT") or "FinanceHeartbeat/1.0 research-bot"
HDR = {"User-Agent": UA, "Accept-Encoding": "gzip"}

# First tag that has a value for a period wins; companies switch tags over the years, so we merge them.
CONCEPTS = {
    "revenue": ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet",
                "RevenueFromContractWithCustomerIncludingAssessedTax", "RevenuesNetOfInterestExpense", "SalesRevenueGoodsNet",
                "RegulatedAndUnregulatedOperatingRevenue", "ElectricUtilityRevenue", "OperatingLeasesIncomeStatementLeaseRevenue"],
    # banks: revenue = net interest income + non-interest income (used only when no revenue tag exists)
    "nii": ["InterestIncomeExpenseNet"],
    "nonint": ["NoninterestIncome"],
    "cogs": ["CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold", "CostOfGoodsAndServiceExcludingDepreciationDepletionAndAmortization"],
    "gross": ["GrossProfit"],
    "rnd": ["ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"],
    "sga": ["SellingGeneralAndAdministrativeExpense"],
    "opinc": ["OperatingIncomeLoss"],
    "pretax": ["IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
               "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"],
    "tax": ["IncomeTaxExpenseBenefit"],
    "netinc": ["NetIncomeLoss", "NetIncomeLossAvailableToCommonStockholdersBasic", "ProfitLoss"],
    "eps": ["EarningsPerShareDiluted", "EarningsPerShareBasicAndDiluted", "EarningsPerShareBasic"],
    "shares": ["WeightedAverageNumberOfDilutedSharesOutstanding", "WeightedAverageNumberOfShareOutstandingBasicAndDiluted"],
    "cash": ["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents", "Cash"],
    "cur_assets": ["AssetsCurrent"],
    "assets": ["Assets"],
    "cur_liab": ["LiabilitiesCurrent"],
    "liab": ["Liabilities"],
    "ltdebt": ["LongTermDebtNoncurrent", "LongTermDebt", "LongTermDebtAndCapitalLeaseObligations"],
    "equity": ["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"],
    "retained": ["RetainedEarningsAccumulatedDeficit"],
    "ocf": ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"],
    "buyback": ["PaymentsForRepurchaseOfCommonStock"],
    "divpaid": ["PaymentsOfDividends", "PaymentsOfDividendsCommonStock"],
    "dps": ["CommonStockDividendsPerShareDeclared", "CommonStockDividendsPerShareCashPaid"],
}
INSTANT = {"cash", "cur_assets", "assets", "cur_liab", "liab", "ltdebt", "equity", "retained"}
NO_DERIVE = {"shares", "eps"}  # an average share count can't be turned into Q4 by subtraction (EPS/DPS Q4 = FY minus 3 quarters, as data vendors do)
UNIT = {"eps": "USD/shares", "dps": "USD/shares", "shares": "shares"}
# Berkshire reports per Class A share; one B share = 1/1500 of an A share
PER_SHARE_DIV = {"BRK-B": 1500}
# companies whose current SEC entity is a new holding company without history yet
CIK_FALLBACK = {"XOM": 34088}


def _d(s):
    return date.fromisoformat(s)


def _series(facts, key):
    """{"A": {end: (start, val)}, "Q": {...}, "I": {end: val}} merged over the candidate tags."""
    gaap = facts.get("facts", {}).get("us-gaap", {})
    out = {"A": {}, "Q": {}, "I": {}}
    # the tag the company uses NOW leads (so recent years are consistent); older tags only fill earlier gaps
    tags = [t for t in CONCEPTS[key] if gaap.get(t, {}).get("units", {}).get(UNIT.get(key, "USD"))]
    newest = lambda t: max(r.get("end", "") for r in gaap[t]["units"][UNIT.get(key, "USD")])
    def size(t):  # value at the tag's newest period (revenue: the total line beats a component line)
        rows = gaap[t]["units"][UNIT.get(key, "USD")]
        n = newest(t)
        return max((abs(r["val"]) for r in rows if r.get("end") == n and r.get("val") is not None), default=0)
    tags.sort(key=lambda t: (-int(newest(t)[:4] or 0), -size(t) if key == "revenue" else 0, CONCEPTS[key].index(t)))
    for tag in tags:
        rows = gaap.get(tag, {}).get("units", {}).get(UNIT.get(key, "USD"), [])
        best = {"A": {}, "Q": {}, "I": {}}
        for r in rows:
            if r.get("val") is None or not r.get("end"):
                continue
            if key in INSTANT:
                if "start" in r:
                    continue
                kind, k = "I", r["end"]
            else:
                if "start" not in r:
                    continue
                days = (_d(r["end"]) - _d(r["start"])).days
                kind = "A" if 340 <= days <= 390 else "Q" if 80 <= days <= 100 else None
                if not kind:
                    continue
                k = r["end"]
            prev = best[kind].get(k)
            if prev is None or r.get("filed", "") > prev[0]:
                best[kind][k] = (r.get("filed", ""), r.get("start"), r["val"])
        for kind in best:
            for k, (_, start, val) in best[kind].items():
                if k not in out[kind]:  # earlier tag in the list wins
                    out[kind][k] = val if kind == "I" else (start, val)
    return out


def _derive_q4(ser):
    """Most companies don't report Q4 on its own: Q4 = full year minus the three quarters inside it."""
    for end, (start, val) in list(ser["A"].items()):
        if end in ser["Q"]:
            continue
        s, e = _d(start), _d(end)
        qs = [(k, v) for k, (qst, v) in ser["Q"].items() if (_d(qst) - s).days >= -5 and (e - _d(k)).days >= 60]
        if len(qs) == 3:
            q3 = max(_d(k) for k, _ in qs)
            ser["Q"][end] = ((q3 + timedelta(days=1)).isoformat(), val - sum(v for _, v in qs))


def _label_q(end):
    return datetime.strptime(end, "%Y-%m-%d").strftime("%b %Y")


def parse(facts, sym):
    S = {k: _series(facts, k) for k in CONCEPTS}
    for kind in ("A", "Q"):  # banks
        for end, (st, v) in S["nii"][kind].items():
            if end in S["nonint"][kind]:
                tot = v + S["nonint"][kind][end][1]
                cur = S["revenue"][kind].get(end)
                if cur is None or abs(cur[1]) < 0.5 * abs(tot):  # a fee line tagged as "revenue" is not a bank's revenue
                    S["revenue"][kind][end] = (st, tot)
    for k, ser in S.items():
        if k not in INSTANT and k not in NO_DERIVE:
            _derive_q4(ser)
    # periods: the fiscal-year ends / quarter ends where revenue or net income exists
    a_ends = sorted({e for k in ("revenue", "netinc") for e in S[k]["A"]})[-6:]
    q_ends = sorted({e for k in ("revenue", "netinc") for e in S[k]["Q"]})[-8:]
    if not a_ends:
        return None

    def col(k, ends, kind):
        ser = S[k]
        if k in INSTANT:
            return [ser["I"].get(e) for e in ends]
        return [(ser[kind].get(e) or (None, None))[1] for e in ends]

    def block(ends, kind):
        rows = {k: col(k, ends, kind) for k in CONCEPTS if k not in ("nii", "nonint")}
        for i in range(len(ends)):  # fill gaps that can be computed exactly
            if rows["gross"][i] is None and rows["revenue"][i] is not None and rows["cogs"][i] is not None:
                rows["gross"][i] = rows["revenue"][i] - rows["cogs"][i]
            if rows["liab"][i] is None and rows["assets"][i] is not None and rows["equity"][i] is not None:
                rows["liab"][i] = rows["assets"][i] - rows["equity"][i]
            if rows["ocf"][i] is not None and rows["capex"][i] is not None:
                rows.setdefault("fcf", [None] * len(ends))[i] = rows["ocf"][i] - rows["capex"][i]
        rows.setdefault("fcf", [None] * len(ends))
        sh = rows.get("shares") or [None] * len(ends)
        if any(v is not None and 0 < v < 1e5 for v in sh):  # some filers tag share counts in millions
            rows["shares"] = sh = [v * 1e6 if v is not None and 0 < v < 1e5 else v for v in sh]
        if kind == "Q":  # Q4 EPS isn't reported on its own: net income / the latest share count
            eps = rows.setdefault("eps", [None] * len(ends))
            for i in range(len(ends)):
                n_sh = sh[i] or (sh[i - 1] if i else None)
                if eps[i] is None and rows["netinc"][i] is not None and n_sh:
                    eps[i] = round(rows["netinc"][i] / n_sh, 2)
        rows = {k: v for k, v in rows.items() if any(x is not None for x in v)}
        return {"ends": ends, "labels": [("FY" + e[:4]) if kind == "A" else _label_q(e) for e in ends], "rows": rows}

    annual, quarterly = block(a_ends, "A"), block(q_ends, "Q")

    # TTM: last 4 consecutive quarters, else the last fiscal year
    def window(i):  # sum of 4 consecutive quarters ending at index i (None if any is missing)
        ends = quarterly["ends"]
        if i < 3:
            return None
        return i if 250 <= (_d(ends[i]) - _d(ends[i - 3])).days <= 300 else None

    def ttm(k, offset=0):
        """Latest complete 4-quarter window (allowing the newest quarter or two to be missing); offset=4 = the year before."""
        q = quarterly["rows"].get(k) or []
        for back in range(0, 3):
            i = len(q) - 1 - back - offset
            if window(i) is not None and None not in q[i - 3: i + 1]:
                return sum(q[i - 3: i + 1])
        a = [v for v in (annual["rows"].get(k) or []) if v is not None]
        if offset == 0 and a:
            return a[-1]
        if offset == 4 and len(a) >= 2:
            return a[-2]
        return None

    last = lambda k: next((v for v in reversed((quarterly["rows"].get(k) or []) + []) if v is not None), None) \
        or next((v for v in reversed(annual["rows"].get(k) or []) if v is not None), None)
    # shares outstanding (cover page), summing share classes reported on the same date
    so = facts.get("facts", {}).get("dei", {}).get("EntityCommonStockSharesOutstanding", {}).get("units", {}).get("shares", [])
    shares_out = None
    so = [r for r in so if r.get("filed", "") >= (date.today() - timedelta(days=450)).isoformat()]  # ignore stale cover data
    if so:
        latest = max(r["filed"] for r in so)
        rows = [r for r in so if r["filed"] == latest]
        end = max(r["end"] for r in rows)
        shares_out = sum(r["val"] for r in rows if r["end"] == end)
    dil = next((v for v in reversed((annual["rows"].get("shares") or [])[-1:] + (quarterly["rows"].get("shares") or [])) if v), None)
    if shares_out and shares_out < 1e5:
        shares_out *= 1e6
    if shares_out and dil and not (1 / 3 <= shares_out / dil <= 3):
        shares_out = None  # the cover count disagrees wildly with the diluted count: trust the diluted count
    if not shares_out:  # no cover-page count (e.g. Alphabet): use the latest diluted share count
        shares_out = dil
    div = PER_SHARE_DIV.get(sym, 1)
    ni_ttm = ttm("netinc")
    eps_ttm = (ni_ttm / dil) if ni_ttm is not None and dil else ttm("eps")
    t = {
        "revenue": ttm("revenue"), "revenue_prev": ttm("revenue", 4), "gross": ttm("gross"), "opinc": ttm("opinc"),
        "netinc": ttm("netinc"), "eps": eps_ttm / div if eps_ttm is not None else None, "ocf": ttm("ocf"), "capex": ttm("capex"),
        "fcf": ttm("fcf"), "divpaid": ttm("divpaid"), "dps": (ttm("dps") / div) if ttm("dps") is not None else None,
        "equity": last("equity"), "ltdebt": last("ltdebt"), "cash": last("cash"), "assets": last("assets"),
        "cur_assets": last("cur_assets"), "cur_liab": last("cur_liab"), "liab": last("liab"), "buyback": ttm("buyback"), "retained": last("retained"),
    }
    return {"symbol": sym, "name": facts.get("entityName"), "cik": facts.get("cik"), "annual": annual, "quarterly": quarterly,
            "ttm": t, "shares_out": shares_out, "per_share_div": div}


def ratios(f, price, quote_cap=None, bal=None):
    """Screener metrics from TTM numbers + today's price. None when they can't be computed honestly."""
    t = f["ttm"]
    sh = f.get("shares_out")
    if sh and f.get("per_share_div", 1) > 1:
        sh = sh * f["per_share_div"]  # BRK: A-share equivalents -> B shares
    cap = price * sh if price and sh else None
    if cap is not None and cap < 1e9:
        cap = None  # impossible for an S&P 500 company: bad share data
    if quote_cap and quote_cap > 1e9 and (cap is None or not (1 / 1.5 < cap / quote_cap < 1.5)):
        cap = quote_cap  # SEC share counts can lag a spin-off, split or big buyback; the live quote's cap is the better number
    t = dict(t)
    nc_liab = (t.get("liab") or 0) - (t.get("cur_liab") or 0)
    if t.get("ltdebt") == 0 and t.get("liab") and nc_liab > 0.3 * t["liab"]:
        t["ltdebt"] = None  # "0" with large long-term liabilities = a debt tag we couldn't find, not zero debt
    g = lambda a, b: (a / b) if a is not None and b not in (None, 0) else None
    pe = g(price, t["eps"]) if t["eps"] and t["eps"] > 0 else None
    rev_g = (g(t["revenue"], t["revenue_prev"]) - 1) * 100 if g(t["revenue"], t["revenue_prev"]) else None
    # yield = cash dividends paid / market cap (stays right across stock splits); per-share figures only as a fallback
    dy = g(t["divpaid"], cap) * 100 if t["divpaid"] and cap else (g(t["dps"], price) * 100 if t["dps"] and price else None)
    out = {
        "cap": cap, "pe": pe, "rev": t["revenue"], "rev_g": rev_g,
        "gm": g(t["gross"], t["revenue"]) * 100 if g(t["gross"], t["revenue"]) is not None else None,
        "om": g(t["opinc"], t["revenue"]) * 100 if g(t["opinc"], t["revenue"]) is not None else None,
        "nm": g(t["netinc"], t["revenue"]) * 100 if g(t["netinc"], t["revenue"]) is not None else None,
        "roe": g(t["netinc"], t["equity"]) * 100 if t["equity"] and t["equity"] > 0 and t["netinc"] is not None else None,
        "de": g(t["ltdebt"], t["equity"]) if t["equity"] and t["equity"] > 0 else None,
        "fcf_y": g(t["fcf"], cap) * 100 if t["fcf"] is not None and cap else None,
        "dy": dy, "ps": g(cap, t["revenue"]) if t["revenue"] and t["revenue"] > 0 else None,
        # balance sheet + cash flow (dollars, latest quarter / trailing 12 months)
        "fcf": t["fcf"], "ocf": t["ocf"], "ni": t["netinc"], "cash": t.get("cash") if t.get("cur_assets") else None, "debt": t.get("ltdebt"),
        # banks/insurers: "cash" includes deposits held for customers and there is no current-asset split, so no net cash
        "net_cash": None,
        "cr": g(t.get("cur_assets"), t.get("cur_liab")),
        "eq_a": g(t.get("equity"), t.get("assets")) * 100 if g(t.get("equity"), t.get("assets")) is not None else None,
        "roa": g(t["netinc"], t.get("assets")) * 100 if g(t["netinc"], t.get("assets")) is not None else None,
        "fcf_m": g(t["fcf"], t["revenue"]) * 100 if t["fcf"] is not None and t["revenue"] and t["revenue"] > 0 else None,
        "bb": t.get("buyback"),
        "sh_y": g((t.get("buyback") or 0) + (t["divpaid"] or 0), cap) * 100 if cap and (t.get("buyback") or t["divpaid"]) else None,
    }
    # net cash = total cash - total debt (all borrowings, from the quote provider); SEC tags as a fallback
    fin_co = not t.get("cur_assets")  # banks/insurers: no current-asset split; their cash and cash flow include customers' money
    if not fin_co:
        if bal and bal.get("cash") is not None and bal.get("debt") is not None:
            out["net_cash"], out["debt"] = bal["cash"] - bal["debt"], bal["debt"]
        elif t.get("cash") is not None and t.get("ltdebt") is not None:
            out["net_cash"] = t["cash"] - t["ltdebt"]
    else:
        for k in ("fcf", "fcf_y", "fcf_m", "cash", "ocf"):
            out[k] = None
    if out["cr"] is not None and not (0 < out["cr"] < 50): out["cr"] = None
    if out["fcf_m"] is not None and not (-300 <= out["fcf_m"] <= 100): out["fcf_m"] = None
    if out["sh_y"] is not None and out["sh_y"] > 40: out["sh_y"] = None
    # balance-sheet strength 0-100: liquidity, leverage, net cash vs size, cash generation (banks/insurers have no
    # current ratio and naturally high leverage, so they get no score rather than a misleading one)
    parts = []
    if out["cr"] is not None: parts.append(min(out["cr"] / 2.0, 1) * 25)
    if out["de"] is not None: parts.append(max(0, 1 - out["de"] / 2.0) * 25)
    if out["net_cash"] is not None and cap: parts.append(max(0, min(1, 0.5 + out["net_cash"] / cap * 5)) * 25)
    if out["fcf"] is not None: parts.append(25 if out["fcf"] > 0 and (out["fcf_m"] or 0) >= 10 else 15 if out["fcf"] > 0 else 0)
    out["bs"] = round(sum(parts) * 4 / len(parts)) if len(parts) == 4 else None
    # drop impossible values (bad tags, odd share classes) instead of showing nonsense
    if out["pe"] is not None and not (1 <= out["pe"] <= 2000): out["pe"] = None
    if out["dy"] is not None and not (0 <= out["dy"] <= 25): out["dy"] = None
    if out["rev_g"] is not None and abs(out["rev_g"]) > 1000: out["rev_g"] = None
    for k in ("gm", "om", "nm"):
        if out[k] is not None and not (-500 <= out[k] <= 100): out[k] = None
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in out.items()}


_lock = threading.Lock()
_last = [0.0]


def _sec(url):
    with _lock:  # SEC allows 10 requests/second; stay under it
        wait = _last[0] + 0.13 - time.time()
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
    return json.loads(http(url, dict(HDR), timeout=60))


IDX_VERSION = 3  # bump when the TTM summary gains fields, so the next run refreshes everything


def run(symbols, out_dir, max_age_h=20, force=False):
    """Refresh docs/fin once a day. Returns {symbol: summary} (cached copy when fresh)."""
    out_dir = Path(out_dir)
    idx_path = out_dir / "_index.json"
    if idx_path.exists() and not force:
        idx = json.loads(idx_path.read_text())
        age = (datetime.now(timezone.utc) - datetime.fromisoformat(idx["updated"])).total_seconds() / 3600
        if age < max_age_h and idx.get("v") == IDX_VERSION and set(symbols) <= set(idx["symbols"]) | set(idx.get("missing", [])):
            return idx["ttm"]
    tickers = _sec("https://www.sec.gov/files/company_tickers.json")
    cik = {v["ticker"].upper().replace(".", "-"): int(v["cik_str"]) for v in tickers.values()}
    out_dir.mkdir(parents=True, exist_ok=True)

    def one(sym):
        f = None
        for c in [cik.get(sym) or cik.get(sym.replace("-", "")), CIK_FALLBACK.get(sym)]:
            if not c:
                continue
            try:
                f = parse(_sec(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json"), sym)
            except Exception as e:
                print(f"  fin {sym} ({c}): {str(e)[:80]}")
            if f:
                break
        if f:
            (out_dir / f"{sym}.json").write_text(json.dumps(f, separators=(",", ":")))
        return sym, f

    with ThreadPoolExecutor(6) as ex:
        res = dict(ex.map(one, symbols))
    ttm = {s: {"ttm": f["ttm"], "shares_out": f["shares_out"], "per_share_div": f["per_share_div"]} for s, f in res.items() if f}
    missing = sorted(s for s, f in res.items() if not f)
    idx_path.write_text(json.dumps({"v": IDX_VERSION, "updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                    "symbols": sorted(ttm), "missing": missing, "ttm": ttm}, separators=(",", ":")))
    print(f"  financials: {len(ttm)} companies, {len(missing)} missing")
    return ttm


MAX_AGE_DAYS = 550   # the newest fiscal year must have ended within this: some foreign filers stopped tagging years ago


def more(symbols, out_dir, n=200, now=None):
    """Statements for stocks outside the S&P 500, a few per run (each file is megabytes): new names first, then the oldest copies,
    weekly; companies without usable SEC data are asked again after 30 days. State: docs/fin/_more.json {symbol: [date, 1 or 0]}."""
    out_dir, now = Path(out_dir), now or date.today()
    sp = out_dir / "_more.json"
    S = json.loads(sp.read_text()) if sp.exists() else {}
    due = lambda s: s not in S or (now - date.fromisoformat(S[s][0])).days >= (7 if S[s][1] else 30)
    todo = sorted((s for s in symbols if due(s)), key=lambda s: S.get(s, ["", 0])[0])[:n]   # stable: keeps the caller's order (biggest first)
    if not todo:
        return
    cik = {v["ticker"].upper().replace(".", "-"): int(v["cik_str"]) for v in _sec("https://www.sec.gov/files/company_tickers.json").values()}

    def one(sym):
        c = cik.get(sym)
        if not c:
            return sym, 0
        try:
            f = parse(_sec(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json"), sym)
        except Exception as e:
            return sym, 0 if "404" in str(e) else None   # None = try again next run
        p = out_dir / f"{sym}.json"
        if not f or (now - date.fromisoformat(f["annual"]["ends"][-1])).days > MAX_AGE_DAYS or not (f["ttm"].get("revenue") or f["ttm"].get("netinc")):
            p.unlink(missing_ok=True)
            return sym, 0
        p.write_text(json.dumps(f, separators=(",", ":")))
        return sym, 1

    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(one, todo))
    for s, ok in res:
        if ok is not None:
            S[s] = [now.isoformat(), ok]
    sp.write_text(json.dumps(S, separators=(",", ":")))
    print(f"  more financials: {sum(1 for _, ok in res if ok)} of {len(todo)} refreshed, {sum(v[1] for v in S.values())} companies outside the S&P 500")
