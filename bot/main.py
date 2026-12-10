import argparse
import json
import os
import traceback
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from . import congress, dashboard, insiders, llm, market, news, notify, report, screener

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
    cg_new, cg_log = step("congress trades (House)", lambda: congress.fetch(state), ([], state.get("congress_log", [])))

    # Only recent Congress trades: late filers sometimes disclose trades from many months ago
    cg_cut = datetime.fromordinal(now_et.date().toordinal() - cfg.get("congress_max_age_days", 90)).date().isoformat()
    cg_new = [t for t in cg_new if t["date"] >= cg_cut]
    cg_log = [t for t in cg_log if t["date"] >= cg_cut]

    text = report.data_text(mkt, buys, sells, clusters, heads, scr, cg_new)
    ai, model = (None, "disabled") if args.no_llm else step("AI brief", lambda: llm.brief(text, cfg), (None, "error"))

    repo = os.environ.get("GITHUB_REPOSITORY", "")
    site = cfg.get("site_url") or (f"https://{repo.split('/')[0].lower()}.github.io/{repo.split('/')[1]}/" if "/" in repo else "")
    md = report.markdown(now_et, args.kind, ai, model, mkt, buys, sells, clusters, heads, checked, cg_new, site)

    cutoff30 = (now_et.date().toordinal() - 30)
    huge = sorted((e for e in state.get("buy_log", [])
                   if "url" in e and e["date"] and datetime.fromisoformat(e["date"]).toordinal() >= cutoff30),
                  key=lambda e: -e["value"])[:150]
    step("dashboard", lambda: dashboard.render(ROOT / "docs" / "index.html", {
        "time_label": f"{now_et:%a %b %d, %Y · %I:%M %p} ET", "kind": args.kind, "ai": ai, "model": model,
        "indices": mkt.get("indices", []), "screener": scr, "huge_buys": huge, "clusters": clusters,
        "cluster_tickers": [c["ticker"] for c in clusters], "sells": sells, "news": heads,
        "congress": sorted(cg_log, key=lambda t: t["filed"], reverse=True)[:400],
    }), None)
    out = ROOT / "reports" / f"{now_et:%Y/%m/%d}" / f"{now_et:%H%M}-ET.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md)
    (ROOT / "reports" / "latest.md").write_text(md)
    (ROOT / "data" / "latest.json").write_text(json.dumps(
        {"time_et": now_et.isoformat(), "model": model, "market": mkt, "buys": buys,
         "sells": sells, "clusters": clusters, "news": heads}, indent=1, default=str))
    STATE.write_text(json.dumps(state))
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
