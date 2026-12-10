"""Builds the compact data text for the LLM and the Markdown report."""
from .util import fmt_pct, fmt_usd


def _ins_line(e):
    stake = f", +{e['stake_change_pct']}% stake" if e["type"] == "BUY" and e["stake_change_pct"] else ""
    plan = " [10b5-1 plan]" if e["planned_10b5_1"] else ""
    return (f"{e['type']} {e['ticker']} ({e['issuer']}): {e['owner']} [{e['roles']}] "
            f"{fmt_usd(e['value'])} @ ${e['avg_price']} on {e['date']}{stake}{plan}")


def data_text(mkt, buys, sells, clusters, news, scr=None, congress=None):
    L = ["MARKET (last, 1d, 5d, 1mo):"]
    for r in mkt.get("indices", []) + mkt.get("watchlist", []):
        L.append(f"- {r['name']}: {r['last']:.2f} {fmt_pct(r['d1'])} {fmt_pct(r['d5'])} {fmt_pct(r['m1'])}")
    for k, rows in mkt.get("movers", {}).items():
        L.append(f"{k}: " + ", ".join(f"{q['symbol']} {fmt_pct(q['chg'])}" for q in rows[:6]))
    L.append("\nNEW INSIDER BUYS:" if buys else "\nNEW INSIDER BUYS: none above threshold this run")
    L += [f"- {_ins_line(e)}" for e in buys[:25]]
    if clusters:
        L.append("CLUSTER BUYS (multiple insiders, recent):")
        L += [f"- {c['ticker']}: {c['insiders']} insiders, {fmt_usd(c['total'])}" for c in clusters[:10]]
    if sells:
        L.append("LARGE INSIDER SELLS:")
        L += [f"- {_ins_line(e)}" for e in sells[:10]]
    if scr and scr.get("count"):
        L.append(f"\nS&P 500 BREADTH: {scr['advancers']} up / {scr['decliners']} down")
        L.append("SECTORS 1d: " + ", ".join(f"{x['sector']} {x['d1']:+.2f}%" for x in scr["sectors"]))
        for k, lab in (("gainers", "TOP GAINERS 1d"), ("losers", "TOP LOSERS 1d"), ("week_winners", "TOP 5d"),
                       ("unusual_volume", "UNUSUAL VOLUME")):
            L.append(f"{lab}: " + ", ".join(f"{x['symbol']} {fmt_pct(x['d1'] if k != 'week_winners' else x['d5'])}"
                                             + (f" ({x['rel_vol']}x vol)" if k == "unusual_volume" else "")
                                             for x in scr[k][:8]))
    if congress:
        L.append("\nNEW CONGRESS TRADES (House, disclosed with lag):")
        L += [f"- {t['politician']} ({t['district']}, {t['owner']}): {t['type']} {t['ticker']} {t['amount']} on {t['date']}"
              for t in congress[:15]]
    L.append("\nHEADLINES:")
    L += [f"- {n['title']}" for n in news]
    return "\n".join(L)


def markdown(when_et, kind, ai, model, mkt, buys, sells, clusters, news, checked, congress=(), site=""):
    L = [f"# 📈 Finance Heartbeat — {when_et:%a %b %d, %Y %I:%M %p} ET", f"_{kind} run_"
         + (f" · **[Open the dashboard]({site})**" if site else ""), ""]
    if ai:
        L += ["## 🧠 AI Brief", ai, "", f"<sub>Model: {model}</sub>", ""]
    else:
        L += [f"> AI brief unavailable ({model}). Raw data below.", ""]

    if mkt.get("indices"):
        L += ["## Market", "| | Last | 1D | 5D | 1M |", "|---|---:|---:|---:|---:|"]
        L += [f"| {r['name']} | {r['last']:,.2f} | {fmt_pct(r['d1'])} | {fmt_pct(r['d5'])} | {fmt_pct(r['m1'])} |"
              for r in mkt["indices"]]
        L.append("")
    if mkt.get("watchlist"):
        L += ["## Watchlist (sorted by today's move)", "| Ticker | Last | 1D | 5D | 1M |", "|---|---:|---:|---:|---:|"]
        L += [f"| {r['symbol']} | {r['last']:,.2f} | {fmt_pct(r['d1'])} | {fmt_pct(r['d5'])} | {fmt_pct(r['m1'])} |"
              for r in mkt["watchlist"]]
        L.append("")
    titles = {"day_gainers": "Top gainers", "day_losers": "Top losers", "most_actives": "Most active"}
    for k, rows in mkt.get("movers", {}).items():
        if rows:
            L.append(f"**{titles[k]}:** " + " · ".join(f"{q['symbol']} {fmt_pct(q['chg'])}" for q in rows))
    L.append("")

    L += [f"## 🟢 Insider Buys ({len(buys)} new, {checked} filings checked)"]
    if buys:
        L += ["| Ticker | Insider | Role | Value | Avg $ | Stake Δ | Date |", "|---|---|---|---:|---:|---:|---|"]
        for e in buys[:40]:
            stake = f"+{e['stake_change_pct']}%" if e["stake_change_pct"] else ""
            plan = " ⓟ" if e["planned_10b5_1"] else ""
            L.append(f"| [{e['ticker']}]({e['url']}) | {e['owner']}{plan} | {e['roles']} | {fmt_usd(e['value'])} "
                     f"| {e['avg_price']} | {stake} | {e['date']} |")
        L.append("\n<sub>ⓟ = pre-planned 10b5-1 trade (weaker signal)</sub>")
    else:
        L.append("_No new open-market insider buys above threshold._")
    L.append("")
    if clusters:
        L += ["## 🔥 Cluster Buys (2+ insiders, recent)"]
        L += [f"- **{c['ticker']}** ({c['issuer']}): {c['insiders']} insiders, {fmt_usd(c['total'])}" for c in clusters]
        L.append("")
    if sells:
        L += ["## 🔴 Large Insider Sells"]
        L += [f"- [{e['ticker']}]({e['url']}) {e['owner']} ({e['roles']}): {fmt_usd(e['value'])} @ ${e['avg_price']}"
              for e in sells[:15]]
        L.append("")
    if congress:
        L += ["## 🏛️ New Congress Trades", "| Member | Ticker | Type | Amount | Traded | Owner |", "|---|---|---|---|---|---|"]
        L += [f"| {t['politician']} ({t['district']}) | [{t['ticker']}]({t['url']}) | {t['type']} | {t['amount']} "
              f"| {t['date']} | {t['owner']} |" for t in congress[:40]]
        L.append("")
    if news:
        L += ["## 📰 Headlines"] + [f"- [{n['title']}]({n['link']})" for n in news] + [""]
    L.append("---\n<sub>Data: SEC EDGAR, Yahoo Finance, public RSS. Prices may be delayed. Not financial advice.</sub>")
    return "\n".join(L)
