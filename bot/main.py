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
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    site = cfg.get("site_url") or (f"https://{repo.split('/')[0].lower()}.github.io/{repo.split('/')[1]}/" if "/" in repo else "")
    reasons = alert_reasons(args.kind, cfg, mkt, buys, clusters, cg_new)
    rel_report = f"reports/{now_et:%Y/%m/%d}/{now_et:%H%M}-ET.md"

    skip_ai = args.no_llm or args.phase == "data"
    ai, model = (None, "skipped") if skip_ai else step(
        "AI brief", lambda: llm.brief(facts, text, cfg, args.kind, state.get("last_brief")), (None, "error"))
    if ai:
        state["last_brief"] = {"time": f"{now_et:%a %I:%M %p} ET", "text": ai}

    md = report.markdown(now_et, args.kind, ai, mkt, buys, sells, clusters, heads, checked, cg_new, site)
    payload = {
        "time_label": f"{now_et:%a %b %d, %Y · %I:%M %p} ET", "kind": args.kind,
        "ai": ai, "ai_crypto": llm.split_crypto(ai), "facts": facts,
        "indices": mkt.get("indices", []), "screener": {k: v for k, v in scr.items() if k != "all"},
        "huge_buys": huge, "clusters": clusters, "cluster_tickers": sorted(cl_t), "sells": sells, "news": heads,
        "congress": sorted(cg_log, key=lambda t: t["filed"], reverse=True)[:400],
        "crypto": cx, "crypto_news": cx_news, "funds": fd,
        "heat": [[x["symbol"], x["sector"], x["d1"]] for x in scr.get("all", []) if x.get("sector") not in (None, "", "Watchlist")],
    }
    step("dashboard", lambda: dashboard.render(ROOT / "docs" / "index.html", payload), None)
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
         "buys": buys[:8], "clusters": clusters}, default=str))
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(summary).write_text(md)
    print(f"✔ report: {rel_report}  ({len(buys)} buys, {len(clusters)} clusters, model={model})")
    if args.phase != "data":
        send_alert(args, reasons, site, ai, buys, clusters)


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
    """Adds the AI brief to the dashboard/report published by the data phase."""
    p = json.loads((ROOT / "data" / "payload.json").read_text())
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    pl = p["payload"]
    now_et = datetime.now(timezone.utc).astimezone(ZoneInfo("America/New_York"))
    ai, model = step("AI brief", lambda: llm.brief(pl["facts"], p["text"], cfg, pl["kind"], state.get("last_brief")),
                     (None, "error"))
    write_debug(now_et, pl["kind"], ai, model)
    if ai:
        pl["ai"], pl["ai_crypto"] = ai, llm.split_crypto(ai)
        step("dashboard", lambda: dashboard.render(ROOT / "docs" / "index.html", pl), None)
        for path in (ROOT / p["report"], ROOT / "reports" / "latest.md"):
            if path.exists():
                path.write_text(path.read_text().replace(
                    "> AI brief unavailable this run. Raw data below.", "## 🧠 AI Brief\n" + ai, 1))
        state["last_brief"] = {"time": pl["time_label"], "text": ai}
        STATE.write_text(json.dumps(state))
    print(f"✔ AI phase done (model={model}, ok={bool(ai)})")
    send_alert(args, p["reasons"], p["site"], ai, p["buys"], p["clusters"])
