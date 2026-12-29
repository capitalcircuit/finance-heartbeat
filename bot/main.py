import argparse
import json
import os
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from . import board, expect, brief as briefing, calendar_data, flow, options, reactions, overnight, premarket, quotes, fundamentals, institutions, shorts, congress, contractors, crypto, outcomes, dashboard, filings, funds, insiders, llm, market, news, notify, report, scan, screener, signals, smart, together, verify, whales, longterm, paper, winners, world
from .util import http

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "data" / "state.json"
AI_JSON = ROOT / "docs" / "ai.json"  # latest market brief (bot/brief.py); open pages pick it up live



def verified(ev):
    """The site shows verified signals only: tests that held up or were mixed. "No edge" results stay in bot/evidence.json and research/."""
    ev["items"] = [x for x in ev["items"] if x["v"] != "none"]
    keep = {x["id"] for x in ev["items"]}
    if (ev.get("reg") or {}).get("rows"):
        ev["reg"]["rows"] = {k: v for k, v in ev["reg"]["rows"].items() if k in keep}
    return ev

def last_brief(state):
    """The newest published AI brief: {"time": label, "text": md, "crypto": md} or None."""
    try:
        a = json.loads(AI_JSON.read_text())
        if a.get("ai"):
            return {"time": a.get("time_label"), "text": a["ai"], "crypto": a.get("ai_crypto"), "kind": a.get("kind"),
                    "source": a.get("source", "ai"), "iso": a.get("time")}
    except Exception:
        pass
    return state.get("last_brief")


def step(name, fn, default):
    print(f"▶ {name}")
    try:
        return fn()
    except Exception:
        traceback.print_exc()
        return default


def main():
    ap = argparse.ArgumentParser(description="Finance heartbeat bot")
    ap.add_argument("--no-llm", action="store_true", help="skip the AI brief")
    ap.add_argument("--no-notify", action="store_true", help="don't send alerts")
    ap.add_argument("--kind", default=os.environ.get("HEARTBEAT_KIND", "hourly"), help="hourly | daily | overnight")
    ap.add_argument("--phase", default="all", choices=["all", "data", "ai"],
                    help="data = publish fresh numbers fast (no AI); ai = add the AI brief to the last data run")
    args = ap.parse_args()

    cfg = json.loads((ROOT / "config.json").read_text())
    if args.phase == "ai":
        return run_ai_phase(args, cfg)
    for d in ("data", "reports", "docs"):
        (ROOT / d).mkdir(exist_ok=True)
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    now_et = datetime.now(timezone.utc).astimezone(ZoneInfo("America/New_York"))

    mkt = step("market", lambda: market.snapshot(cfg), {})
    mgauge = step("S&P 500 dip check + trend line", market.spy_gauge, None)
    buys, sells, clusters, checked = step("insiders (SEC EDGAR)", lambda: insiders.fetch(cfg, state, ROOT / "docs" / "insiders.json"), ([], [], [], 0))
    heads = step("news", lambda: news.fetch(cfg, state), [])
    scr = step("screener (S&P 500)", lambda: screener.run(cfg), {})
    step("mover news", lambda: signals.mover_news(scr), 0)
    cg_new, cg_log = step("congress trades (House + Senate)", lambda: congress.fetch(state), ([], state.get("congress_log", [])))
    cg_new_all = list(cg_new)
    cx = step("crypto (CoinGecko)", lambda: crypto.fetch(cfg), {})
    step("1,000 largest coins", lambda: crypto.more(ROOT / "docs"), None)
    perps = step("Hyperliquid perps", lambda: crypto.perps(ROOT / "data"), [])
    hlb = step("Hyperliquid leaderboard", lambda: crypto.hl_leaders(ROOT / "data"), {})
    step("Hyperliquid whale positions", lambda: whales.run(ROOT / "docs", ROOT / "data"), None)
    step("Hyperliquid outcome markets", lambda: outcomes.run(ROOT / "docs", ROOT / "data"), None)
    step("Hyperliquid profitable wallets", lambda: winners.run(ROOT / "docs", ROOT / "data", ROOT / "bot"), None)
    step("Hyperliquid long-term wallets", lambda: longterm.run(ROOT / "docs", ROOT / "bot"), None)
    step("Paper trading", lambda: paper.run(ROOT / "docs", ROOT / "data"), None)
    fd = step("funds (ETFs & mutual funds)", lambda: funds.run(cfg), {})
    # One Bitcoin number everywhere: CoinGecko's rolling 24h (Yahoo's daily bar resets at midnight UTC)
    btc = next((c for c in (cx or {}).get("coins", []) if c.get("symbol") == "BTC"), None)
    for r in mkt.get("indices", []):
        if r.get("name") == "Bitcoin" and btc and btc.get("price") and btc.get("d1") is not None:
            r["last"], r["d1"] = float(btc["price"]), float(btc["d1"])
    known = [x["symbol"] for x in scr.get("all", [])] + [r["symbol"] for r in (fd or {}).get("all", [])]
    cal = step("calendars (earnings, dividends, economy)", lambda: calendar_data.calendars(known, docs=ROOT / "docs", state=state), {})
    curve = step("Treasury yield curve", calendar_data.yield_curve, {})
    step("why movers moved (rules, no AI)", lambda: signals.explain_movers(scr, mkt, cal, [e for e in state.get("buy_log", []) if (e.get("date") or "") >= (now_et - timedelta(days=14)).date().isoformat()], f"{now_et:%Y-%m-%d}"), 0)
    # The brief follows the clock (ET): 6 PM-6 AM before a trading day = overnight sum-up (Asia, Europe, futures, overseas news);
    # 6:00-9:30 AM weekdays = pre-market (futures, pre-market movers, today's calendar); otherwise the normal brief.
    # The evening daily wrap always stays a daily wrap.
    on = {} if args.kind == "daily" else step("overnight", lambda: overnight.snapshot(force=args.kind == "overnight"), {})
    pm = {} if (on or args.kind == "daily") else step("pre-market", lambda: premarket.snapshot(
        [x["symbol"] for x in scr.get("all", []) if x.get("sector") not in (None, "", "Watchlist")], cal), {})
    kind = "overnight" if on else "premarket" if pm else args.kind
    cx_news = step("crypto news", lambda: news.fetch(cfg, state, 12, cfg.get("crypto_feeds", []), "seen_crypto_news"), [])

    # Only recent Congress trades: late filers sometimes disclose trades from many months ago
    cg_cut = datetime.fromordinal(now_et.date().toordinal() - cfg.get("congress_max_age_days", 90)).date().isoformat()
    cg_new = [t for t in cg_new if t["date"] >= cg_cut and not t.get("del")]
    cg_log = [t for t in cg_log if t["date"] >= cg_cut]
    who = congress.canonical(cg_log)
    cg_log = [{**t, "politician": who.get(t.get("politician"), t.get("politician"))} for t in cg_log]

    # Score insider buys (this run + last 30 days) with price context
    cutoff30 = datetime.fromordinal(now_et.date().toordinal() - 30).date().isoformat()
    recent = [e for e in state.get("buy_log", []) if (e.get("date") or "") >= cutoff30]
    cl_t = {c["ticker"] for c in clusters}
    ctx = step("price context", lambda: signals.price_context([e["ticker"] for e in buys + recent], scr), {})
    buys = signals.rank_buys(buys, ctx, cl_t)
    huge = signals.rank_buys([dict(e) for e in recent], ctx, cl_t)[:150]

    # Financial statements (SEC XBRL, refreshed once a day) + screener rows
    fin = step("financial statements (SEC)", lambda: fundamentals.run([x["symbol"] for x in scr.get("all", [])], ROOT / "docs" / "fin"), {})
    ins_t = {e["ticker"] for e in huge} | cl_t
    r2 = lambda v: round(v, 2) if isinstance(v, float) else v
    bal = step("balance sheet (Yahoo)", lambda: quotes.balance([x["symbol"] for x in scr.get("all", [])], ROOT / "data" / "balance.json"), {})
    fscreen = []
    for x in scr.get("all", []):
        f = fin.get(x["symbol"])
        rt = fundamentals.ratios(f, x.get("price"), x.get("mcap"), bal.get(x["symbol"])) if f else {}
        fscreen.append({"s": x["symbol"], "n": x.get("name"), "sec": x.get("sector"), "p": x.get("price"), "d1": r2(x.get("d1")),
                        "m1": r2(x.get("m1")), "m3": r2(x.get("m3")), "hi": r2(x.get("off_high")), "ins": x["symbol"] in ins_t,
                        "dv": x.get("dollar_vol"), "rv": r2(x.get("rel_vol")), "b30": x.get("b30"), "rsi": x.get("rsi"), "t200": x.get("t200"),
                        **{k: (round(v) if k in ("cap", "rev", "fcf", "ocf", "ni", "cash", "debt", "net_cash", "bb") and v else r2(v)) for k, v in rt.items()}})

    # Institutional managers (SEC 13F) + daily short-sale volume (FINRA)
    stock_syms = [x["symbol"] for x in scr.get("all", []) if x.get("sector") not in (None, "", "Watchlist")]
    universe = [(x["symbol"], x.get("name"), x.get("price")) for x in scr.get("all", [])] + \
               [(x["symbol"], x.get("name"), x.get("price")) for x in (fd or {}).get("all", [])]
    step("institutions (SEC 13F)", lambda: institutions.run(universe, ROOT / "docs" / "inst", ROOT / "data" / "inst_cusip.json", stock_syms), None)
    step("13F: stock splits + what managers bought and sold", lambda: institutions.fix_splits(ROOT / "docs" / "inst"), None)
    hist = step("congress history", lambda: congress.history(cg_new_all, ROOT / "data" / "congress_history.json"), [])
    step("congress portfolios", lambda: congress.portfolios(hist, ROOT / "docs" / "congress.json"), None)
    step("SEC filings: 8-K, 13D/13G, IPOs", lambda: filings.run(ROOT / "docs"), None)
    step("government contractors (USAspending)", lambda: contractors.run(ROOT / "docs"), None)
    step("short volume (FINRA)", lambda: shorts.run([u[0] for u in universe], ROOT / "docs" / "short.json"), None)

    facts = overnight.facts(on) + premarket.facts(pm) + signals.facts(mkt, scr, buys, clusters, cg_new, cg_log, cx, heads + cx_news) + funds.facts(fd)
    text = report.data_text(mkt, buys, sells, clusters, heads, scr, cg_new)
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    site = cfg.get("site_url") or (f"https://{repo.split('/')[0].lower()}.github.io/{repo.split('/')[1]}/" if "/" in repo else "")
    fresh = [c for c in clusters if c.get("fresh")]   # alerts: only clusters someone joined in this run
    reasons = alert_reasons(args.kind, cfg, mkt, buys, fresh, cg_new)
    rel_report = f"reports/{now_et:%Y/%m/%d}/{now_et:%H%M}-ET.md"

    # what the fact-check needs to catch wrong sector labels and wrong up/down claims
    meta = {"sector": {x["symbol"]: x["sector"] for x in scr.get("all", []) if x.get("sector")},
            "d1": {**{x["symbol"]: x["d1"] for x in scr.get("all", []) if x.get("d1") is not None},
                   **{x["sector"]: x["d1"] for x in scr.get("sectors", [])},
                   **{r["symbol"]: r["d1"] for r in (fd or {}).get("all", []) if r.get("d1") is not None}}}
    meta["cal"] = {"earnings": [e for e in (cal or {}).get("earnings", []) if (e.get("cap") or 0) >= 2e10],
                   "economy": [e for e in (cal or {}).get("economy", []) if e.get("country") == "United States"]}
    meta["members"] = sorted({congress.clean_name(t["politician"]).lower() for t in cg_log if t.get("politician")})
    if pm:  # a pre-market brief talks about pre-market moves: check up/down claims against those, not yesterday's
        meta["d1"] = premarket.meta_moves(pm)
    skip_ai = args.no_llm or args.phase == "data"
    prev = last_brief(state)
    ai, model = (None, "skipped") if skip_ai else step(
        "AI brief", lambda: llm.brief(facts, text, cfg, kind, prev, meta), (None, "error"))
    if skip_ai and not args.no_llm:  # the published brief is written by code from this run's numbers (bot/brief.py), not by a model
        txt = step("market brief", lambda: briefing.write(mkt, scr, cx, mgauge, huge, clusters, cg_log, meta, on, pm, congress.clean_name), None)
        if txt:
            lab, iso = f"{now_et:%a %-I:%M %p} ET", now_et.isoformat(timespec="seconds")
            ai, model = txt, "code"
            prev = {"time": lab, "text": txt, "crypto": llm.split_crypto(txt), "kind": kind, "source": "code", "iso": iso}
            AI_JSON.write_text(json.dumps({"time_label": lab, "time": iso, "kind": kind, "ai": txt, "ai_crypto": prev["crypto"], "source": "code"}))
    elif ai:
        state["last_brief"] = prev = {"time": f"{now_et:%a %-I:%M %p} ET", "text": ai, "crypto": llm.split_crypto(ai), "kind": kind}
    version = now_et.isoformat(timespec="seconds")

    md = report.markdown(now_et, args.kind, ai or (prev and f"_(written {prev['time']})_\n\n{prev['text']}"), mkt, buys, sells, clusters, heads, checked, cg_new, site)
    exp_d = step("what markets expect", lambda: expect.build(ROOT / "data"), {})
    board_d = step("scoreboard", lambda: board.build(ROOT / "data", fscreen), {})
    payload = {
        "time_label": f"{now_et:%a %b %-d, %Y · %-I:%M %p} ET", "kind": kind,
        "version": version, "ai": prev and prev["text"], "ai_crypto": prev and (prev.get("crypto") or llm.split_crypto(prev["text"])),
        "ai_time": prev and prev["time"], "ai_kind": prev and prev.get("kind"), "facts": facts,
        "ai_source": prev and prev.get("source", "ai"), "ai_iso": prev and prev.get("iso"),
        "indices": mkt.get("indices", []), "screener": {k: v for k, v in scr.items() if k != "all"},
        "huge_buys": huge, "clusters": clusters, "cluster_tickers": sorted(cl_t), "sells": sells, "news": state.get("news_log", heads)[:15],
        "congress": sorted(cg_log, key=lambda t: t["filed"], reverse=True)[:400],
        "board": board_d, "expect": {k: exp_d[k] for k in ("fed", "opt") if exp_d.get(k)}, "crypto": cx, "perps": perps, "hlb": hlb, "crypto_news": state.get("crypto_news_log", cx_news)[:12], "funds": fd,
        "names": [[x["symbol"], x["name"]] for x in scr.get("all", [])],  # instant stock search
        "calendar": cal, "curve": curve, "fscreen": fscreen,
        "evidence": verified({**json.loads((ROOT / "bot" / "evidence.json").read_text()), "recent": json.loads((ROOT / "bot" / "evidence_recent.json").read_text()), "reg": json.loads((ROOT / "bot" / "evidence_regimes.json").read_text()), "green": json.loads((ROOT / "bot" / "evidence_green.json").read_text())}),
        "sigstats": json.loads((ROOT / "bot" / "signal_stats.json").read_text()),
        "mgauge": mgauge, "mstats": json.loads((ROOT / "bot" / "market_stats.json").read_text()),
        "heat": [[x["symbol"], x["sector"], x["d1"]] for x in scr.get("all", []) if x.get("sector") not in (None, "", "Watchlist")],
    }
    step("dashboard", lambda: dashboard.render(ROOT / "docs" / "index.html", payload), None)
    # the open page polls this and offers a refresh when newer data is published
    (ROOT / "docs" / "version.json").write_text(json.dumps({"version": version, "time_label": payload["time_label"]}))
    out = ROOT / rel_report
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md)
    (ROOT / "reports" / "latest.md").write_text(md)
    (ROOT / "data" / "latest.json").write_text(json.dumps(
        {"time_et": now_et.isoformat(), "facts": facts, "market": mkt, "buys": buys, "sells": sells,
         "clusters": clusters, "news": heads, "crypto": {k: v for k, v in cx.items() if k != "coins"}},
        indent=1, default=str))
    STATE.write_text(json.dumps(state))
    if args.phase != "data":  # the data phase never calls the AI; keep the last AI run's diagnosis
        write_debug(now_et, args.kind, ai, model)
    # hand-off for the AI phase (not committed; see .gitignore)
    (ROOT / "data" / "payload.json").write_text(json.dumps(
        {"payload": payload, "text": text, "report": rel_report, "reasons": reasons, "site": site,
         "buys": buys[:8], "clusters": fresh, "meta": meta}, default=str))
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(summary).write_text(md)
    print(f"✔ report: {rel_report}  ({len(buys)} buys, {len(clusters)} clusters, model={model})")
    if not os.environ.get("SKIP_SCAN"):   # last, so a slow or blocked data source can't touch the rest of the site
        step("market scanner", lambda: scan.run(ROOT / "docs", {x["symbol"]: (x.get("name"), x["sector"]) for x in scr.get("all", []) if x.get("sector") not in (None, "", "Watchlist")},
                                                huge, cg_log), None)
        step("options activity", lambda: options.run(ROOT / "docs", [(x["symbol"], x.get("dollar_vol")) for x in scr.get("all", []) if x.get("sector") not in (None, "", "Watchlist")]), None)
    closes = step("S&P 500 closes", lambda: market.closes(screener.CLOSES), None)
    react = {} if closes is None else step("earnings reactions", lambda: reactions.run(ROOT / "docs" / "earnings_hist.json", closes, cal), {})
    if closes is not None:
        step("world markets", lambda: world.run(ROOT / "docs"), None)
        step("signals now + public flow", lambda: flow.run(ROOT / "docs", closes, mgauge, cx, react, http), None)
    step("public records per stock", lambda: smart.run(ROOT / "docs", react), None)
    step("moving together, alerts, search names", lambda: together.run(ROOT / "docs"), None)
    step("check against official sources", lambda: verify.run(ROOT / "docs"), None)
    send_alert(args, reasons, site, ai, buys, fresh)


def alert_reasons(kind, cfg, mkt, buys, clusters, cg_new):
    a, icfg = cfg["alerts"], cfg["insider"]
    idx = {r["name"]: r for r in mkt.get("indices", [])}
    reasons = []
    if kind == "daily":
        reasons.append("daily wrap")
    if big := [e for e in buys if e["value"] >= icfg["big_buy_usd"]]:
        reasons.append(f"{len(big)} insider buy(s) ≥ ${icfg['big_buy_usd']:,}")
    if clusters:
        reasons.append(f"{len(clusters)} cluster buy(s)")
    if big_cg := [t for t in cg_new if t["amount_low"] >= 250001]:
        reasons.append(f"{len(big_cg)} Congress trade(s) ≥ $250K")
    if abs((idx.get("S&P 500") or {}).get("d1") or 0) >= a["spx_move_pct"]:
        reasons.append(f"S&P 500 {idx['S&P 500']['d1']:+.2f}%")
    if abs((idx.get("VIX") or {}).get("d1") or 0) >= a["vix_move_pct"]:
        reasons.append(f"VIX {idx['VIX']['d1']:+.1f}%")
    return reasons


def send_alert(args, reasons, site, ai, buys, clusters):
    if reasons and not args.no_notify:
        notify.send(notify.alert_text(site, ai, buys, clusters, reasons))
        print(f"✔ alert sent: {', '.join(reasons)}")


def write_debug(now_et, kind, ai, model):
    (ROOT / "data" / "llm_debug.json").write_text(json.dumps(
        {"time_et": now_et.isoformat(), "kind": kind, "ok": bool(ai), "result": None if ai else model,
         "calls": llm.DEBUG}, indent=1))


def run_ai_phase(args, cfg):
    """Writes the AI brief to docs/ai.json (the page loads it live) plus a report file.
    It never rewrites docs/index.html, so it can't overwrite newer data published meanwhile."""
    p = json.loads((ROOT / "data" / "payload.json").read_text())
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    pl = p["payload"]
    now_et = datetime.now(timezone.utc).astimezone(ZoneInfo("America/New_York"))
    ai, model = step("AI brief", lambda: llm.brief(pl["facts"], p["text"], cfg, pl["kind"], last_brief(state), p.get("meta")),
                     (None, "error"))
    write_debug(now_et, pl["kind"], ai, model)
    source = "ai"
    if not ai:  # never leave an old brief up: publish one written by code from the facts (always accurate, always fresh)
        ai, source = llm.facts_brief(pl["facts"]), "facts"
        ai = ai and llm.with_watch(ai, p.get("meta"), pl["kind"])
        print(f"  AI brief failed; publishing the facts summary instead ({model})")
    if ai:
        AI_JSON.write_text(json.dumps({
            "time_label": f"{now_et:%a %-I:%M %p} ET", "time": now_et.isoformat(timespec="seconds"),
            "data_time": pl["time_label"], "kind": pl["kind"], "ai": ai, "ai_crypto": llm.split_crypto(ai), "source": source}))
        out = ROOT / f"reports/{now_et:%Y/%m/%d}/{now_et:%H%M}-ET-brief.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        title = "🧠 AI Brief" if source == "ai" else "📋 Auto Brief (from the data)"
        out.write_text(f"# {title}: {now_et:%a %b %-d, %Y %-I:%M %p} ET\n_from data at {pl['time_label']}_\n\n{ai}\n")
    print(f"✔ AI phase done (model={model}, ok={bool(ai)})")
    if pl["kind"] == "daily":
        send_alert(args, ["daily wrap"], p["site"], ai, p["buys"], p["clusters"])
