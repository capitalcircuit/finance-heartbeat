"""The market brief, written by code from this run's numbers. No language model: every sentence is a template filled with data,
and a line is left out when its data is missing. Three forms: regular (open or closed session), pre-market, overnight."""
import re

from . import llm, signals

usd = signals.fmt_usd


def _p(v, d=2):
    return f"{'−' if v < 0 else '+'}{abs(v):.{d}f}%"


def _dir(v):
    return "up" if v > 0 else "down"


def _join(xs):
    xs = [x for x in xs if x]
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1] if xs else ""


def _px(v):
    return f"{v:,.2f}" if v >= 10 else f"{v:,.4g}"


def _clock(t):
    """'08:30' -> '8:30 AM'; anything else (e.g. 'All Day') unchanged."""
    m = re.match(r"(\d{1,2}):(\d{2})$", t or "")
    return f"{(int(m[1]) - 1) % 12 + 1}:{m[2]} {'AM' if int(m[1]) < 12 else 'PM'}" if m else (t or "")


def _sections(parts):
    out = []
    for head, lines in parts:
        lines = [x for x in lines if x]
        if lines:
            out.append(f"**{head}**\n" + "\n".join(lines))
    return "\n\n".join(out)


def _why(r):
    """The first rule-based reason, as a short clause. Headlines and 'no clear driver' are left to the movers table."""
    for w in r.get("why") or []:
        if not re.match(r"no clear driver|in the news", w):
            w = re.sub(r"^other (.*) (?:up|down) too$", r"with other \1", w.split(" (")[0])
            return f" ({re.sub(r' today$', '', w).replace(' -', ' −')})"
    return ""


TICK = {"S&P 500": "SPX", "Nasdaq": "Nasdaq Comp.", "Dow": "INDU", "Russell 2000": "RTY", "Oil (WTI)": "WTI", "Gold": "Gold", "Dollar Index": "DXY", "VIX": "VIX"}


def _bp(r):
    """Change of a yield quoted in percent, in basis points."""
    return (r["last"] - r["last"] / (1 + r["d1"] / 100)) * 100


def _macro(idx):
    out = []
    t = idx.get("10Y Yield") or {}
    if t.get("last") and t.get("d1") is not None:
        b = _bp(t)
        out.append(f"UST 10Y {t['last']:.2f}% ({'+' if b >= 0 else '−'}{abs(b):.0f} bp)" if abs(b) >= .5 else f"UST 10Y {t['last']:.2f}% (unch.)")
    for n in ("Dollar Index", "Gold", "Oil (WTI)"):
        r = idx.get(n) or {}
        if r.get("d1") is not None:
            out.append(f"{TICK[n]} {_px(r['last'])} ({_p(r['d1'])})")
    return " · ".join(out) + "." if out else ""


def _outlier(idx):
    """The cross-asset move that is largest against its own 60-day volatility, if it is at least 2 standard deviations."""
    z = [(abs(r["d1"] / r["sd60"]), n, r["d1"]) for n, r in idx.items() if r.get("sd60") and r.get("d1") is not None]
    if not z or max(z)[0] < 2:
        return ""
    s, n, d = max(z)
    return f"Largest move vs. 60-day vol: {TICK.get(n, n)} {_p(d)} ({s:.1f}σ)."


def _crypto(cx):
    coins = {c["symbol"]: c for c in (cx or {}).get("coins", [])}
    a = [f"{s} ${coins[s]['price']:,.0f} ({_p(coins[s]['d1'])} 24h, {_p(coins[s]['m1'], 1)} 30d)" for s in ("BTC", "ETH")
         if s in coins and coins[s].get("price") and coins[s].get("d1") is not None and coins[s].get("m1") is not None]
    out = [" · ".join(a) + "." if a else ""]
    g, f = (cx or {}).get("global") or {}, (cx or {}).get("fng") or {}
    b = []
    if g.get("mcap") and g.get("mcap_d1") is not None:
        b.append(f"Total mkt cap {usd(g['mcap'])} ({_p(g['mcap_d1'])})")
    if g.get("btc_dom"):
        b.append(f"BTC dominance {g['btc_dom']:.1f}%")
    if f.get("value") is not None:
        b.append(f"Fear & Greed {f['value']} ({str(f['label']).lower()}" + (f"; prior {f['prev']})" if f.get("prev") is not None else ")"))
    out.append(" · ".join(b) + "." if b else "")
    return out


def _filings(huge, clusters, cg_log, clean):
    out = []
    if clusters:
        out.append("Insider cluster buys (14d): " + "; ".join(f"{c['ticker']} ({c['insiders']} insiders, {usd(c['total'])})" for c in clusters[:3]) + ".")
    top = sorted((e for e in huge or [] if e.get("value")), key=lambda e: -e["value"])[:2]
    if top:
        out.append("Largest open-market insider purchases (30d): " + "; ".join(f"{e['ticker']} {usd(e['value'])}" for e in top) + ".")
    m = {}
    for t in cg_log or []:
        if t.get("type") == "BUY" and t.get("ticker"):
            m.setdefault(t["ticker"], set()).add(clean(t["politician"]))
    m = sorted(((k, len(v)) for k, v in m.items() if len(v) >= 2), key=lambda x: (-x[1], x[0]))[:4]
    if m:
        out.append("Congressional buying, 2+ members (90d, disclosed): " + ", ".join(f"{k} ({n})" for k, n in m) + ".")
    return out


def _internals(scr, spx):
    """Breadth and participation from the S&P 500 constituents in this run."""
    A = [x for x in scr.get("all") or [] if x.get("sector") not in (None, "", "Watchlist") and x.get("d1") is not None]
    if len(A) < 100:
        return ""
    t2 = [x["t200"] for x in A if x.get("t200") is not None]
    hi = sum(1 for x in A if (x.get("off_high") or -99) >= -1)
    ew = sum(x["d1"] for x in A) / len(A)
    out = [f"A/D {scr['advancers']}/{scr['count'] - scr['advancers']}"]
    if t2:
        out.append(f"{sum(v > 0 for v in t2) / len(t2) * 100:.0f}% above 200-day MA")
    out.append(f"{hi} within 1% of 52-week high")
    if spx.get("d1") is not None:
        out.append(f"avg. constituent {_p(ew)} vs. index {_p(spx['d1'])}" + (" (narrow leadership)" if spx["d1"] - ew >= .5 else " (broad participation)" if ew - spx["d1"] >= .5 else ""))
    return "Internals: " + " · ".join(out) + "."


def regular(mkt, scr, cx, gauge, huge, clusters, cg_log, meta, clean):
    idx = {r["name"]: r for r in mkt.get("indices", [])}
    spx, live = idx.get("S&P 500") or {}, bool((gauge or {}).get("live"))
    if spx.get("d1") is None or not scr.get("count"):
        return None
    d, sec = spx["d1"], scr.get("sectors") or []
    move = "unchanged" if abs(d) < .005 else f"{_p(d)}"
    lead = f"SPX {move} at {spx['last']:,.2f}{' intraday' if live else ' at the close'}; {scr['advancers']} of {scr['count']} constituents higher."
    if sec:
        lead += f" {sec[0]['sector']} {'leads' if live else 'led'} ({_p(sec[0]['d1'])}), {sec[-1]['sector']} {'lags' if live else 'lagged'} ({_p(sec[-1]['d1'])})."
    others = [f"{TICK[n]} {_p(idx[n]['d1'])}" for n in ("Nasdaq", "Dow", "Russell 2000") if (idx.get(n) or {}).get("d1") is not None]
    vix, vol = idx.get("VIX") or {}, spx.get("vol20")
    v = ""
    if vix.get("last") and vix.get("d1") is not None:
        pts = vix["last"] - vix["last"] / (1 + vix["d1"] / 100)
        v = f"VIX {vix['last']:.2f} ({'+' if pts >= 0 else '−'}{abs(pts):.2f} pts)"
        if vol:
            gap = vix["last"] - vol
            v += f"; SPX 20-day realized {vol:.1f}%, implied {'premium' if gap >= 0 else 'discount'} of {abs(gap):.1f} vol pts"
        v += "."
    tr = ""
    if gauge:
        tr = f"SPY {abs(gauge['vs200']):.1f}% {'above' if gauge['above'] else 'below'} its 200-day MA; RSI(2) {gauge['rsi2']:.0f}" + \
             (" (oversold)." if gauge["rsi2"] < 10 else " (overbought)." if gauge["rsi2"] > 90 else ".")
    mv = lambda rows: "; ".join(f"{r['symbol']} {_p(r['d1'])}{_why(r)}" for r in rows[:4]) + "."
    up, dn = scr.get("gainers") or [], scr.get("losers") or []
    uv = [x for x in scr.get("unusual_volume") or [] if (x.get("rel_vol") or 0) >= 3][:3]
    return _sections([
        ("Bottom line", [lead]),
        ("Equities", [(" · ".join(others) + ". " if others else "") + _internals(scr, spx)]),
        ("Rates, FX, commodities", [_macro(idx), _outlier(idx)]),
        ("Volatility", [" ".join(x for x in (v, tr) if x)]),
        ("Single names", ["Leaders: " + mv(up) if up else "", "Laggards: " + mv(dn) if dn else "",
                          "Relative volume (session vs. 20-day avg.): " + ", ".join(f"{x['symbol']} {x['rel_vol']:.1f}x" for x in uv) + "." if uv else ""]),
        ("Disclosed flows", _filings(huge, clusters, cg_log, clean)),
        ("Digital assets", _crypto(cx)),
        ("Calendar", [f"- {x}" for x in llm.watch_items(meta)]),
    ])


def _rows(rows):
    return "; ".join(f"{r['name']} {_p(r['pct'])}" for r in rows) + "." if rows else ""


def _futures(rows):
    f = {r["symbol"]: r for r in rows}
    a = [f"{n} {_p(f[s]['pct'])}" for s, n in (("ES=F", "ES"), ("NQ=F", "NQ"), ("YM=F", "YM"), ("RTY=F", "RTY")) if s in f]
    return f"U.S. equity futures: {' · '.join(a)}." if a else ""


def _other(rows):
    out = []
    for r in rows:
        if r["symbol"] in ("ES=F", "NQ=F", "YM=F", "RTY=F", "BTC-USD"):
            continue
        n = r["name"].replace(" futures", "")
        out.append(f"{n} {r['last']:.2f}%" if r["symbol"] == "^TNX" else f"{n} {_px(r['last'])} ({_p(r['pct'])})")
    return "; ".join(out) + "." if out else ""


def overnight(on, cx, meta):
    asia, eu = [r for r in on["asia"] if r["fresh"]], [r for r in on["europe"] if r["fresh"]]
    lead = _futures(on["macro"])
    if asia:
        hi, lo = max(asia, key=lambda r: r["pct"]), min(asia, key=lambda r: r["pct"])
        lead += f" In Asia, {sum(r['pct'] > 0 for r in asia)} of {len(asia)} indexes are higher, from {lo['name']} ({_p(lo['pct'])}) to {hi['name']} ({_p(hi['pct'])})."
    if not lead.strip():
        return None
    return _sections([("Bottom line", [lead.strip()]), ("Asia", [_rows(asia)]), ("Europe", [_rows(eu)]), ("Macro", [_other(on["macro"])]),
                      ("Headlines", [f"{k}: {v[0]}" for k, v in (on.get("news") or {}).items() if v]), ("Crypto", _crypto(cx)),
                      ("Watch next", [f"- {x}" for x in llm.watch_items(meta)])])


def premarket(pm, cx, meta):
    lead = _futures(pm["futures"])
    up, dn = pm["gainers"], pm["losers"]
    best = max(up + dn, key=lambda r: abs(r["pct"]), default=None)
    if best:
        lead += f" Largest SPX constituent move pre-market: {best['symbol']} {_p(best['pct'])}."
    if not lead.strip():
        return None
    mv = lambda rows: "; ".join(f"{r['symbol']} {_p(r['pct'])}" for r in rows[:6]) + "."
    eco = "; ".join(f"{_clock(e['et'])} {e['event'].strip()}" + (f" (cons. {e['consensus']}" + (f", prior {e['previous']}" if e.get("previous") else "") + ")" if e.get("consensus") else "")
                    for e in sorted(pm["economy"], key=lambda e: f"{e['et']:0>5}")[:6])
    ern = lambda k, t: f"Earnings {t}: {', '.join(e['symbol'] for e in pm[k][:10])}." if pm[k] else ""
    return _sections([("Bottom line", [lead.strip()]), ("Movers", ["Up: " + mv(up) if up else "", "Down: " + mv(dn) if dn else ""]),
                      ("Macro", [_other(pm["futures"])]), ("Overseas", [_rows(pm["overseas"])]),
                      ("Today", ["U.S. data, ET: " + eco + "." if eco else "", ern("earnings_before_open", "before the open"), ern("earnings_after_close", "after the close")]),
                      ("Crypto", _crypto(cx))])


def write(mkt, scr, cx, gauge, huge, clusters, cg_log, meta, on, pm, clean):
    return overnight(on, cx, meta) if on else premarket(pm, cx, meta) if pm else regular(mkt, scr, cx, gauge, huge, clusters, cg_log, meta, clean)
