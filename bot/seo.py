"""Search-engine pages. The app is one page with #routes, which search engines can't index, so every main section, House member
and institution also has a real address (/crypto, /congress-trades/nancy-pelosi, /institutions/blackrock-inc). This module writes
docs/seo/<key>.json = {path, route, title, desc, h1, html, mod} from the same data the app shows; functions/_page.js puts it into
the normal app page. Also writes sitemap.xml. Titles and text must stay true to the data: no invented claims, no keyword stuffing."""
import json
import re
from datetime import date, datetime
from html import escape as esc
from pathlib import Path
from urllib.parse import quote

from .congress import clean_name
from .institutions import tidy

SITE = "https://capitalcircuit.org"
BRAND = " | Capital Circuit"


def fit(*variants, n=60):
    """Search-result title: the first variant that fits n characters with the brand, else without it (Google cuts longer titles)."""
    for v in variants:
        if len(v + BRAND) <= n:
            return v + BRAND
    for v in variants:
        if len(v) <= n:
            return v
    return variants[-1][:n].rsplit(" ", 1)[0]


def clip(d, n=155):
    """Description of at most n characters, cut after a whole sentence when one fits, else at a word."""
    d = " ".join(d.split())
    if len(d) <= n:
        return d
    c = d[:n]
    i = c.rfind(". ")
    return c[:i + 1] if i >= 90 else c[:n - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"
MIN_TRADES = 3   # members with fewer disclosed trades don't get a page (too little to read)
_ENTITY = re.compile(r"\bS\.?A\.?(?=\s|$|,)|\bC\.V\.|\b(llc|inc|corp|corporation|co|company|capital|funds?|trust|lp|partners|partnership|management|holdings|group|ltd|limited|"
                     r"foundation|bank|advis[oe]rs|investments?|associates|plc|sa|ag|nv|gmbh|ventures|equity|master|offshore|family)\b|,", re.I)


def person(raw):
    """SEC order 'Miller Charles C Iii' -> 'Charles C. Miller III' (same rule as personName() in the page)."""
    out = []
    for p in (raw or "").split(" & "):
        w = p.split()
        if _ENTITY.search(p) or len(w) < 2:
            out.append(re.sub(r"\b(Llc|Lp|Plc)\b", lambda m: m[1].upper(), p))
            continue
        if len(w) > 2 and re.fullmatch(r"(jr|sr|ii|iii|iv)\.?", w[1], re.I):   # "Sechan Ii Robert J"
            w.append(w.pop(1))
        suf = w.pop() if re.fullmatch(r"(jr|sr|ii|iii|iv|v)\.?", w[-1], re.I) and len(w) > 2 else ""
        suf = (" " + (suf.strip(".").title() + "." if suf.lower().strip(".") in ("jr", "sr") else suf.upper())) if suf else ""
        out.append(" ".join([x.upper() + "." if len(x) == 1 else x for x in w[1:]] + [w[0]]) + suf)
    return " & ".join(out)


def company(n):
    """SEC names in capitals ('CLEVELAND-CLIFFS INC.') -> 'Cleveland-Cliffs Inc.' (same rule as niceName() in the page)."""
    if not n or re.search("[a-z]", n):
        return n or ""
    n = re.sub(r"(^|[\s\-/&(.])([a-z])", lambda m: m[1] + m[2].upper(), n.lower())
    return re.sub(r"\b(Llc|Lp|Plc|Sa|Nv|Ag|Reit|Etf|Usa|Us)\b", lambda m: m[1].upper(), n)


def asset(n, sym):
    """A company name from a Congress report, for stocks our lists don't cover; '' when the report only says 'Common Stock' or the ticker."""
    n = re.sub(r"\s*\(" + re.escape(sym) + r"\)$|\s+-?\s*(?:Un)?spon?sored.*$|\s+(?:-\s*)?(?:Common Stock|ADR|Ordinary Shares)\b.*$", "", n or "", flags=re.I).strip(" -,")
    return "" if n.upper() == sym or re.fullmatch(r"(?:(?:class )?[a-c] )?(?:common |capital )?(?:stock|shares?)|.?|corporation|(?:limited )?(?:partnership )?(?:interests|units)|.*depositary shares.*|.*voting shares.*", n, re.I) else company(n)


def usd(v):
    if v is None:
        return "–"
    s, v = ("−" if v < 0 else ""), abs(v)
    for d, u in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")):
        if v >= d:
            return f"{s}${v / d:.1f}{u}"
    return f"{s}${v:,.0f}"


def day(d):
    try:
        return datetime.strptime(str(d)[:10], "%Y-%m-%d").strftime("%b %-d, %Y")
    except ValueError:
        return "–"


def stock(sym, known):
    return f'<a href="/stock/{quote(sym, safe="")}">{esc(sym)}</a>' if sym in known else esc(sym or "–")


def table(head, rows):
    return ('<div class="scroll"><table class="mini"><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")


def _quarter(d):
    y, m = int(d[:4]), int(d[5:7])
    return f"Q{(m + 2) // 3} {y}"


def members(cong, known, names):
    by = {}
    for t in cong.get("trades", []):
        by.setdefault(t["p"], []).append(t)
    for p in cong.get("people", []):
        tr = sorted(by.get(p["name"], []), key=lambda t: t["d"], reverse=True)
        if p["trades"] < MIN_TRADES or not tr:
            continue
        n, dist = clean_name(p["name"]), re.sub(r"^([A-Z]{2})0?(\d+)$", r"\1-\2", p.get("district") or "")
        held = sorted((q for q in p["pos"] if q["net"] > 0), key=lambda q: -q["net"])[:10]
        top = ", ".join(q["t"] for q in held[:3])
        last = tr[0]
        verb = {"BUY": "a purchase", "SELL": "a sale"}.get(last["ty"], "a trade")
        html = (f"<p>{esc(n)} (U.S. {esc(p.get("chamber") or "House")}{", " + esc(dist) if dist else ""}) disclosed {p['trades']} stock trades in the last two years: {p['buys']} buys and {p['sells']} sells, "
                f"worth roughly {usd(p['vol'])} at the middle of the reported ranges. The latest was {verb} of {esc(names.get(last['t']) or last['t'])} "
                f"on {day(last['d'])}, filed {day(last['f'])}.</p>"
                f"<h3>Latest disclosed trades</h3>" + table(["Traded", "Filed", "Stock", "Type", "Amount"],
                [[day(t["d"]), day(t["f"]), stock(t["t"], known), esc(t["ty"].title()), esc(t["amt"])] for t in tr[:20]]))
        if held:
            html += "<h3>Largest estimated net purchases</h3>" + table(["Stock", "Company", "Estimated net bought", "Last trade"],
                    [[stock(q["t"], known), esc(names.get(q["t"]) or asset(q.get("a"), q["t"])), usd(q["net"]), day(q["last"])] for q in held])
        html += (f'<p class="note">Source: periodic transaction reports filed with the {"U.S. Senate" if p.get("chamber") == "Senate" else "Clerk of the House"}. Amounts are ranges, reports can come 45 days after '
                 'the trade, and this is not a full portfolio. <a href="/congress-trades">All members of Congress</a> · '
                 '<a href="/signal-scorecard#evidence/congress">Does copying Congress trades work?</a></p>')
        yield f"congress-{p['slug']}", {
            "path": f"/congress-trades/{p['slug']}", "route": f"politicians/{p['slug']}", "title": fit(f"{n} Stock Trades ({str(p['last'])[:4]}): Buys & Sells", f"{n} Stock Trades", f"{n} Trades"),
            "h1": f"{n} stock trades", "mod": str(p["last"])[:10],
            "desc": clip(f"{n}{f' ({dist})' if dist else ''} disclosed {p['trades']} stock trades in two years: {p['buys']} buys, {p['sells']} sells, latest filed {day(str(p['last'])[:10])}."
                    + (f" Largest net purchases: {top}." if top else "")), "html": html}


def institutions(inst_dir, known, names):
    idx = json.loads((inst_dir / "_index.json").read_text())["inst"] if (inst_dir / "_index.json").exists() else {}
    for slug, m in idx.items():
        f = inst_dir / f"{slug}.json"
        if not f.exists():
            continue
        x = json.loads(f.read_text())
        if not x.get("h"):
            continue
        n, q = tidy(x["name"]), _quarter(x["period"])
        row = lambda r: [stock(r["t"], known), esc(names.get(r["t"]) or r["n"]), usd(r.get("dv"))]
        html = (f"<p>{esc(n)} reported {usd(x['value'])} in {x['count']:,} U.S. stock positions as of {day(x['period'])}, in a 13F filed {day(x['filed'])}. "
                f"It opened {x.get('new') or 0:,} new positions and closed {x.get('exits') or 0:,} compared with the quarter before.</p><h3>Largest holdings</h3>"
                + table(["Stock", "Company", "Value", "Share of portfolio"], [[stock(h["t"], known), esc(names.get(h["t"]) or h["n"]), usd(h["v"]), f"{h['w']:.1f}%"] for h in x["h"][:20]]))
        if x.get("buys"):
            html += "<h3>Biggest purchases last quarter</h3>" + table(["Stock", "Company", "Change in value"], [row(r) for r in x["buys"][:8]])
        if x.get("sells"):
            html += "<h3>Biggest sales last quarter</h3>" + table(["Stock", "Company", "Change in value"], [row(r) for r in x["sells"][:8]])
        html += ('<p class="note">Source: SEC Form 13F, filed up to 45 days after each quarter ends. It covers U.S.-listed holdings only, not cash, bonds or short '
                 'positions. <a href="/institutions">All institutions</a></p>')
        top = ", ".join(h["t"] for h in x["h"][:3] if h.get("t"))
        yield f"inst-{slug}", {
            "path": f"/institutions/{slug}", "route": f"inst/{slug}", "title": fit(f"{n} 13F Holdings ({q}): Top Buys & Sells", f"{n} 13F Holdings ({q})", f"{n} Holdings ({q})"), "org": n, "noindex": x["count"] < 5,
            "h1": f"{n} stock holdings", "mod": x["filed"], "val": x["value"], "cnt": x["count"], "per": x["period"], "tops": [h["t"] for h in x["h"][:3] if h.get("t")],
            "desc": clip(f"{n} held {usd(x['value'])} in {x['count']:,} U.S. stocks on {day(x['period'])} (13F filed {day(x['filed'])}). Top holdings: {top}."
                         + (f" Biggest buy: {x['buys'][0].get('t') or x['buys'][0]['n']}." if x.get("buys") else "")), "html": html}


def _world(P):
    """World markets in words and one table (bot/world.py, from the previous run)."""
    W = (P.get("world") or {}).get("rows") or []
    f = lambda r, k: None if not r["ref"].get(k) else (r["p"] / r["ref"][k] - 1) * 100
    t = lambda v: "–" if v is None else f"{v:+.1f}%".replace("-", "−")
    I = [r for r in W if r["g"] == "index" and r["r"] != "World" and f(r, "ytd") is not None]
    if not I:
        return "<p>Stock indexes, currencies, commodities and Treasury yields.</p>"
    b = sorted(I, key=lambda r: -f(r, "ytd")); up = sum(f(r, "ytd") > 0 for r in I)
    say = lambda r: f"{esc(r['n'])} in {esc(r['cty'])} ({t(f(r, 'ytd'))})"
    head = f"<p>{up} of {len(I)} stock indexes are up this year in their own currency. Best: {say(b[0])} and {say(b[1])}. Worst: {say(b[-1])} and {say(b[-2])}.</p>"
    K = [("d1", "1 day"), ("m1", "1 month"), ("ytd", "This year"), ("y1", "1 year"), ("y5", "5 years")]
    mk = lambda G, n: table([n, "Last", *(x for _, x in K)], [[esc(r["n"] + (f", {r['cty']}" if r.get("cty") else "")), f"{r['p']:,.4f}" if r["g"] == "fx" and r["p"] < 20 else f"{r['p']:,.2f}", *(t(f(r, k)) for k, _ in K)] for r in W if r["g"] == G])
    return head + "<h3>Stock indexes</h3>" + mk("index", "Index") + "<h3>Currencies</h3>" + mk("fx", "Pair") + "<h3>Commodities</h3>" + mk("com", "Commodity")


_Y = date.today().year
TITLES = {   # hand-written search titles, 60 characters or less with the brand where it fits; the main search words first
    "data-check": ("Data Check: Our Numbers vs. Official Filings",), "hyperliquid-wallet-tracker": ("Hyperliquid Wallet Tracker: PnL, Positions & Top Traders",),
    "hyperliquid-outcomes": ("Hyperliquid Outcome Markets: Live Odds for Games & Fed",), "moving-together": ("Stocks Insiders, Congress & Funds Buy Together",),
    "8-k-filings": ("Latest 8-K Filings: Company News Sent to the SEC",), "about": ("About Capital Circuit: Sources & Methods",),
    "activist-stakes": ("Activist Stakes: Latest 13D & 13G Filings",), "congress-trades": (f"Congress Stock Trades ({_Y}): Latest Buys & Sells",),
    "crypto": ("Live Crypto Prices, Charts & Funding Rates",), "disclosure-delays": ("How Late Are Insider & Congress Trade Reports?",),
    "earnings-calendar": ("Earnings Calendar This Week: Dates & EPS Estimates",), "earnings-reactions": ("How Stocks Move After Earnings, by Company",),
    "etf-screener": ("ETF & Mutual Fund Screener: Returns, Fees, Yields",), "government-contractors": (f"Largest U.S. Government Contractors ({_Y})",),
    "heatmap": ("S&P 500 Heatmap Today: Stocks by Sector & Size",), "index-funds": (f"Cheapest S&P 500 Index Funds Compared ({_Y})",),
    "insider-buying": ("Insider Buying Today: CEO & Director Purchases",), "institutions": ("13F Institutional Holdings: What Big Funds Own",),
    "ipo-calendar": ("IPO Calendar: Upcoming IPOs & New Filings",), "leaderboards": ("S&P 500 Leaderboards: Dividends, Margins, Cash",),
    "market-expectations": ("Fed Rate Odds & Market-Implied Ranges",), "options-activity": ("Options Activity: Put/Call Ratios & Unusual Volume",),
    "oversold-stocks": ("Oversold S&P 500 Stocks Today, With Track Record",), "portfolio": ("Free Portfolio Tracker, No Account Needed",),
    "public-flow": ("Insider & Congress Buying vs. Similar Companies",),
    "sectors": ("S&P 500 Sector Performance Today: All 11 Sectors",), "signal-scorecard": ("Verified Trading Signals, Tested on Real Prices",),
    "signals-now": ("Trading Signals Firing Today",), "stock-screener": ("Free Stock Screener: 114 Measures, 3,300 Stocks",),
    "strategy-tester": ("Free Strategy Tester: Backtest Any Stock",), "watchlist": ("Free Stock Watchlist With Insider Trades & News",),
    "world-markets": ("World Stock Markets, Currencies & Yields Today",),
}


def sections(P, cong, inst, known, names):
    """The main pages. inst / cong = the pages already built, so the lists link to pages that exist."""
    today = date.today().isoformat()
    S = {}

    stamp = f'<p class="note">Updated {esc(P.get("time_label") or "")}.</p>' if P.get("time_label") else ""

    def add(key, route, title, h1, desc, html, **more):
        if "<table" in html:
            html = stamp + html
        S[key] = {"path": f"/{key}", "route": route, "title": fit(*TITLES[key]) if key in TITLES else fit(title), "h1": h1, "desc": clip(desc), "html": html, "mod": today, **more}
    ev = P.get("evidence") or {}
    E = ev.get("items") or []
    V = {"held": "Held up", "mixed": "Mixed"}
    E = [x for x in E if x["v"] in V]   # verified signals only (bot/main.py verified() already drops "No edge")
    SAY = {"held": "Yes, in our tests.", "mixed": "Only partly.", "none": "No, not in our tests.", "todo": "We haven't tested this yet."}
    res = lambda x: "" if not x.get("got") else f" Result: {x['got']} vs {x['vs']} ({x['unit']}; {x['n']})." if x.get("vs") else f" Result: {x['got']} {x['unit']} ({x['n']})."
    qa = [[x["q"], f"{SAY[x['v']]} The rule: {x['what'][0].lower() + x['what'][1:]}{res(x)} {x['why']}{' How we tested it: ' + x['how'] if x.get('how') else ''}"] for x in E if x.get("q")]
    buys = sorted(P.get("huge_buys") or [], key=lambda e: -(e.get("value") or 0))
    ins_ok = known = known | set(P.get("scanned_all") or [])
    add("insider-buying", "insiders", "Insider Buying Today: Cluster Buys & Large Purchases by CEOs, CFOs & Directors", "Insider buying",
        "The largest recent stock purchases by company executives and directors, from SEC Form 4 filings. Updated through the day, free.",
        "<p>Company officers, directors and large owners must report stock trades to the SEC within two business days. These are the largest open-market "
        "purchases from the last 30 days.</p>"
        + ("<h3>Cluster buys: two or more insiders within 14 days</h3>" + table(["Stock", "Company", "Insiders", "Total bought", "Latest"], [[stock(c["ticker"], ins_ok), esc(names.get(c["ticker"]) or company(c["issuer"])), str(c["insiders"]), usd(c["total"]), day(c.get("last"))] for c in (P.get("clusters") or [])[:20]]) + "<h3>Largest purchases</h3>" if P.get("clusters") else "")
        + table(["Date", "Stock", "Company", "Insider", "Role", "Bought"],
        [[day(e["date"]), stock(e["ticker"], known), esc(names.get(e["ticker"]) or company(e.get("issuer"))), esc(person(e.get("owner"))), esc(e.get("roles") or ""), usd(e.get("value"))] for e in buys[:30]])
        ,
        faq=[["What is insider buying?", "Insider buying is when a company's officers, directors or owners of more than 10% buy its stock with their own money. They must report it to the SEC on Form 4 within two business days."],
             *([[q, a] for q, a in qa if q in ("Does following insider buying work?", "Do cluster buys by several insiders work?")])])
    latest = sorted(cong.get("trades", []), key=lambda t: (t["f"], t["d"]), reverse=True)[:25]
    latest = list({(t["p"], t["t"], t["ty"], t["d"], t["amt"], t.get("o")): t for t in reversed(latest)}.values())[::-1]   # the same trade reported twice
    slugs = {p["name"]: p["slug"] for p in cong.get("people", [])}
    link = lambda n: (f'<a href="/congress-trades/{slugs[n]}">{esc(clean_name(n))}</a>' if f"congress-{slugs.get(n)}" in inst else esc(clean_name(n)))
    ppl = [p for p in cong.get("people", []) if f"congress-{p['slug']}" in inst]
    add("congress-trades", "politicians", "Congress Stock Trades: Latest Buys & Sells by House Members and Senators", "Congress stock trades",
        f"See what members of Congress are buying and selling. Latest disclosed trades for {len(ppl)} members, with dates and amounts. Free.",
        "<p>Members of the U.S. House and Senate must disclose stock trades within 45 days. These are the latest reports, followed by a page for each member.</p>"
        + table(["Filed", "Traded", "Days to report", "Member", "Stock", "Type", "Amount"], [[day(t["f"]), day(t["d"]), str((date.fromisoformat(t["f"]) - date.fromisoformat(t["d"])).days), link(t["p"]), stock(t["t"], known), esc(t["ty"].title()), esc(t["amt"])] for t in latest])
        + "<h3>Trades by member</h3><p>" + " · ".join(f'<a href="{inst["congress-" + p["slug"]]["path"]}">{esc(clean_name(p["name"]))}</a>' for p in sorted(ppl, key=lambda p: p["name"])) + "</p>",
        faq=[["How soon must members of Congress report stock trades?", "Within 30 days of learning about a trade and no later than 45 days after it. Amounts are reported as ranges, such as $1,001 to $15,000."],
             ["Does this include the Senate?", "Yes, since December 13, 2026. House trades come from the Clerk of the House and Senate trades from the Senate's disclosure site. Senators' paper reports are scans and are not included."],
             *([[q, a] for q, a in qa if q == "Does copying Congress stock trades work?"])])
    ins = [v for k, v in inst.items() if k.startswith("inst-")]
    add("institutions", "inst", "Institutional Holdings: What BlackRock, Vanguard & Other Big Investors Own", "Institutional holdings",
        f"Stock holdings, purchases and sales of {len(ins)} large investment managers, from their quarterly SEC 13F filings. Free.",
        "<p>Managers with over $100 million in U.S. stocks report their holdings to the SEC every quarter on Form 13F. Choose a manager to see its largest positions and what changed. "
        "Some groups report through several companies (T. Rowe Price, Mitsubishi UFJ, Vanguard and Capital Group, for example); each files its own report, so each has its own page.</p>"
        + table(["Manager", "Reported value", "Positions", "Quarter ended", "Largest holdings"], [[f'<a href="{v["path"]}">{esc(v["h1"].removesuffix(" stock holdings"))}</a>', usd(v["val"]), f"{v['cnt']:,}", day(v["per"]), ", ".join(stock(t, known) for t in v["tops"])] for v in sorted(ins, key=lambda v: -v["val"])]))
    add("signal-scorecard", "evidence", "Verified Trading Signals: Tested on Real Prices", "Verified signals",
        "Trading signals that held up in tests on real prices: market dips, trend rules, oversold stocks, Bitcoin trend and more, with the sample and how each was tested.",
        f"<p>{len(E)} trading signals passed our tests on historical prices. {sum(x['v'] == 'held' for x in E)} held up in every period tested and {sum(x['v'] == 'mixed' for x in E)} held up in part. "
        f"Last updated {day(ev.get('updated'))}. Past results don't predict future returns.</p>"
        + table(["Signal", "Result", "Compared with", "What was measured", "Sample", "Verdict"], [[f'<span id="evidence/{x["id"]}">{esc(x["name"])}</span>', esc(x.get("got") or "–"), esc(x.get("vs") or "–"), esc(x.get("unit") or "–"), esc(x.get("n") or "–"), V[x["v"]]] for x in E]),
        faq=qa, article=ev.get("updated"))
    Fl = P.get("flow") or {}
    pt = lambda v: "–" if v is None else f"{'+' if v >= 0 else '−'}{abs(v):.1f}"
    if Fl.get("sig"):
        nm = {x["id"]: x for x in E}
        rows = [[f'<a href="/signal-scorecard#evidence/{k}">{esc(nm[k]["name"])}</a>', "Firing" if m["on"] else "Not firing", esc(m["t"]), "–", V[nm[k]["v"]]] for k, m in Fl["mk"].items() if k in nm] \
            + [[f'<a href="/signal-scorecard#evidence/{k}">{esc(nm[k]["name"])}</a>', "Firing" if x["n"] else "Not firing", (f"{x['n']} stock{'s' if x['n'] != 1 else ''}: " if x["n"] else "") + ", ".join(stock(t, known) for t in x["now"][:6]), pt(x["wk"].get("ex")), V[nm[k]["v"]]] for k, x in Fl["sig"].items() if k in nm]
        add("signals-now", "now", "Trading Signals Firing Today: RSI, Insider Buying, Congress & More", "Signals now",
            "Which verified trading signals are firing today, how they did over the last four weeks, and how they held up in long tests. Updated through the day, free.",
            f"<p>Each signal below was tested on years of prices. The table shows whether its rule is met now (prices to {day(Fl['day'])}), how the last four weeks of cases did against the average S&amp;P 500 stock, in percentage points, and the long-run verdict. A few weeks is mostly luck.</p>"
            + table(["Signal", "Now", "Detail", "Last 4 weeks", "Long-run test"], rows))
        e = Fl["ern"]
        add("earnings-reactions", "react", "How Stocks Move After Earnings: Reactions by Company", "Earnings reactions",
            f"How S&P 500 stocks moved after {e['n']:,} earnings reports: the day itself, the next month and the next three months, for beats and misses.",
            "<p>Moves after earnings reports of today's S&amp;P 500 companies. The day's move is the stock's own. The months after are compared with the S&amp;P 500, in percentage points.</p>"
            + table(["Result", "Reports", "Move that day", "Next month", "Next 3 months"], [[esc(r[0]), f"{r[1]:,}", pt(r[2]) + "%", pt(r[4]), pt(r[6])] for r in e["b"]])
            + "<h3>Newest reports</h3>" + table(["Stock", "Company", "Reacted", "EPS", "Estimate", "Move that day"], [[stock(r[0], known), esc(r[1] or ""), day(r[2]), f"{r[4]:.2f}", f"{r[3]:.2f}", pt(r[6]) + "%"] for r in e["last"][:30]])
            + "<h3>Biggest typical moves</h3>" + table(["Stock", "Company", "Typical move", "Reports"], [[stock(r[0], known), esc(r[1] or ""), f"±{r[2]:.1f}%", str(r[3])] for r in e["typ"][:20]]))
        add("public-flow", "flow", "Insider & Congress Buying Compared With Similar Companies", "Public flow",
            "Companies where insiders or members of Congress are buying, next to a similar company where nobody is. From SEC and congressional filings, free.",
            "<p>Each row pairs a company whose officers and directors, or several members of Congress, have been buying with the closest company in the same industry that has no such buying. RS is price strength over the past year, 1 to 99.</p>"
            + table(["Bought", "Insiders, 90 days", "Congress members buying", "RS", "Similar, no buying", "RS", "Industry"], [[stock(r["a"][0], known), usd(r["ins"]) if r["ins"] else "–", str(r["cb"] or "–"), str(r["a"][3]), stock(r["b"][0], known), str(r["b"][3]), esc(r["ind"])] for r in Fl["div"][:40]]))
        g = Fl["lag"]
        add("disclosure-delays", "flow/lag", "How Late Are Insider & Congress Trade Reports?", "Disclosure delays",
            "How many days insiders and members of Congress take to report their stock trades, by month, with the latest reports. From official filings.",
            f"<p>Insiders must report trades within two business days and members of Congress within 45 days. In the last 30 days {g['now']['f4'][1]}% of {g['now']['f4'][0]:,} insider reports came later than that, and {g['now']['con'][2]} of {g['now']['con'][0]} Congress reports included a trade more than 45 days old. Corrected reports and extensions can look late.</p>"
            + table(["Month filed", "Form 4s", "Late", "Congress reports", "Typical delay, days", "Over 45 days"], [[m[0], f"{m[1]:,}", f"{m[2]:.1f}%", str(m[3]), str(m[4] if m[4] is not None else "–"), "–" if m[5] is None else f"{m[5]}%"] for m in reversed(g["mo"])]))
    tg, ck = P.get("together") or {}, P.get("check") or {}
    R = tg.get("rows") or []
    side = lambda d: {1: "buying", -1: "selling"}.get((d or [0])[0], "–")
    add("moving-together", "together", "Stocks Insiders, Congress & Big Funds Are Buying or Selling Together", "Moving together",
        "Stocks on which company insiders, members of Congress and large fund managers are on the same side, from official filings. Free.",
        f"<p>Three groups report their trades: company insiders (last 90 days), members of Congress (reports from the last 180 days) and large managers (quarter ended {day(tg.get('period'))}). "
        "A stock is listed when at least two lean the same way and none leans the other way.</p>"
        + "".join(f"<h3>{h}</h3>" + table(["Stock", "Company", "Insiders", "Congress", "Large managers"], [[stock(r["t"], known), esc(r.get("n") or ""), side(r.get("i")), side(r.get("c")), side(r.get("q"))] for r in R if r["k"] == k][:40]) for k, h in (("up", "Buying"), ("dn", "Selling")) if any(r["k"] == k for r in R)))
    nm = {"ins": ("Insider trades shown", "SEC Form 4"), "miss": ("Insider trades that should be listed", "SEC daily index"), "house": ("House trades", "Clerk of the House"), "inst": ("Large managers' totals", "SEC Form 13F"), "px": ("Stock prices", "Nasdaq")}
    add("data-check", "check", "Data Check: Our Insider & Congress Numbers vs. Official Filings", "Data check",
        "A random sample of our insider, Congress, fund and price data compared with the official filings every day. Differences are published.",
        "<p>Once a day a separate program opens a random sample of official filings again and compares them with what this site shows. Differences are listed on this page.</p>"
        + (table(["What", "Official source", "Matches", "Checked"], [[a, b, f"{ck[k]['ok']:,}", f"{ck[k]['n']:,}"] for k, (a, b) in nm.items() if ck.get(k) and ck[k]["n"]]) if ck else ""))
    eps = lambda v: "–" if v is None else f"{'−' if v < 0 else ''}${abs(v):.2f}"
    ern = (P.get("calendar") or {}).get("earnings") or []
    X = P.get("expect") or {}; F, Q = X.get("fed") or {}, X.get("opt") or {}
    if F.get("rows"):
        n = F["rows"][0]; pr = lambda v: "under 1%" if v < 1 else "over 99%" if v > 99 else f"{v}%"; rg = lambda a, b: f"{a:.2f}–{b:.2f}%"
        lv = lambda r, v: "–" if not r.get("lv") else f"{r['lv'] * (1 + v / 100):,.{0 if r['lv'] >= 1000 else 2}f}"
        add("market-expectations", "calendar/expect", "Fed Rate Odds & Expected Market Ranges: What Markets Expect", "What markets expect",
            f"Odds for the next Fed decision from futures prices, and likely ranges for the S&P 500, Bitcoin, gold and oil from option prices.",
            f"<p>For the Fed decision on {day(n['d'])}, futures prices imply these odds: cut {pr(n['step'][0])}, no change {pr(n['step'][1])}, hike {pr(n['step'][2])}. The target range is now {rg(F['lo'], F['hi'])}.</p>" +
            table(["Meeting", "Expected rate after", "Most likely range", "Lower than now", "Same as now", "Higher than now"], [[day(r["d"]), f"{r['r']:.2f}%", f"{rg(r['best'][0], r['best'][1])} ({r['best'][2]}%)", *map(pr, r["vs"])] for r in F["rows"]]) +
            (f"<h3>One-month price ranges from options</h3>" + table(["Market", "Likely range", "Down 5% or more", "Up 5% or more"], [[esc(r["n"]), f"{lv(r, r['e']['m']['lo'])} to {lv(r, r['e']['m']['hi'])}", pr(r["e"]["m"]["p"][1]), pr(r["e"]["m"]["p"][2])] for r in Q["rows"] if r["e"].get("m")]) if Q.get("rows") else "") +
            "<p>These are odds implied by prices, not forecasts.</p>")
    add("earnings-calendar", "calendar", "Earnings Calendar This Week: Dates, Times & EPS Estimates", "Earnings calendar",
        "Companies reporting earnings over the next five trading days, with report times and EPS estimates, plus ex-dividend dates and economic releases.",
        "<p>Companies worth $2 billion or more that are due to report over the next five trading days.</p>" + table(["Date", "Stock", "Company", "When", "Fiscal quarter", "EPS estimate", "Same quarter last year"],
        [[day(e["date"]), stock(e["symbol"], known), esc(e["name"]), esc(e["time"]), esc(e.get("quarter") or "–"), eps(e.get("eps_est")), eps(e.get("eps_last_year"))] for e in ern[:60]]))
    coins = (P.get("crypto") or {}).get("coins") or []
    px = lambda v: "–" if v is None else f"${v:,.2f}" if v >= 1 else f"${v:.4g}"
    pc = lambda v: "–" if v is None else f"{v:+.2f}%"
    add("crypto", "crypto", "Live Crypto Prices & Charts: Bitcoin, Ethereum, Solana and the Top 100", "Live crypto prices",
        "Live Bitcoin, Ethereum and top-100 crypto prices with candlestick charts, 24-hour moves, funding rates and Fear & Greed. Free, no sign-up.",
        "<p>The largest coins by market value. The chart above streams live prices; this table shows the last update.</p>" + table(["#", "Coin", "Price", "24h", "7d", "Market cap"],
        [[str(c.get("rank") or ""), f"{esc(c['name'])} ({esc(c['symbol'])})", px(c.get("price")), pc(c.get("d1")), pc(c.get("d7")), usd(c.get("mcap"))] for c in coins[:100]]))
    L = P.get("hlb") or {}
    if (L.get("w") or {}).get("month"):
        sp = lambda v: ("−" if v < 0 else "+") + usd(abs(v))
        who = lambda r: f'<a href="/hyperliquid-wallet-tracker/{r[0]}">{esc(r[1]) if r[1] else r[0][:6] + "…" + r[0][-4:]}</a>'
        lb = lambda k, n: table(["#", "Wallet", "PnL", "Return", "Account value", "Volume"],
                                [[str(i + 1), who(r), sp(r[3]), (f"{r[4]:+.1f}%" if abs(r[4]) < 1e4 else "–"), usd(r[2]), usd(r[5])] for i, r in enumerate(L["w"][k][:n])])
        add("hyperliquid-wallet-tracker", "wallet", "Hyperliquid Wallet Tracker: PnL, Positions & Top Traders", "Hyperliquid wallet tracker",
            "Track any Hyperliquid wallet: open positions, PnL, win rate vs break-even, every completed trade and open orders. Plus top traders. Free, no sign-up.",
            "<p>Paste any Hyperliquid address (0x…) to see its open perp positions with entry, mark and liquidation prices, profit and loss over 24 hours, 7 days, 30 days and all time, "
            "and a trading record rebuilt from its fills: win rate, average win and loss, the break-even win rate, profit factor, typical holding time and results by coin. "
            "Everything comes live from Hyperliquid's public API; nothing is stored and no wallet connection is needed.</p>"
            + f"<p>Hyperliquid's public leaderboard lists {L['n']:,} accounts; {L['up']}% of them are up since they started. The tables rank only accounts that traded at least three times their profit; the others are token vaults and holders, not traders.</p>"
            + "<h3>Top Hyperliquid traders, last 30 days</h3>" + lb("month", 25) + "<h3>Top Hyperliquid traders, all time</h3>" + lb("allTime", 25) + "<h3>Top Hyperliquid traders, last 7 days</h3>" + lb("week", 15),
            faq=[["How do I track a Hyperliquid wallet?", "Paste the wallet's 0x address into the box on this page. The page reads the address's positions, account history, fills and open orders from Hyperliquid's public API and shows them; it refreshes every 30 seconds while open. No wallet connection or sign-up is needed."],
                 ["What is the break-even win rate?", "The win rate at which a trader's average win and average loss would net to zero: average loss divided by the sum of average win and average loss. A trader who wins small and loses big needs a high win rate just to break even, so compare the two numbers, not the win rate alone."],
                 ["Is Hyperliquid wallet data public?", "Yes. Hyperliquid runs on its own blockchain, and positions, trades and balances of every address are public. Addresses are not linked to names unless the owner chooses a display name on the leaderboard."],
                 ["Who are the top traders on Hyperliquid?", f"The tables on this page list the accounts with the highest profit over 30 days, 7 days and all time from Hyperliquid's public leaderboard, refreshed hourly. Past profit says nothing about future results; many top accounts made most of their gain from a few large bets or from tokens they hold."]])
    O = P.get("hlo") or {}
    if O.get("g") or O.get("fed"):
        from zoneinfo import ZoneInfo
        et = lambda u: datetime.fromtimestamp(u, ZoneInfo("America/New_York")).strftime("%b %-d, %-I:%M %p ET")
        ch = lambda v: "–" if v is None else f"{v * 100:.0f}%"
        G = [g for g in O.get("g") or [] if g["st"] > (O.get("at") or 0) - 3 * 3600][:30]
        fed = O.get("fed") or {}
        fedp = ""
        if fed.get("o"):
            fut = dict(zip(("Cut", "No change", "Hike"), fed.get("fut") or []))
            fedp = (f"<h3>Fed decision, {esc(fed.get('label') or '')}</h3>" + table(["Outcome", "Hyperliquid", "Fed funds futures"],
                    [[esc(r[0]), ch(r[2]), f"{fut[r[0]]}%" if r[0] in fut else "–"] for r in fed["o"]]))
        F = "".join(f"<h3>{esc(f['lg'])} winner ({esc(f.get('season') or '')})</h3>" + table(["Team", "Hyperliquid chance"], [[esc(r[0]), ch(r[2])] for r in f["o"]]) for f in O.get("f") or [])
        add("hyperliquid-outcomes", "outcomes", "Hyperliquid Outcome Markets: Live Odds for Games, Season Winners & the Fed", "Hyperliquid outcome markets",
            "Live odds from Hyperliquid's outcome markets: NBA, NFL, college football and soccer games, season winners and the Fed decision, with 24h volume. Free.",
            "<p>Hyperliquid's outcome markets trade shares that pay $1 if something happens and $0 if not, so a share's price is the chance the market gives it. "
            "This page lists every open market with its price, the price a day ago and 24-hour volume. The Fed market is shown next to the odds worked out from fed funds futures.</p>"
            + "<h3>Next games</h3>" + table(["Start", "League", "Game", "Hyperliquid chances", "24h volume"],
                [[et(g["st"]), esc(g["lg"]), esc(" vs ".join(r[0] for r in g["o"] if r[0] != "Draw")), " · ".join(f"{esc(r[0])} {ch(r[2])}" for r in g["o"]), usd(g.get("vol") or 0)] for g in G])
            + fedp + F,
            faq=[["What are Hyperliquid outcome markets?", "Markets on Hyperliquid where each share pays $1 if an outcome happens (a team wins, the Fed hikes) and $0 if not. The share price, between $0 and $1, reads as the chance traders give that outcome."],
                 ["How is the chance worked out?", "From Hyperliquid's mark price for the outcome's share: the median of the best buy order, the best sell order and the last trade. Thin markets with little volume can be far from other sources."],
                 ["Why don't the chances add up to 100%?", "Each outcome of a soccer match (win, draw, loss) trades on its own, so their prices can add to a little more or less than 100%, and the gap widens in thin markets."]])
    secs = (P.get("screener") or {}).get("sectors") or []
    add("heatmap", "markets/heat", "S&P 500 Heatmap: Stocks by Sector, Size and Daily Move", "S&P 500 heatmap",
        "S&P 500 heat map grouped by sector, sized by market value and colored by the day's move, with world indexes and the Treasury yield curve.",
        "<p>How each S&amp;P 500 sector moved in the latest session.</p>" + table(["Sector", "1 day", "5 days"], [[esc(s["sector"]), pc(s.get("d1")), pc(s.get("d5"))] for s in secs]))
    F = {f["symbol"]: f for f in (P.get("funds") or {}).get("all", [])}
    fee = lambda f: "–" if f.get("expense") is None else f"{float(f['expense']):.2f}%"
    frow = lambda f: [stock(f["symbol"], known), esc(f.get("name") or ""), fee(f), usd(f.get("aum")), pc(f.get("y1")), pc(f.get("r5")), "–" if f.get("yield") is None else f"{f['yield']:.2f}%", "★" * int(f["ms"]) if f.get("ms") else "–"]
    grp = (P.get("funds") or {}).get("index_groups") or {}
    add("index-funds", "index", "Cheapest Index Funds Compared: S&P 500, Total Market, Nasdaq-100 & More", "Index funds compared by cost",
        "Compare index funds that track the same index by expense ratio, size and return, and see what fees cost you over time.",
        "".join(f"<h3>{esc(g)}</h3>" + table(["Fund", "Name", "Expense ratio", "Size", "1 year", "5 years, per year", "Yield", "Morningstar"],
                [frow(f) for f in sorted((F[s] for s in syms if s in F), key=lambda f: 9 if f.get("expense") is None else float(f["expense"]))]) for g, syms in grp.items()))
    add("etf-screener", "funds", "ETF & Mutual Fund Screener: Returns, Fees and Yields", "ETF and fund screener",
        "Compare widely held ETFs and mutual funds by return, expense ratio, yield and size. Free, no sign-up.",
        "<p>Morningstar ratings are only available for mutual funds in our data. The app version of this page has filters for fee, yield, 5-year return and size.</p>" + table(["Fund", "Name", "Expense ratio", "Size", "1 year", "5 years, per year", "Yield", "Morningstar"], [frow(f) for f in sorted(F.values(), key=lambda f: -(f.get("aum") or 0))[:60]]))
    add("stock-screener", "screener", "Free Stock Screener for Day Trading, Swing Trading & Investing", "Stock screener",
        f"Screen about {P.get('scr_n') or 3300:,} U.S. stocks on 114 measures: gap, relative volume, float, short interest, RSI, trend, valuation, quality and insider buying. Free.",
        (P.get("scr_html") or "") + "<h3>Day trading</h3><p>Gap at the open, relative volume adjusted for the time of day, float and float traded, average true range, distance from VWAP, opening-range breaks, "
        "and pre-market and after-hours moves.</p><h3>Swing trading</h3><p>Relative strength rank, trend template, distance from the 20, 50, 150 and 200-day averages, 20-day breakouts, RSI, ADX, "
        "MACD, Bollinger bands and volatility contraction.</p><h3>Funds and long-term investing</h3><p>EV/EBITDA, free cash flow yield, return on invested capital, Piotroski F-score, Altman Z-score, accruals, "
        "estimate changes, 12-month momentum, beta, and value, quality, growth, momentum and stability scores.</p><h3>Smart money</h3><p>Insider purchases, disclosed trades by members of Congress, and "
        "whether large 13F managers are adding or cutting.</p>"
        "<h3>S&amp;P 500 stocks</h3><p>" + " · ".join(f'<a href="/stock/{quote(s, safe="")}">{esc(n)} ({esc(s)})</a>' for s, n in sorted((x for x in P.get("names") or []), key=lambda x: x[1])) + "</p>")
    r, b = ((P.get("sigstats") or {}).get(k) or {} for k in ("rules", "baseline"))
    r, b = (r.get("down 15%+ in 30 days") or {}).get("21"), b.get("21")
    sess = f", as of {day(P['sess'])}" if P.get("sess") else ""
    low = sorted((x for x in P.get("fscreen") or [] if x.get("m1") is not None and x["m1"] <= -15), key=lambda x: x["m1"])
    if r and b:
        rec = (f"From 2016 to 2026 there were {r['n']:,} cases. Over the next 30 days they gained {r['avg']}% on average, against {b['avg']}% for any S&P 500 stock, and {r['up']:.0f}% of them rose. "
               f"The worst tenth lost more than {abs(r['p10']):.0f}%.")
        add("oversold-stocks", "screener/oversold", "Oversold S&P 500 Stocks Today: Down 15%+ in 30 Days, With the Track Record", "Oversold S&P 500 stocks",
            f"{len(low)} S&P 500 stocks are down 15% or more in 30 days. See the list, and what happened next in {r['n']:,} past cases.",
            f'<p><b>Scorecard verdict: {V[next((x["v"] for x in E if x["id"] == "oversold"), "mixed")].lower()}. Buying these stocks has trailed simply holding the same stocks since mid-2021</b> (12.0% a year against 13.8%). <a href="/signal-scorecard#evidence/oversold">See the test</a></p>'
            f"<p>{len(low)} S&amp;P 500 stocks are down 15% or more over the last 30 days{sess}. {esc(rec)}</p>" + table(["Stock", "Company", "Price", "30 days", "1 day"],
            [[stock(x["s"], known), esc(x["n"]), f"${x['p']:,.2f}", pc(x["m1"]), pc(x.get("d1"))] for x in low[:60]]),
            faq=[["Do oversold stocks bounce back?", f"On average a little more than other stocks, but not reliably. {rec} The test uses today's S&P 500 members, which makes past results look better than they were."],
                 ["Is buying oversold stocks a good strategy?", "It has not been lately. Buying every S&P 500 stock that fell 15% or more returned 12.0% a year from mid-2021 to 2026, against 13.8% for holding the same stocks."]])
    best = lambda k, rev=True, n=25: sorted((x for x in P.get("fscreen") or [] if x.get(k) is not None), key=lambda x: x[k], reverse=rev)[:n]
    add("sectors", "sector", "Stock Market Sectors Today: Performance of All 11 S&P 500 Sectors", "Stock market sectors",
        "How each S&P 500 sector is doing today and over five days, with the stocks, heatmap and news for each sector in the app. Free.",
        "<p>The S&amp;P 500 is split into 11 sectors. Open one for its heatmap, biggest movers and news.</p>" + table(["Sector", "Stocks", "1 day", "5 days"], [[esc(x["sector"]), str(x.get("count") or "–"), pc(x.get("d1")), pc(x.get("d5"))] for x in secs]))
    add("leaderboards", "leaders", "S&P 500 Leaderboards: Biggest Dividends, Best Margins, Cash Flow & More", "S&P 500 leaderboards",
        "S&P 500 companies ranked by dividend yield, return on equity, free cash flow yield, margins and more, from SEC filings. Free.",
        "<p>The app has 17 rankings. Two of them:</p><h3>Highest dividend yield</h3>" + table(["Stock", "Company", "Dividend yield"], [[stock(x["s"], known), esc(x["n"]), f"{x['dy']:.2f}%"] for x in best("dy")])
        + "<h3>Highest net margin</h3>" + table(["Stock", "Company", "Net margin"], [[stock(x["s"], known), esc(x["n"]), f"{x['nm']:.1f}%"] for x in best("nm")]))
    add("world-markets", "markets/wei", "World Stock Markets, Treasury Yields & S&P 500 Heatmap", "World markets",
        "39 world stock indexes with returns from 1 day to 5 years in local currency or U.S. dollars, plus currencies, commodities and Treasury yields. Free.",
        _world(P))
    add("portfolio", "portfolio", "Free Portfolio Tracker: No Account, Saved in Your Browser", "Portfolio tracker",
        "Track a stock, fund or crypto portfolio with live prices, gains and a comparison to the S&P 500. No account: it is saved in your browser.",
        "<p>Enter trades for any stock, fund or coin. The page shows cost, value, gains, and how the same money would have done in the S&amp;P 500. Everything is stored in your own browser, and you can save a backup file.</p>")
    add("watchlist", "portfolio/wl", "Free Stock Watchlist With Insider Trades, Earnings & News", "Stock watchlist",
        "Follow up to 100 tickers with live prices, next earnings, insider buys and Congress trades. No account: it is saved in your browser.",
        "<p>Paste your tickers or import a CSV file. The page shows prices, next earnings and dividends, and what is new on your stocks: insider buys, trades by members of Congress and large moves.</p>")
    g = P.get("gov") or {}
    if g.get("co"):
        G, gk = g["co"], {x["t"] for x in g["co"]}
        per = f"the 12 months to {datetime.strptime(g['to'], '%Y-%m-%d'):%B %Y}"
        tops = ", ".join(f"{x['n']} ({usd(x['c'])})" for x in G[:5])
        dep = sorted((x for x in G if x.get("sh") and x["sh"] >= 25), key=lambda x: -x["sh"])
        add("government-contractors", "gov", "Largest Government Contractors: Stocks Ranked by U.S. Contract Dollars", "Government contractor stocks",
            f"{len(G)} listed companies ranked by U.S. government contract dollars, with share of sales, latest large awards and defense ETFs. Free.",
            f"<p>The U.S. government's largest listed contractors in {per} were {esc(tops)}. Figures are contract dollars committed, from USAspending.gov.</p>"
            + table(["Stock", "Company", "Contracts, 12 months", "Year before", "Compared with yearly sales"], [[stock(x["t"], gk), esc(x["n"]), usd(x["c"]), usd(x["p"]) if x.get("p") else "–", f"{x['sh']:.0f}%" if x.get("sh") else "–"] for x in G])
            + "<h3>Latest large contracts</h3>" + table(["Date", "Stock", "Amount", "Agency", "For"], [[day(x["d"]), stock(x["t"], gk), usd(x["a"]), esc(x["ag"]), esc(x["w"])] for x in g["aw"][:25]])
            + '<p class="note">Defense Department contracts reach this database about 90 days late, so the ranking ends at the last complete month; other agencies take a few days.</p>',
            faq=[["Which stocks get the most money from the U.S. government?", f"In {per}: {tops}. These are contract dollars, not grants or benefit payments."],
                 *([["Which companies depend most on government contracts?", "Compared with their yearly sales: " + ", ".join(f"{x['n']} ({x['sh']:.0f}%)" for x in dep[:6]) + ". Contracts are often paid out over several years, so this is a rough guide."]] if dep else []),
                 *([[q, a] for q, a in qa if q == "Do stocks go up after winning a government contract?"])])
    F, sm = P.get("filings") or {}, ins_ok
    if F.get("own"):
        big = [r for r in F["own"] if r[4] == "D"]
        src = lambda ref: (lambda c, a: f'<a href="https://www.sec.gov/Archives/edgar/data/{c}/{a.replace("-", "")}/{a}-index.htm" rel="noopener">Filing</a>')(*ref.split("/"))
        add("activist-stakes", "filings", "Activist Stakes: Latest 13D & 13G Filings Over 5%", "Activist stakes and 13D filings",
            "Investors who just disclosed a stake above 5% in a U.S. company, from SEC 13D and 13G filings. Holder, size and link to the filing. Free.",
            "<p>Anyone who passes 5% of a company's shares must report it to the SEC. A 13D is for holders who may try to influence the company; a 13G is for passive holders.</p>"
            + table(["Filed", "Stock", "Company", "Holder", "Stake", "Form", "Source"], [[day(r[0]), stock(r[1], sm), esc(r[2]), esc(r[3]), f"{r[6]:g}%", "Update" if r[5] else "New stake", src(r[8])] for r in big[:50]]),
            faq=[["What is a 13D filing?", "A report to the SEC by anyone who owns more than 5% of a company's shares and may try to influence it. Activist investors use it. It is due within five business days of passing 5%."],
                 ["What is the difference between a 13D and a 13G?", "Both report stakes above 5%. A 13G is a shorter form for passive holders such as index fund managers. A 13D is for holders who may push for change."]])
        from .filings import K8
        add("8-k-filings", "filings/ev", "Latest 8-K Filings: Company News Reported to the SEC", "Latest 8-K filings",
            "Major company events filed with the SEC in the last 30 days: deals, executive changes, layoffs, bankruptcies and more, in plain words. Free.",
            "<p>U.S. companies must report important events on Form 8-K within four business days.</p>"
            + table(["Filed", "Stock", "Company", "What happened", "Source"], [[day(r[0]), stock(r[1], sm), esc(r[2]), esc("; ".join(K8[i] for i in r[3] if i in K8)), src(r[4])] for r in [r for r in F["ev"] if any(i in K8 and i[0] != "7" and i != "8.01" for i in r[3])][:50]]))
    if any((F.get("ipo") or {}).values()):
        I, name = F["ipo"], lambda r: esc(r["n"]) + (f" ({esc(r['s'])})" if r["s"] else "")
        t3 = lambda L, h: table(["Company", "Price", "Raising", h], [[name(r), esc("$" + r["p"]) if r["p"] else "–", usd(r["v"]) if r["v"] else "–", day(r["d"])] for r in L[:40]])
        add("ipo-calendar", "filings/ipo", "IPO Calendar: Upcoming IPOs, Recent Pricings & New Filings", "IPO calendar",
            "Expected U.S. IPOs, recently priced deals and companies that just filed to go public, with price and size. SPACs included. Free.",
            ("<h3>Expected</h3>" + t3(I["upcoming"], "Expected") if I.get("upcoming") else "") + ipo_wait(I.get("pend") or [], src) + "<h3>Recently priced</h3>" + t3(I["priced"], "Priced") + "<h3>New filings to go public</h3>" + t3(I["filed"], "Filed"))
    O = P.get("options") or {}
    if O.get("rows"):
        R = sorted(O["rows"], key=lambda r: -(r["cv"] + r["pv"]))
        add("options-activity", "options", "Options Activity: Put/Call Ratios & Unusual Options Volume", "Options activity",
            f"Put/call ratios, implied volatility and expected moves for the {len(R)} most traded stocks and ETFs, plus contracts trading above their open interest. Free.",
            f"<p>Figures for {day(O.get('traded') or O['day'])}, after the close. Across these names, {O['pcv']} puts traded for every call.</p>"
            + table(["Stock", "Contracts traded", "Put/call by volume", "Implied volatility", "Expected move"], [[stock(r["s"], sm), f"{r['cv'] + r['pv']:,}", f"{r['pv'] / r['cv']:.2f}" if r["cv"] else "–", f"{r['iv']:.0f}%" if r["iv"] else "–", f"±{r['mv']:.1f}% by {day(r['md'])}" if r["mv"] else "–"] for r in R[:60]])
            + "<h3>Contracts trading above their open interest</h3>" + table(["Stock", "Contract", "Volume", "Open interest", "Estimated value"], [[stock(u[0], sm), f"{day(u[2])} ${u[3]:g} {'call' if u[1] == 'C' else 'put'}", f"{u[5]:,}", f"{u[6]:,}", usd(u[8])] for u in O["u"][:30]]),
            faq=[["What does unusual options volume mean?", "More contracts traded in a day than were open that morning, so many are new positions. The public data doesn't show whether they were bought or sold, so it isn't proof of a bet on a rise or fall."],
                 ["What is the put/call ratio?", "Puts traded divided by calls traded. Above 1 means more puts than calls. Many puts are bought as insurance, so a high ratio is not a clear sell signal."]])
    add("strategy-tester", "tester", "Free Strategy Tester: Backtest a Trading Rule on Any Stock", "Rule tester",
        "Backtest moving averages, RSI, breakouts and dip buying on any stock, ETF or coin, with costs, worst drop and a comparison to buy and hold. Free, no sign-up.",
        "<p>Pick a ticker and a rule. The page shows the return per year, worst drop, number of trades and result in each half of the period, next to simply holding. Signals are traded at the next day's close and every trade has a cost.</p>",
        faq=[["Does a good backtest mean a strategy will work?", "No. With enough tries some setting always looks good by chance. Check that it beat holding in both halves of the period, over many trades and on several tickers."]])
    add("about", "about", "About Capital Circuit: Data Sources, Methods & Privacy", "About this site",
        "Where Capital Circuit's market data comes from, how the market brief is written, and what we store.", "")
    return S


def home(P):
    """The home page's facts as plain HTML, for readers without JavaScript (most AI crawlers). The app removes it and shows the same data."""
    known = {s for s, _ in P.get("names") or []}
    pc = lambda v: "–" if v is None else f"{v:+.2f}%".replace("-", "−")
    # yields move in basis points, not percent
    mv = lambda x, k: pc(x.get(k)) if "yield" not in x["name"].lower() or x.get(k) is None else f"{(x['last'] - x['last'] / (1 + x[k] / 100)) * 100:+.0f} bp".replace("-", "−")
    out = [f"<h2>Stock market today</h2><p>Updated {esc(P.get('time_label') or '')}. Moves are from the latest U.S. session.</p>"]
    for line in (P.get("ai") or "").split("\n"):
        if line.strip():
            h = re.fullmatch(r"\*\*(.+?)\*\*", line.strip())
            out.append(f"<h3>{esc(h[1])}</h3>" if h else f"<p>{esc(line.replace('**', '').strip())}</p>")
    out.append("<h3>Markets</h3>" + table(["Market", "Last", "1 day", "5 days", "1 month"],
               [[esc(x["name"]), f"{x['last']:,.2f}", *(mv(x, k) for k in ("d1", "d5", "m1"))] for x in P.get("indices") or [] if x.get("last") is not None]))
    S = P.get("screener") or {}
    for k, t in (("gainers", "Biggest S&amp;P 500 gainers today"), ("losers", "Biggest S&amp;P 500 losers today")):
        if S.get(k):
            out.append(f"<h3>{t}</h3>" + table(["Stock", "Company", "Price", "1 day", "Likely driver"], [[stock(x["symbol"], known), esc(x["name"]), f"${x['price']:,.2f}", pc(x["d1"]), esc(next((w for w in x.get("why") or [] if not w.startswith("no clear driver")), "–"))] for x in S[k][:8]]))
    if P.get("huge_buys"):
        g = {}   # one row per insider and stock (one person's run of buys otherwise fills the table), newest first
        for e in P["huge_buys"]:
            k = (e["ticker"], person(e.get("owner")))
            r = g.setdefault(k, {"ticker": e["ticker"], "owner": k[1], "date": e["date"], "value": 0, "n": 0})
            r["date"], r["value"], r["n"] = max(r["date"], e["date"]), r["value"] + (e.get("value") or 0), r["n"] + 1
        rows = sorted(g.values(), key=lambda r: r["date"], reverse=True)[:8]
        out.append("<h3>Latest insider buying</h3>" + table(["Latest", "Stock", "Insider", "Bought"], [[day(r["date"]), stock(r["ticker"], known), esc(r["owner"]), usd(r["value"]) + (f" ({r['n']} buys)" if r["n"] > 1 else "")] for r in rows]))
    if P.get("congress"):
        out.append("<h3>Latest Congress trades</h3>" + table(["Filed", "Member", "Stock", "Type", "Amount"], [[day(t["filed"]), esc(clean_name(t["politician"])), stock(t["ticker"], known), esc(t["type"].title()), esc(t["amount"])] for t in P["congress"][:8]]))
    out.append("<h3>More on Capital Circuit</h3><p>Capital Circuit is a free market research site built on public records. No account is needed.</p><ul>" + "".join(f'<li><a href="{u}">{t}</a>: {d}</li>' for u, t, d in (
        ("/signal-scorecard", "Verified signals", "trading signals that held up in tests on real prices"),
        ("/signals-now", "Signals now", "which verified signals are firing today"), ("/moving-together", "Moving together", "stocks insiders, Congress and large managers are buying or selling at the same time"), ("/data-check", "Data check", "our numbers against the official filings, every day"), ("/earnings-reactions", "Earnings reactions", "how stocks move after they report"),
        ("/public-flow", "Public flow", "insider and Congress buying compared with similar companies"), ("/disclosure-delays", "Disclosure delays", "how late trades are reported"),
        ("/insider-buying", "Insider buying", "large purchases by company executives and directors"), ("/congress-trades", "Congress stock trades", "what House members and senators disclosed"),
        ("/government-contractors", "Government contractors", "stocks ranked by U.S. government contract dollars"),
        ("/hyperliquid-wallet-tracker", "Hyperliquid wallet tracker", "any wallet's positions, PnL and trades, and the top traders"),
        ("/hyperliquid-outcomes", "Hyperliquid outcome markets", "live odds for games, season winners and the Fed decision"),
        ("/institutions", "Institutional holdings", "what large managers own, from 13F filings"), ("/activist-stakes", "Activist stakes", "new 13D and 13G filings above 5%"), ("/8-k-filings", "8-K filings", "company news reported to the SEC"), ("/ipo-calendar", "IPO calendar", "expected, priced and newly filed"), ("/options-activity", "Options activity", "put/call ratios and unusual contracts"), ("/strategy-tester", "Rule tester", "backtest a rule on any ticker"), ("/stock-screener", "Stock screener", "about 3,300 U.S. stocks on 114 measures"),
        ("/earnings-calendar", "Earnings calendar", "who reports this week"), ("/heatmap", "S&amp;P 500 heatmap", "sectors and stocks by size and move"), ("/index-funds", "Index funds", "compared by cost"),
        ("/etf-screener", "ETF screener", "returns, fees and yields"), ("/crypto", "Crypto prices", "the top 100 coins"), ("/sectors", "Sectors", "performance of the 11 S&amp;P 500 sectors"), ("/leaderboards", "Leaderboards", "S&amp;P 500 companies ranked by dividends, margins and more"), ("/world-markets", "World markets", "indexes, rates, commodities"), ("/watchlist", "Watchlist", "saved in your browser"), ("/about", "About", "sources, methods and privacy"))) + "</ul>")
    return "".join(out)


def ipo_wait(L, src):
    """Companies waiting to list (bot/ipos.py): those with a date, an exchange registration or a price range first."""
    if not L:
        return ""
    p2 = lambda v: f"${v:g}" if v == int(v) else f"${v:.2f}"
    rng = lambda r: r.get("lo") and r["lo"] != r["hi"]
    st = lambda r: ("Week of " if r.get("wk") else "") + day(r["w"]) if r.get("w") else f"Registered with exchange {day(r['a'])}" if r.get("a") else "Price range set" if rng(r) else "No date or price range yet"
    near = [r for r in L if r.get("w") or r.get("a") or rng(r)]
    return (f"<h3>Waiting to go public</h3><p>{len(L)} companies have filed with the SEC for a first listing on a U.S. exchange and are not trading yet. {len(near)} have an expected date, a price range or an exchange registration. Dates often slip.</p>"
            + table(["Company", "Status", "Price", "Raising", "Exchange", "Source"], [[esc(r["n"]) + (f" ({esc(r['s'])})" if r.get("s") else ""), st(r), (p2(r["lo"]) + ("–" + p2(r["hi"]) if rng(r) else "")) if r.get("lo") else "–", usd(r["v"]) if r.get("v") else "–", esc(r.get("x") or "–"), src(r["ref"]) if r.get("ref") else "–"] for r in near + [r for r in L if r not in near]]))


def scanned(docs, floor=3e8):
    """Stocks from the last market scan worth $300M or more (their pages have a chart, statistics, peers and news)."""
    try:
        J = json.loads((docs / "scan.json").read_text())
        s, c = J["cols"].index("s"), J["cols"].index("cap")
        return [r[s] for r in J["rows"] if (r[c] or 0) >= floor]
    except Exception:
        return []


def scan_names(docs):
    try:
        J = json.loads((docs / "scan.json").read_text())
        s, n = J["cols"].index("s"), J["cols"].index("n")
        return {r[s]: r[n] for r in J["rows"]}
    except Exception:
        return {}


def screener_table(docs, known):
    """The 100 largest stocks from the last scan, so the screener page shows results before any code has run."""
    try:
        J = json.loads((Path(docs) / "scan.json").read_text())
        rows = [dict(zip(J["cols"], r)) for r in J["rows"]]
    except Exception:
        return "", 0, 0
    pc, f1 = (lambda v: "–" if v is None else f"{v:+.1f}%"), (lambda v: "–" if v is None else f"{v:.1f}")
    rows.sort(key=lambda r: -(r.get("cap") or 0))
    return ("<h3>100 largest of the stocks in the screener</h3>" + table(["Stock", "Company", "Price", "1 day", "1 month", "1 year", "Market cap", "P/E", "RSI"],
            [[stock(r["s"], known), esc(r["n"]), f"${r['p']:,.2f}", pc(r.get("d1")), pc(r.get("m1")), pc(r.get("y1")), usd(r.get("cap")), f1(r.get("pe")), "–" if r.get("rsi") is None else f"{r['rsi']:.0f}"] for r in rows[:100]]), len(rows), 0)



# Ready-made screens with their own addresses (/stock-screener/<slug>). Filters use the same keys and units as docs/screener.js
# (a missing value never matches); "route" opens the same screen in the app. Lists to research, never presented as signals.
# [slug, h1, title variants, what it is (sentence), filters, sort key (- = high first), shown columns, faq]
SCREENS = [
    ["stocks-congress-is-buying", "Stocks Congress is buying", ("Stocks Congress Is Buying: Latest Disclosed Purchases", "Stocks Congress Is Buying"),
     "Stocks that at least one member of Congress disclosed buying in the last 45 days, under the STOCK Act.", {"cg": [1, None]}, "-cg", ["cg", "ib", "m1", "pe"],
     [["Where does this data come from?", "Members of Congress must report stock trades within 45 days under the STOCK Act. We read the House and Senate disclosures and count each member once per stock."],
      ["Do stocks bought by Congress beat the market?", "Our own test of following disclosed Congress purchases is on the signal scorecard. Reports arrive up to 45 days late, so the buy is often old news by the time it is public."]]],
    ["stocks-with-several-insiders-buying", "Stocks with several insiders buying", ("Stocks With Several Insiders Buying (Cluster Buys)", "Cluster Insider Buying: Stocks"),
     "Stocks where two or more different executives, directors or large owners bought shares on the open market in the last 30 days (SEC Form 4).", {"inb": [2, None]}, "-ib", ["inb", "ib", "hi", "cap"],
     [["What is a cluster buy?", "A cluster buy is when several insiders at the same company buy its stock within a short time, usually counted as two or more in 30 days."]]],
    ["insiders-buying-the-dip", "Insiders buying the dip", ("Insiders Buying the Dip: Stocks 20%+ Below Their High", "Insiders Buying the Dip"),
     "Stocks 20% or more below their 52-week high where insiders bought $50,000 or more in the last 30 days.", {"ib": [5e4, None], "hi": [None, -20]}, "-ib", ["ib", "inb", "hi", "m3"], []],
    ["stocks-big-funds-are-buying", "Stocks big funds are buying", ("Stocks Big Funds Are Buying: 13F Adds vs Cuts", "Stocks Big Funds Are Buying"),
     "S&P 500 stocks where at least 15 more of the large 13F managers we track added shares than cut them last quarter.", {"mg": [15, None]}, "-mg", ["mg", "nh", "m3", "pe"],
     [["How current is 13F data?", "Managers file 13F reports up to 45 days after each quarter ends, so these holdings can be up to four and a half months old."]]],
    ["most-shorted-stocks", "Most shorted stocks", ("Most Shorted Stocks: Highest Short Interest (% of Float)", "Most Shorted Stocks"),
     "Stocks with 20% or more of their freely traded shares sold short, worth $300 million or more.", {"sf": [20, None], "cap": [3e8, None]}, "-sf", ["sf", "dtc", "ssc", "m1"],
     [["What is short interest?", "Short interest is the number of shares sold short and not yet bought back, shown here as a share of the float. Exchanges report it twice a month, so it lags by about two weeks."],
      ["What is days to cover?", "Shares sold short divided by average daily volume: roughly how many days of normal trading it would take for all short sellers to buy back."]]],
    ["short-interest-rising", "Short interest rising", ("Short Interest Rising: Stocks Shorts Are Piling Into", "Short Interest Rising"),
     "Stocks where short interest grew 25% or more in a month and now covers at least 8% of the float.", {"ssc": [25, None], "sf": [8, None]}, "-ssc", ["ssc", "sf", "dtc", "m1"], []],
    ["high-dividend-stocks", "High dividend stocks", ("High Dividend Stocks: 3–8% Yields With Manageable Debt", "High Dividend Stocks"),
     "Profitable companies worth $2 billion or more that yield 3% to 8%, with net debt under 3.5 times EBITDA.", {"dy": [3, 8], "nd": [None, 3.5], "nm": [5, None], "cap": [2e9, None]}, "-dy", ["dy", "nd", "pe", "y1"],
     [["Why leave out yields above 8%?", "Very high yields often mean the share price has fallen because investors expect a dividend cut."]]],
    ["undervalued-stocks", "Deep value stocks", ("Undervalued Stocks: EV/EBITDA Under 8, 8%+ FCF Yield", "Deep Value Stocks"),
     "Companies worth $300 million or more with EV/EBITDA under 8 and a free cash flow yield of 8% or more.", {"ee": [None, 8], "fy": [8, None], "cap": [3e8, None]}, "-fy", ["ee", "fy", "pe", "de"], []],
    ["stocks-buying-back-shares", "Stocks buying back shares", ("Stocks Buying Back Shares: Share Count Down 3%+", "Stocks Buying Back Shares"),
     "Companies whose share count fell 3% or more over the past year, from SEC filings.", {"shc": [None, -3]}, "shc", ["shc", "dy", "fy", "pe"], []],
    ["stocks-near-52-week-high", "Stocks near their 52-week high", ("Stocks Near 52-Week Highs Today", "Stocks Near 52-Week Highs"),
     "Stocks worth $2 billion or more trading within 3% of their 52-week high.", {"hi": [-3, None], "cap": [2e9, None]}, "-rs", ["hi", "rs", "m3", "y1"], []],
    ["stocks-near-52-week-low", "Stocks near their 52-week low", ("Stocks Near 52-Week Lows Today", "Stocks Near 52-Week Lows"),
     "Stocks worth $2 billion or more trading within 5% of their 52-week low.", {"lo": [None, 5], "cap": [2e9, None]}, "lo", ["lo", "hi", "m3", "pe"], []],
    ["momentum-stocks", "Momentum stocks", ("Momentum Stocks: Up 40%+ Over 12 Months", "Momentum Stocks"),
     "Stocks worth $2 billion or more, up 40% or more over 12 months (skipping the latest month) and above their 200-day average.", {"mom": [40, None], "cap": [2e9, None], "t200": [0, None]}, "-mom", ["mom", "rs", "t200", "pe"], []],
    ["low-volatility-stocks", "Low volatility stocks", ("Low Volatility Stocks: Beta Under 0.7", "Low Volatility Stocks"),
     "Stocks worth $2 billion or more with a beta under 0.7 and yearly volatility under 22%.", {"beta": [None, 0.7], "vol1": [None, 22], "cap": [2e9, None]}, "beta", ["beta", "vol1", "dy", "y1"], []],
    ["quality-growth-stocks", "Quality growth stocks", ("Quality Growth Stocks: 15%+ Growth, Margins and ROE", "Quality Growth Stocks"),
     "Companies worth $1 billion or more with revenue up 15%+, and operating margin and return on equity both 15%+.", {"rg": [15, None], "om": [15, None], "roe": [15, None], "cap": [1e9, None]}, "-rg", ["rg", "om", "roe", "pe"], []],
    ["unusual-volume-stocks", "Unusual volume stocks", ("Unusual Volume Stocks Today: 3x Normal Volume", "Unusual Volume Stocks"),
     "Stocks trading at three times their normal volume for the time of day, with $10 million or more traded.", {"rv": [3, None], "dv": [1e7, None]}, "-rv", ["rv", "d1", "dv", "cap"], []],
]
FMT = {"cg": ("Congress buyers", "n"), "ib": ("Insiders bought", "$"), "inb": ("Insiders", "n"), "hi": ("From 52w high", "%"), "lo": ("Above 52w low", "%"), "m1": ("1 month", "%"), "m3": ("3 months", "%"),
       "y1": ("1 year", "%"), "mom": ("12–1 month", "%"), "pe": ("P/E", "x"), "cap": ("Market cap", "$"), "mg": ("Funds adding − cutting", "n+"), "nh": ("Held by funds", "%0"), "sf": ("Short % float", "%0"),
       "dtc": ("Days to cover", "x"), "ssc": ("Short change, 1 mo", "%"), "dy": ("Dividend yield", "%2"), "nd": ("Net debt / EBITDA", "x"), "ee": ("EV/EBITDA", "x"), "fy": ("FCF yield", "%2"),
       "de": ("Debt / equity", "x"), "shc": ("Share count, 1 yr", "%"), "rs": ("RS rank", "n"), "t200": ("vs 200-day", "%"), "beta": ("Beta", "x"), "vol1": ("Volatility", "%0"),
       "rg": ("Revenue growth", "%"), "om": ("Operating margin", "%0"), "roe": ("ROE", "%0"), "rv": ("Relative volume", "x"), "d1": ("Today", "%"), "dv": ("Traded today", "$")}


def _f(k, v):
    if v is None:
        return "–"
    t = FMT[k][1]
    return (usd(v) if t == "$" else f"{v:+.1f}%" if t == "%" else f"{v:.0f}%" if t == "%0" else f"{v:.2f}%" if t == "%2" else f"{v:.1f}" if t == "x"
            else f"{v:+.0f}" if t == "n+" else f"{v:.0f}")


def _route(f, sort):
    """The app's share-link format (docs/screener.js pack/unpack, v=2)."""
    num = lambda v: str(int(v)) if float(v).is_integer() else f"{v}"
    parts = [f"{k}~{op}~{num(v)}" for k, (a, b) in f.items() for op, v in ((">", a), ("<", b)) if v is not None]
    k = sort.lstrip("-")
    return f"screener/v=2&f={','.join(parts)}&s={k}~{-1 if sort.startswith('-') else 1}"


def screens(docs, known, sess):
    """Pages for SCREENS, from the last scan. Fewer than 5 matches = noindex (thin page), but still reachable."""
    try:
        J = json.loads((Path(docs) / "scan.json").read_text())
        rows = [dict(zip(J["cols"], r)) for r in J["rows"]]
    except Exception:
        return {}, ""
    today, out = date.today().isoformat(), {}
    asof = f" as of {day(sess)}" if sess else ""
    for slug, h1, titles, what, f, sort, show, faq in SCREENS:
        k = sort.lstrip("-")
        hit = [r for r in rows if all(r.get(m) is not None and (a is None or r[m] >= a) and (b is None or r[m] <= b) for m, (a, b) in f.items())]
        hit.sort(key=lambda r: (r.get(k) is None, -(r.get(k) or 0) if sort.startswith("-") else (r.get(k) or 0)))
        n = len(hit)
        top = ", ".join(r["s"] for r in hit[:3])
        html = (f"<p>{esc(what)} <b>{n} stock{'s' if n != 1 else ''} match{'es' if n == 1 else ''}{esc(asof)}.</b> "
                f'<a href="/stock-screener#{esc(_route(f, sort))}">Open this screen in the stock screener</a> to sort, add filters, save it or download it as CSV.</p>'
                + (table(["Stock", "Company", "Price", *[FMT[c][0] for c in show]],
                         [[stock(r["s"], known), esc(r.get("n") or ""), f"${r['p']:,.2f}" if r.get("p") else "–", *[_f(c, r.get(c)) for c in show]] for r in hit[:50]])
                   if n else "<p>No stocks match right now. The list refreshes about every 10 minutes during the trading day.</p>")
                + '<p class="note">A list to research, not a recommendation or a prediction. Screens like this one have not been shown to beat the market; '
                  'see <a href="/signal-scorecard">which signals held up in our tests</a>. Not financial advice.</p>'
                + "<h3>More ready-made screens</h3><p>" + " · ".join(f'<a href="/stock-screener/{s}">{esc(h)}</a>' for s, h, *_ in SCREENS if s != slug) + "</p>")
        desc = f"{n} {h1[0].lower() + h1[1:]}{asof}" + (f", led by {top}" if top else "") + f". {what} Free, updated through the day."
        out[f"scr-{slug}"] = {"path": f"/stock-screener/{slug}", "route": _route(f, sort), "title": fit(*titles), "h1": h1, "desc": clip(desc),
                              "html": html, "mod": today, "faq": faq, "noindex": n < 5}
    hub = "<h3>Ready-made screens</h3><p>" + " · ".join(f'<a href="/stock-screener/{s}">{esc(h)}</a>' for s, h, *_ in SCREENS) + "</p>"
    return out, hub


def build(docs, P):
    docs, out = Path(docs), Path(docs) / "seo"
    out.mkdir(parents=True, exist_ok=True)
    names = {s: n for s, n in P.get("names") or []}
    funds = [f["symbol"] for f in (P.get("funds") or {}).get("all", []) if f.get("symbol")]
    known = set(names) | set(funds)
    cong = json.loads((docs / "congress.json").read_text()) if (docs / "congress.json").exists() else {}
    P = {**P, "scanned": scanned(docs), "scanned_all": scanned(docs, 0)}
    if (docs / "world.json").exists():
        P["world"] = json.loads((docs / "world.json").read_text())   # from the previous run
    for k in ("together", "check"):
        if (docs / f"{k}.json").exists():
            P[k] = json.loads((docs / f"{k}.json").read_text())   # from the previous run
    if (docs / "flow.json").exists():
        P["flow"] = json.loads((docs / "flow.json").read_text())   # from the previous run, about 10 minutes old
    known |= set(P["scanned_all"])
    names = {**scan_names(docs), **names}
    if (docs / "gov.json").exists():
        P = {**P, "gov": json.loads((docs / "gov.json").read_text())}
    if (docs / "smart" / "outcomes.json").exists():
        P = {**P, "hlo": json.loads((docs / "smart" / "outcomes.json").read_text())}
    for k in ("filings", "options"):
        if (docs / f"{k}.json").exists():
            P = {**P, k: json.loads((docs / f"{k}.json").read_text())}
    try:   # the trading day the prices belong to (the runner's own date is UTC, and markets close at weekends)
        P = {**P, "sess": json.loads((docs / "scan" / "A.json").read_text())["sess"]}
    except Exception:
        pass
    html, n, _ = screener_table(docs, known)
    scr_pages, hub = screens(docs, known, P.get("sess"))
    P = {**P, "scr_html": hub + html, "scr_n": round(n, -2)}
    pages = dict(members(cong, known, names))
    pages.update(institutions(docs / "inst", known, names))
    pages.update(sections(P, cong, pages, known, names))
    pages.update(scr_pages)
    for k, v in pages.items():
        (out / f"{k}.json").write_text(json.dumps(v, separators=(",", ":")))
    for f in out.glob("*.json"):
        if f.stem not in pages:
            f.unlink()
    today = date.today().isoformat()
    names = {s: n for s, n in P.get("names") or []}
    sess = str(P.get("sess") or today)[:10]   # stock pages change with each trading day, not each calendar day
    urls = [("/", today)] + [(v["path"], v["mod"]) for v in pages.values() if not v.get("noindex")] + [(f"/stock/{quote(s, safe='')}", sess) for s in dict.fromkeys([*names, *funds, *scanned(docs)])]
    (docs / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{m}</lastmod></url>" for u, m in urls) + "</urlset>\n")
    print(f"  seo: {len(pages)} pages, {len(urls)} sitemap entries")
