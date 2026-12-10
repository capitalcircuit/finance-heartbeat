import argparse
import json
import os
import traceback
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from . import congress, crypto, dashboard, funds, insiders, llm, market, news, notify, report, screener, signals

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "data" / "state.json"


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
    ap.add_argument("--kind", default=os.environ.get("HEARTBEAT_KIND", "hourly"), help="hourly | daily")
    args = ap.parse_args()

    cfg = json.loads((ROOT / "config.json").read_text())
    for d in ("data", "reports", "docs"):
        (ROOT / d).mkdir(exist_ok=True)
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    now_et = datetime.now(timezone.utc).astimezone(ZoneInfo("America/New_York"))

    mkt = step("market", lambda: market.snapshot(cfg), {})
    buys, sells, clusters, checked = step("insiders (SEC EDGAR)", lambda: insiders.fetch(cfg, state), ([], [], [], 0))
    heads = step("news", lambda: news.fetch(cfg, state), [])
    scr = step("screener (S&P 500)", lambda: screener.run(cfg), {})
    step("mover news", lambda: signals.mover_news(scr), 0)
    cg_new, cg_log = step("congress trades (House)", lambda: congress.fetch(state), ([], state.get("congress_log", [])))
    cx = step("crypto (CoinGecko)", lambda: crypto.fetch(cfg), {})
    fd = step("funds (ETFs & mutual funds)", lambda: funds.run(cfg), {})
    cx_news = step("crypto news", lambda: news.fetch(cfg, state, 12, cfg.get("crypto_feeds", []), "seen_crypto_news"), [])

    # Only recent Congress trades: late filers sometimes disclose trades from many months ago
    cg_cut = datetime.fromordinal(now_et.date().toordinal() - cfg.get("congress_max_age_days", 90)).date().isoformat()
    cg_new = [t for t in cg_new if t["date"] >= cg_cut]
    cg_log = [t for t in cg_log if t["date"] >= cg_cut]

    # Score insider buys (this run + last 30 days) with price context
    cutoff30 = datetime.fromordinal(now_et.date().toordinal() - 30).date().isoformat()
    recent = [e for e in state.get("buy_log", []) if "url" in e and (e.get("date") or "") >= cutoff30]
    cl_t = {c["ticker"] for c in clusters}
    ctx = step("price context", lambda: signals.price_context([e["ticker"] for e in buys + recent], scr), {})
    buys = signals.rank_buys(buys, ctx, cl_t)
    huge = signals.rank_buys([dict(e) for e in recent], ctx, cl_t)[:150]

    facts = signals.facts(mkt, scr, buys, clusters, cg_new, cg_log, cx, heads + cx_news) + funds.facts(fd)
    text = report.data_text(mkt, buys, sells, clusters, heads, scr, cg_new)
    ai, model = (None, "disabled") if args.no_llm else step(
        "AI brief", lambda: llm.brief(facts, text, cfg, args.kind), (None, "error"))

    repo = os.environ.get("GITHUB_REPOSITORY", "")
    site = cfg.get("site_url") or (f"https://{repo.split('/')[0].lower()}.github.io/{repo.split('/')[1]}/" if "/" in repo else "")
    md = report.markdown(now_et, args.kind, ai, mkt, buys, sells, clusters, heads, checked, cg_new, site)

    scr_pub = {k: v for k, v in scr.items() if k != "all"}
    step("dashboard", lambda: dashboard.render(ROOT / "docs" / "index.html", {
        "time_label": f"{now_et:%a %b %d, %Y · %I:%M %p} ET", "kind": args.kind,
        "ai": ai, "ai_crypto": llm.split_crypto(ai), "facts": facts,
        "indices": mkt.get("indices", []), "screener": scr_pub, "huge_buys": huge, "clusters": clusters,
        "cluster_tickers": sorted(cl_t), "sells": sells, "news": heads,
        "congress": sorted(cg_log, key=lambda t: t["filed"], reverse=True)[:400],
        "crypto": cx, "crypto_news": cx_news, "funds": fd,
        "heat": [[x["symbol"], x["sector"], x["d1"]] for x in scr.get("all", []) if x.get("sector") not in (None, "", "Watchlist")],
    }), None)
    out = ROOT / "reports" / f"{now_et:%Y/%m/%d}" / f"{now_et:%H%M}-ET.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md)
    (ROOT / "reports" / "latest.md").write_text(md)
    (ROOT / "data" / "latest.json").write_text(json.dumps(
        {"time_et": now_et.isoformat(), "facts": facts, "market": mkt, "buys": buys, "sells": sells,
         "clusters": clusters, "news": heads, "crypto": {k: v for k, v in cx.items() if k != "coins"}},
        indent=1, default=str))
    STATE.write_text(json.dumps(state))
    (ROOT / "data" / "llm_debug.json").write_text(json.dumps(
        {"time_et": now_et.isoformat(), "kind": args.kind, "ok": bool(ai), "result": None if ai else model,
         "calls": llm.DEBUG}, indent=1))
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(summary).write_text(md)
    print(f"✔ report: {out.relative_to(ROOT)}  ({len(buys)} buys, {len(clusters)} clusters, model={model})")

    # Alert only when something notable happened (or on the daily wrap)
    a, icfg = cfg["alerts"], cfg["insider"]
    idx = {r["name"]: r for r in mkt.get("indices", [])}
    reasons = []
    if args.kind == "daily":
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
    if reasons and not args.no_notify:
        link = site or (f"https://github.com/{repo}/blob/main/{out.relative_to(ROOT)}" if repo else "")
        notify.send(notify.alert_text(link, ai, buys, clusters, reasons))
        print(f"✔ alert sent: {', '.join(reasons)}")
