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

SITE = "https://capitalcircuit.org"
BRAND = " | Capital Circuit"
MIN_TRADES = 3   # members with fewer disclosed trades don't get a page (too little to read)
_ENTITY = re.compile(r"\b(llc|inc|corp|corporation|co|company|capital|funds?|trust|lp|partners|partnership|management|holdings|group|ltd|limited|"
                     r"foundation|bank|advis[oe]rs|investments?|associates|plc|sa|ag|nv|gmbh|ventures|equity|master|offshore|family)\b|,", re.I)


def person(raw):
    """SEC order 'Miller Charles C Iii' -> 'Charles C. Miller III' (same rule as personName() in the page)."""
    out = []
    for p in (raw or "").split(" & "):
        w = p.split()
        if _ENTITY.search(p) or len(w) < 2:
            out.append(p)
            continue
        suf = w.pop() if re.fullmatch(r"(jr|sr|ii|iii|iv|v)\.?", w[-1], re.I) and len(w) > 2 else ""
        suf = (" " + (suf.strip(".").title() + "." if suf.lower().strip(".") in ("jr", "sr") else suf.upper())) if suf else ""
        out.append(" ".join([x.upper() + "." if len(x) == 1 else x for x in w[1:]] + [w[0]]) + suf)
    return " & ".join(out)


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
        html = (f"<p>{esc(n)} (U.S. House, {esc(dist)}) disclosed {p['trades']} stock trades in the last two years: {p['buys']} buys and {p['sells']} sells, "
                f"worth roughly {usd(p['vol'])} at the middle of the reported ranges. The latest was {verb} of {esc(names.get(last['t']) or last['t'])} "
                f"on {day(last['d'])}, filed {day(last['f'])}.</p>"
                f"<h3>Latest disclosed trades</h3>" + table(["Traded", "Filed", "Stock", "Type", "Amount"],
                [[day(t["d"]), day(t["f"]), stock(t["t"], known), esc(t["ty"].title()), esc(t["amt"])] for t in tr[:20]]))
        if held:
            html += "<h3>Largest estimated net purchases</h3>" + table(["Stock", "Company", "Estimated net bought", "Last trade"],
                    [[stock(q["t"], known), esc(names.get(q["t"], "")), usd(q["net"]), day(q["last"])] for q in held])
        html += ('<p class="note">Source: periodic transaction reports filed with the Clerk of the House. Amounts are ranges, reports can come 45 days after '
                 'the trade, and this is not a full portfolio. <a href="/congress-trades">All House members</a> · '
                 '<a href="/signal-scorecard">Does copying Congress trades work?</a></p>')
        yield f"congress-{p['slug']}", {
            "path": f"/congress-trades/{p['slug']}", "route": f"politicians/{p['slug']}", "title": f"{n} Stock Trades and Disclosed Buys & Sells{BRAND}",
            "h1": f"{n} stock trades", "mod": str(p["last"])[:10],
            "desc": f"{n} ({dist}) disclosed {p['trades']} stock trades in two years: {p['buys']} buys, {p['sells']} sells."
                    + (f" Largest net purchases: {top}." if top else "") + " Dates, amounts and filings, free.", "html": html}


def institutions(inst_dir, known):
    idx = json.loads((inst_dir / "_index.json").read_text())["inst"] if (inst_dir / "_index.json").exists() else {}
    for slug, m in idx.items():
        f = inst_dir / f"{slug}.json"
        if not f.exists():
            continue
        x = json.loads(f.read_text())
        if not x.get("h"):
            continue
        n, q = re.sub(r"\bBlackrock\b", "BlackRock", re.sub(r"\bJpmorgan\b", "JPMorgan", x["name"])), _quarter(x["period"])
        row = lambda r: [stock(r["t"], known), esc(r["n"]), usd(r.get("dv"))]
        html = (f"<p>{esc(n)} reported {usd(x['value'])} in {x['count']:,} U.S. stock positions as of {day(x['period'])}, in a 13F filed {day(x['filed'])}. "
                f"It opened {x.get('new') or 0:,} new positions and closed {x.get('exits') or 0:,} compared with the quarter before.</p><h3>Largest holdings</h3>"
                + table(["Stock", "Company", "Value", "Share of portfolio"], [[stock(h["t"], known), esc(h["n"]), usd(h["v"]), f"{h['w']:.1f}%"] for h in x["h"][:20]]))
        if x.get("buys"):
            html += "<h3>Biggest purchases last quarter</h3>" + table(["Stock", "Company", "Change in value"], [row(r) for r in x["buys"][:8]])
        if x.get("sells"):
            html += "<h3>Biggest sales last quarter</h3>" + table(["Stock", "Company", "Change in value"], [row(r) for r in x["sells"][:8]])
        html += ('<p class="note">Source: SEC Form 13F, filed up to 45 days after each quarter ends. It covers U.S.-listed holdings only, not cash, bonds or short '
                 'positions. <a href="/institutions">All institutions</a></p>')
        top = ", ".join(h["t"] for h in x["h"][:3] if h.get("t"))
        yield f"inst-{slug}", {
            "path": f"/institutions/{slug}", "route": f"inst/{slug}", "title": f"{n} Stock Holdings, {q} 13F: Top Positions, Buys & Sells{BRAND}",
            "h1": f"{n} stock holdings", "mod": x["filed"],
            "desc": f"{n} held {usd(x['value'])} in {x['count']:,} U.S. stock positions ({q} 13F). Top holdings: {top}. See what it bought and sold.", "html": html}


def sections(P, cong, inst, known, names):
    """The main pages. inst / cong = the pages already built, so the lists link to pages that exist."""
    today = date.today().isoformat()
    S = {}

    def add(key, route, title, h1, desc, html):
        S[key] = {"path": f"/{key}", "route": route, "title": title + BRAND, "h1": h1, "desc": desc, "html": html, "mod": today}
    buys = P.get("huge_buys") or []
    add("insider-buying", "stocks/insiders", "Insider Buying Today: Latest Large Purchases by CEOs, CFOs & Directors", "Insider buying",
        "The largest recent stock purchases by company executives and directors, from SEC Form 4 filings. Updated through the day, free.",
        "<p>Company officers, directors and large owners must report stock trades to the SEC within two business days. These are the largest open-market "
        "purchases from the last 30 days.</p>" + table(["Date", "Stock", "Company", "Insider", "Role", "Bought"],
        [[day(e["date"]), stock(e["ticker"], known), esc(e.get("issuer") or ""), esc(person(e.get("owner"))), esc(e.get("roles") or ""), usd(e.get("value"))] for e in buys[:30]])
        + '<p class="note">We tested whether following insider purchases works: <a href="/signal-scorecard">see the result</a>.</p>')
    latest = sorted(cong.get("trades", []), key=lambda t: (t["f"], t["d"]), reverse=True)[:25]
    slugs = {p["name"]: p["slug"] for p in cong.get("people", [])}
    link = lambda n: (f'<a href="/congress-trades/{slugs[n]}">{esc(clean_name(n))}</a>' if f"congress-{slugs.get(n)}" in inst else esc(clean_name(n)))
    ppl = [p for p in cong.get("people", []) if f"congress-{p['slug']}" in inst]
    add("congress-trades", "politicians", "Congress Stock Trades: Latest Buys & Sells by House Members", "Congress stock trades",
        f"See what U.S. House members are buying and selling. Latest disclosed trades for {len(ppl)} members, with dates and amounts. Free.",
        "<p>Members of the U.S. House must disclose stock trades within 45 days. These are the latest reports, followed by a page for each member.</p>"
        + table(["Filed", "Traded", "Member", "Stock", "Type", "Amount"], [[day(t["f"]), day(t["d"]), link(t["p"]), stock(t["t"], known), esc(t["ty"].title()), esc(t["amt"])] for t in latest])
        + "<h3>Trades by member</h3><p>" + " · ".join(f'<a href="{inst["congress-" + p["slug"]]["path"]}">{esc(clean_name(p["name"]))}</a>' for p in sorted(ppl, key=lambda p: p["name"])) + "</p>")
    ins = [v for k, v in inst.items() if k.startswith("inst-")]
    add("institutions", "inst", "Institutional Holdings: What BlackRock, Vanguard & Other Big Investors Own", "Institutional holdings",
        f"Stock holdings, purchases and sales of {len(ins)} large investment managers, from their quarterly SEC 13F filings. Free.",
        f"<p>Managers with over $100 million in U.S. stocks report their holdings to the SEC every quarter on Form 13F. Choose a manager to see its largest positions and what changed.</p><p>"
        + " · ".join(f'<a href="{v["path"]}">{esc(v["h1"].removesuffix(" stock holdings"))}</a>' for v in ins) + "</p>")
    E = (P.get("evidence") or {}).get("items") or []
    V = {"held": "Held up", "mixed": "Mixed", "none": "No edge", "todo": "Not tested yet"}
    add("signal-scorecard", "evidence", "Do Trading Signals Work? Insider Buying, Congress Trades, RSI & More, Tested", "Signal scorecard",
        "We tested popular trading signals on real prices, including insider buying, copying Congress, RSI and chart setups. See what held up and what didn't.",
        "".join(f"<h3>{esc(x['name'])}: {V[x['v']]}</h3><p>{esc(x['what'])} {esc(x['why'])}" + (f" Result: {esc(x['got'])}" + (f" vs {esc(x['vs'])}" if x.get("vs") else "") + f" ({esc(x['unit'])})." if x.get("got") else "") + "</p>" for x in E))
    ern = (P.get("calendar") or {}).get("earnings") or []
    add("earnings-calendar", "calendar", "Earnings Calendar This Week: Dates, Times & EPS Estimates", "Earnings calendar",
        "Companies reporting earnings over the next five trading days, with report times and EPS estimates, plus ex-dividend dates and economic releases.",
        "<p>Companies worth $2 billion or more that are due to report over the next five trading days.</p>" + table(["Date", "Stock", "Company", "When", "EPS estimate"],
        [[day(e["date"]), stock(e["symbol"], known), esc(e["name"]), esc(e["time"]), "–" if e.get("eps_est") is None else f"{'−' if e['eps_est'] < 0 else ''}${abs(e['eps_est']):.2f}"] for e in ern[:60]]))
    coins = (P.get("crypto") or {}).get("coins") or []
    px = lambda v: "–" if v is None else f"${v:,.2f}" if v >= 1 else f"${v:.4g}"
    pc = lambda v: "–" if v is None else f"{v:+.2f}%"
    add("crypto", "crypto", "Live Crypto Prices & Charts: Bitcoin, Ethereum, Solana and the Top 100", "Live crypto prices",
        "Live Bitcoin, Ethereum and top-100 crypto prices with candlestick charts, 24-hour moves, funding rates and Fear & Greed. Free, no sign-up.",
        "<p>The largest coins by market value. The chart above streams live prices; this table shows the last update.</p>" + table(["#", "Coin", "Price", "24h", "7d", "Market cap"],
        [[str(c.get("rank") or ""), f"{esc(c['name'])} ({esc(c['symbol'])})", px(c.get("price")), pc(c.get("d1")), pc(c.get("d7")), usd(c.get("mcap"))] for c in coins[:50]]))
    secs = (P.get("screener") or {}).get("sectors") or []
    add("heatmap", "markets/heat", "S&P 500 Heatmap: Stocks by Sector, Size and Daily Move", "S&P 500 heatmap",
        "S&P 500 heat map grouped by sector, sized by market value and colored by the day's move, with world indexes and the Treasury yield curve.",
        "<p>How each S&amp;P 500 sector moved in the latest session.</p>" + table(["Sector", "1 day", "5 days"], [[esc(s["sector"]), pc(s.get("d1")), pc(s.get("d5"))] for s in secs]))
    F = {f["symbol"]: f for f in (P.get("funds") or {}).get("all", [])}
    fee = lambda f: "–" if f.get("expense") is None else f"{float(f['expense']):.2f}%"
    frow = lambda f: [stock(f["symbol"], known), esc(f.get("name") or ""), fee(f), usd(f.get("aum")), pc(f.get("y1"))]
    grp = (P.get("funds") or {}).get("index_groups") or {}
    add("index-funds", "index", "Cheapest Index Funds Compared: S&P 500, Total Market, Nasdaq-100 & More", "Index funds compared by cost",
        "Compare index funds that track the same index by expense ratio, size and return, and see what fees cost you over time.",
        "".join(f"<h3>{esc(g)}</h3>" + table(["Fund", "Name", "Expense ratio", "Size", "1 year"],
                [frow(f) for f in sorted((F[s] for s in syms if s in F), key=lambda f: 9 if f.get("expense") is None else float(f["expense"]))]) for g, syms in grp.items()))
    add("etf-screener", "funds", "ETF & Mutual Fund Screener: Returns, Fees and Yields", "ETF and fund screener",
        "Compare widely held ETFs and mutual funds by return, expense ratio, yield and size. Free, no sign-up.",
        table(["Fund", "Name", "Expense ratio", "Size", "1 year"], [frow(f) for f in sorted(F.values(), key=lambda f: -(f.get("aum") or 0))[:60]]))
    add("stock-screener", "screener", "Free Stock Screener for Day Trading, Swing Trading & Investing", "Stock screener",
        "Screen about 3,300 U.S. stocks on 100 measures: gap, relative volume, float, short interest, RSI, trend, valuation, quality and insider buying. Free.",
        "<h3>Day trading</h3><p>Gap at the open, relative volume adjusted for the time of day, float and float traded, average true range, distance from VWAP, opening-range breaks, "
        "and pre-market and after-hours moves.</p><h3>Swing trading</h3><p>Relative strength rank, trend template, distance from the 20, 50, 150 and 200-day averages, 20-day breakouts, RSI, ADX, "
        "MACD, Bollinger bands and volatility contraction.</p><h3>Funds and long-term investing</h3><p>EV/EBITDA, free cash flow yield, return on invested capital, Piotroski F-score, Altman Z-score, accruals, "
        "estimate changes, 12-month momentum, beta, and value, quality, growth, momentum and stability scores.</p><h3>Smart money</h3><p>Insider purchases, House members' disclosed trades, and "
        "whether large 13F managers are adding or cutting.</p>"
        "<h3>S&amp;P 500 stocks</h3><p>" + " · ".join(f'<a href="/stock/{quote(s, safe="")}">{esc(n)} ({esc(s)})</a>' for s, n in sorted(names.items(), key=lambda x: x[1])) + "</p>")
    add("about", "about", "About Capital Circuit: Data Sources, Methods & Privacy", "About this site",
        "Where Capital Circuit's market data comes from, how the market brief is written, and what we store.", "")
    return S


def scanned(docs, floor=3e8):
    """Stocks from the last market scan worth $300M or more (their pages have a chart, statistics, peers and news)."""
    try:
        J = json.loads((docs / "scan.json").read_text())
        s, c = J["cols"].index("s"), J["cols"].index("cap")
        return [r[s] for r in J["rows"] if (r[c] or 0) >= floor]
    except Exception:
        return []


def build(docs, P):
    docs, out = Path(docs), Path(docs) / "seo"
    out.mkdir(parents=True, exist_ok=True)
    names = {s: n for s, n in P.get("names") or []}
    funds = [f["symbol"] for f in (P.get("funds") or {}).get("all", []) if f.get("symbol")]
    known = set(names) | set(funds)
    cong = json.loads((docs / "congress.json").read_text()) if (docs / "congress.json").exists() else {}
    pages = dict(members(cong, known, names))
    pages.update(institutions(docs / "inst", known))
    pages.update(sections(P, cong, pages, known, names))
    for k, v in pages.items():
        (out / f"{k}.json").write_text(json.dumps(v, separators=(",", ":")))
    for f in out.glob("*.json"):
        if f.stem not in pages:
            f.unlink()
    today = date.today().isoformat()
    urls = [("/", today)] + [(v["path"], v["mod"]) for v in pages.values()] + [(f"/stock/{quote(s, safe='')}", today) for s in dict.fromkeys([*names, *funds, *scanned(docs)])]
    (docs / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{m}</lastmod></url>" for u, m in urls) + "</urlset>\n")
    print(f"  seo: {len(pages)} pages, {len(urls)} sitemap entries")
