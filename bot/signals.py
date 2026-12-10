"""Deterministic analysis. The code finds the signals; the AI only explains them.

Small models are poor at judging what matters in a wall of numbers, so we rank and
explain things here and hand the model short, verified FACTS.
"""
import math
import re

from .util import fmt_pct, fmt_usd

DEFENSIVE = {"Utilities", "Consumer Staples", "Health Care", "Real Estate"}
CYCLICAL = {"Information Technology", "Consumer Discretionary", "Industrials", "Financials",
            "Energy", "Materials", "Communication Services"}
GENERIC = {"the", "inc", "corp", "group", "holdings", "company", "international", "american", "united",
           "first", "general", "global", "national", "new", "and", "class", "trust", "energy", "financial"}


# ---------------- price context for insider tickers ----------------
def price_context(tickers, screener):
    """{ticker: {m1, off_high, d5}} from the screener, plus a quick Yahoo lookup for anything else."""
    ctx = {s["symbol"]: s for s in (screener or {}).get("all", [])}
    missing = [t for t in dict.fromkeys(tickers) if t and t != "?" and t not in ctx][:40]
    if missing:
        try:
            import yfinance as yf
            df = yf.download(missing, period="1y", interval="1d", group_by="ticker",
                             progress=False, auto_adjust=True, threads=True)
            for t in missing:
                try:
                    c = df[t]["Close"].dropna() if len(missing) > 1 else df["Close"].dropna()
                except KeyError:
                    continue
                if len(c) < 22:
                    continue
                last = float(c.iloc[-1])
                ctx[t] = {"m1": (last / float(c.iloc[-22]) - 1) * 100,
                          "d5": (last / float(c.iloc[-6]) - 1) * 100,
                          "off_high": (last / float(c.max()) - 1) * 100}
        except Exception as e:
            print(f"  price context failed: {e}")
    return ctx


# ---------------- insider buy scoring ----------------
def score_buy(e, ctx, cluster_tickers):
    s, why = 0.0, [fmt_usd(e["value"])]
    s += min(4.0, max(0.0, math.log10(max(e["value"], 1)) - 4))  # $100K=1, $1M=2, $10M=3
    r = (e.get("roles") or "").lower()
    exec_ = False
    if re.search(r"chief executive|\bceo\b", r):
        s += 3; why.append("CEO"); exec_ = True
    elif re.search(r"chief financial|\bcfo\b", r):
        s += 2.5; why.append("CFO"); exec_ = True
    elif re.search(r"chair|president|\bcoo\b|chief operating", r):
        s += 2; why.append("top executive"); exec_ = True
    elif "director" in r:
        s += 1; why.append("director")
    if "10% owner" in r and not exec_:
        s -= 0.5; why.append("10% holder/fund")
    sc = e.get("stake_change_pct") or 0
    if sc >= 25:
        s += 2; why.append(f"stake +{sc:.0f}%")
    elif sc >= 5:
        s += 1; why.append(f"stake +{sc:.0f}%")
    if e["ticker"] in cluster_tickers:
        s += 2.5; why.append("cluster")
    if e.get("planned_10b5_1"):
        s -= 2; why.append("pre-planned 10b5-1")
    if (e.get("avg_price") or 0) < 2:
        s -= 1; why.append("penny stock")
    c = ctx.get(e["ticker"]) or {}
    if c.get("m1") is not None and c["m1"] <= -7:
        s += 1.5 if c["m1"] <= -15 else 0.75
        why.append(f"bought after a {abs(c['m1']):.0f}% 1-month drop")
    if c.get("off_high") is not None and c["off_high"] <= -30:
        s += 0.5; why.append(f"{abs(c['off_high']):.0f}% below 52-week high")
    return round(s, 1), why


def rank_buys(buys, ctx, cluster_tickers):
    for e in buys:
        e["score"], e["why"] = score_buy(e, ctx, cluster_tickers)
    return sorted(buys, key=lambda e: -e["score"])


# ---------------- per-ticker news (why did it move?) ----------------
def mover_news(scr, max_age_days=3):
    """Attaches the latest Yahoo headline (if recent) to the top movers: row['news'] = {title, url, source}."""
    from datetime import datetime, timedelta, timezone
    import yfinance as yf
    cutoff = datetime.now(timezone.utc) - timedelta(days=max_age_days)
    rows = (scr.get("gainers") or [])[:8] + (scr.get("losers") or [])[:8] + (scr.get("unusual_volume") or [])[:5] \
        + (scr.get("week_winners") or [])[:4]
    cache = {}
    for r in rows:
        sym = r["symbol"]
        if sym not in cache:
            cache[sym] = None
            try:
                for n in yf.Ticker(sym).news[:5]:
                    c = n.get("content") or n
                    when = datetime.fromisoformat((c.get("pubDate") or "").replace("Z", "+00:00"))
                    if when >= cutoff and c.get("title"):
                        cache[sym] = {"title": c["title"], "summary": (c.get("summary") or "")[:220],
                                      "url": ((c.get("canonicalUrl") or {}).get("url") or ""),
                                      "source": ((c.get("provider") or {}).get("displayName") or "")}
                        break
            except Exception as e:
                print(f"  news {sym} failed: {e}")
        if cache[sym]:
            r["news"] = cache[sym]
    return sum(1 for v in cache.values() if v)


# ---------------- headline matching ----------------
def _keys(sym, name):
    """(regex, flags): ticker must match case-sensitively; company word case-insensitively."""
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z&'.-]+", name or "") if w.lower() not in GENERIC and len(w) > 3]
    keys = [(rf"\b{re.escape(sym)}\b", 0)] if len(sym) >= 2 else []
    if words:
        keys.append((rf"\b{re.escape(words[0])}\b", re.I))
    return keys


def headline_for(sym, name, headlines):
    for h in headlines:
        for pat, flags in _keys(sym, name):
            if re.search(pat, h["title"], flags):
                return h["title"]
    return None


# ---------------- FACTS ----------------
def facts(mkt, scr, buys, clusters, cg_new, cg_log, crypto, headlines):
    F = []
    idx = {r["name"]: r for r in mkt.get("indices", [])}
    g = lambda n, k="d1": (idx.get(n) or {}).get(k)

    # Market regime
    spx, vix_lvl, vix_chg = g("S&P 500"), (idx.get("VIX") or {}).get("last"), g("VIX")
    breadth = (scr["advancers"] / scr["count"] * 100) if scr.get("count") else None
    sect = {s["sector"]: s["d1"] for s in scr.get("sectors", [])}
    d_avg = [v for k, v in sect.items() if k in DEFENSIVE]
    c_avg = [v for k, v in sect.items() if k in CYCLICAL]
    spread = (sum(d_avg) / len(d_avg) - sum(c_avg) / len(c_avg)) if d_avg and c_avg else None
    off = sum([(spx or 0) <= -1, (vix_chg or 0) >= 8, breadth is not None and breadth < 35,
               spread is not None and spread > 0.5])
    on = sum([(spx or 0) >= 1, (vix_chg or 0) <= -8, breadth is not None and breadth > 65,
              spread is not None and spread < -0.5])
    regime = "RISK-OFF" if off >= 2 and off > on else "RISK-ON" if on >= 2 and on > off else "MIXED"
    parts = [f"S&P 500 {fmt_pct(spx)}" if spx is not None else None,
             f"breadth {scr['advancers']}/{scr['count']} up ({breadth:.0f}%)" if breadth is not None else None,
             f"VIX {vix_lvl:.1f} ({fmt_pct(vix_chg)})" if vix_lvl else None,
             f"defensives vs cyclicals {spread:+.2f} pts" if spread is not None else None]
    F.append(f"Regime: {regime} - " + ", ".join(p for p in parts if p))
    if vix_lvl:
        band = "calm" if vix_lvl < 15 else "normal" if vix_lvl < 20 else "elevated fear" if vix_lvl < 30 else "panic"
        F.append(f"VIX level {vix_lvl:.1f} = {band}.")
    tnx = idx.get("10Y Yield")
    if tnx and tnx.get("d1") is not None:
        prev = tnx["last"] / (1 + tnx["d1"] / 100)
        F.append(f"10Y yield {tnx['last']:.2f}% ({(tnx['last'] - prev) * 100:+.0f} bp).")
    for n in ("Dollar Index", "Gold", "Oil (WTI)"):
        if g(n) is not None and abs(g(n)) >= 1:
            F.append(f"{n} moved {fmt_pct(g(n))} - notable.")
    if scr.get("sectors"):
        s = scr["sectors"]
        F.append(f"Best sector {s[0]['sector']} {fmt_pct(s[0]['d1'])}; worst {s[-1]['sector']} {fmt_pct(s[-1]['d1'])}.")

    # Movers with a likely reason from headlines
    for key, label in (("gainers", "Top gainer"), ("losers", "Top loser")):
        for x in (scr.get(key) or [])[:4]:
            n = x.get("news")
            h = n["title"] if n else headline_for(x["symbol"], x["name"], headlines)
            vol = f", {x['rel_vol']}x normal volume" if (x.get("rel_vol") or 0) >= 2 else ""
            detail = f' - news: "{h}"' + (f" ({n['summary']})" if n and n.get("summary") else "") if h \
                else " - no recent company news (likely moving with the market/sector)"
            F.append(f"{label}: {x['symbol']} ({x['name']}) {fmt_pct(x['d1'])}{vol}{detail}")
    for x in (scr.get("unusual_volume") or [])[:3]:
        if x["rel_vol"] >= 3:
            F.append(f"Unusual volume: {x['symbol']} at {x['rel_vol']}x average, {fmt_pct(x['d1'])} today.")

    # Insider signals (already ranked)
    strong = [e for e in buys if e.get("score", 0) >= 4]
    if strong:
        for e in strong[:5]:
            F.append(f"Insider signal (score {e['score']}/12): {e['ticker']} ({e['issuer']}) - {e['owner']}: "
                     + ", ".join(e["why"]) + ".")
    else:
        F.append("Insider buying this run: nothing scores as a strong signal (all small, routine or fund trades).")
    for c in clusters[:3]:
        F.append(f"Cluster: {c['insiders']} insiders bought {c['ticker']} ({c['issuer']}) totaling {fmt_usd(c['total'])} in 14 days.")

    # Congress
    multi = {}
    for t in cg_log:
        if t["type"] == "BUY":
            multi.setdefault(t["ticker"], set()).add(t["politician"])
    multi = sorted(((k, v) for k, v in multi.items() if len(v) >= 2), key=lambda kv: -len(kv[1]))
    for k, v in multi[:3]:
        F.append(f"Congress: {len(v)} members bought {k} recently ({', '.join(sorted(v)[:4])}).")
    big = [t for t in cg_new if t["amount_low"] >= 250001]
    for t in big[:3]:
        F.append(f"Congress large trade: {t['politician']} {t['type']} {t['ticker']} {t['amount']} (traded {t['date']}).")
    if not multi and not big:
        F.append("Congress: no multi-member buys or trades over $250K in the new filings - routine only.")

    # Crypto
    if crypto.get("global"):
        gl = crypto["global"]
        F.append(f"Crypto market cap {fmt_usd(gl['mcap'])} ({fmt_pct(gl['mcap_d1'])} 24h), BTC dominance {gl['btc_dom']:.1f}%.")
    if crypto.get("fng"):
        f = crypto["fng"]
        F.append(f"Crypto Fear & Greed {f['value']} ({f['label']}), was {f['prev']} yesterday.")
    coins = {c["symbol"]: c for c in crypto.get("coins", [])}
    for s in ("BTC", "ETH", "SOL"):
        if s in coins:
            c = coins[s]
            F.append(f"{s} ${c['price']:,.2f}: {fmt_pct(c['d1'])} 24h, {fmt_pct(c['d7'])} 7d, {fmt_pct(c['m1'])} 30d.")
    for c in (crypto.get("gainers") or [])[:3]:
        F.append(f"Crypto top-100 gainer: {c['symbol']} {fmt_pct(c['d1'])} 24h.")
    for c in (crypto.get("losers") or [])[:2]:
        F.append(f"Crypto top-100 loser: {c['symbol']} {fmt_pct(c['d1'])} 24h.")
    if crypto.get("trending"):
        F.append("Trending coins: " + ", ".join(t["symbol"] for t in crypto["trending"][:6]) + ".")
    return F
