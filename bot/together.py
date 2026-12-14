"""Three small files made from the ones other modules publish:
- docs/together.json: stocks on which insiders, members of Congress and large managers lean the same way (page: Moving together). The rule for each source is the one the
  stock pages use (flowLine() in the template), so a stock never says one thing here and another there. Tested in research/regimes.py: no edge.
- docs/alerts.json: the last days of insider trades, Congress reports and 8-K filings, for the optional browser alerts. The browser picks out the watchlist; nothing about it reaches us.
- docs/people.json: members of Congress and large managers, so the search box finds them. Also adds name, sector and industry of each traded stock to congress.json."""
import json
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from .congress import _mid, clean_name
from .insiders import is_person, parties

INS_DAYS, CON_DAYS = 90, 180


def _read(p):
    return json.loads(p.read_text()) if p.exists() else {}


def leans(I, T, M, today):
    """{ticker: {"i": [direction, bought $, buyers, sold $, sellers, last date], "c": [direction, buyers, sellers, names, last date], "q": [direction, adding, cutting, est. $]}}"""
    ago = lambda n: (today - timedelta(days=n)).isoformat()
    ins, con, out = {}, {}, {}
    for r in I:
        if (r["f"] or r["d"]) >= ago(INS_DAYS) and (r["ty"] == "B" and is_person(r["r"]) or r["ty"] == "S" and not r["pl"]):
            ins.setdefault(r["t"], []).append(r)
    for t in T:
        if t["f"] >= ago(CON_DAYS) and t["ty"] in ("BUY", "SELL") and t.get("t"):
            con.setdefault(t["t"], []).append(t)
    for t, L in ins.items():
        b, s = [r for r in L if r["ty"] == "B"], [r for r in L if r["ty"] == "S"]
        bv, sv, nb, ns = sum(r["v"] for r in b), sum(r["v"] for r in s), parties({r["o"] for r in b}), parties({r["o"] for r in s})
        d = 1 if bv >= 1e5 and bv > sv and nb >= ns else -1 if sv >= 2e6 and sv > bv and ns >= nb else 0
        out.setdefault(t, {})["i"] = [d, round(bv), nb, round(sv), ns, max(r["f"] or r["d"] for r in (b if d > 0 else s if d < 0 else L))]
    for t, L in con.items():
        b, s = ({x["p"] for x in L if x["ty"] == k} for k in ("BUY", "SELL"))
        d = 1 if len(b) - len(s) >= 2 else -1 if len(s) - len(b) >= 2 else 0
        side = [x for x in L if x["ty"] == ("BUY" if d > 0 else "SELL")] if d else L
        by = {}
        for x in side:
            by[x["p"]] = by.get(x["p"], 0) + _mid(x["amt"])
        out.setdefault(t, {})["c"] = [d, len(b), len(s), [clean_name(p) for p, _ in sorted(by.items(), key=lambda x: -x[1])[:6]], max(x["f"] for x in side)]
    for t, m in M.items():
        n = m["up"] + m["dn"]
        sh = m["up"] / n if n >= 10 else None
        out.setdefault(t, {})["q"] = [0 if sh is None else 1 if sh >= .55 else -1 if sh <= .45 else 0, m["up"], m["dn"], m.get("dv")]
    return out


def alerts(I, T, E, today):
    cut = (today - timedelta(days=4)).isoformat()
    A = [[f"i{r['a'].split('/')[-1]}{r['ty']}", r["t"], "ins", r["ty"], r["o"], r["v"], r["f"] or r["d"], r["a"]] for r in I if (r["f"] or r["d"]) >= cut and not r.get("am")]
    seen = set()
    for t in T:
        k = f"c{t['p']}{t['t']}{t['ty']}{t['f']}"
        if t["f"] >= cut and t.get("t") and t["ty"] in ("BUY", "SELL") and k not in seen:
            seen.add(k)
            A.append([k, t["t"], "con", t["ty"][0], clean_name(t["p"]), t["amt"], t["f"], t.get("u")])
    A += [[f"e{r[-1]}", r[1], "8k", "", r[3], None, r[0], r[4]] for r in E if r[0] >= cut]
    return A[:3000]


def run(docs):
    I, C, M, S, L, X = (_read(docs / f) for f in ("insiders.json", "congress.json", "inst/_moves.json", "scan.json", "filings.json", "inst/_index.json"))
    I, T = [dict(zip(I["cols"], r)) for r in I.get("rows", [])], C.get("trades", [])
    S = {r["s"]: r for r in (dict(zip(S["cols"], r)) for r in S.get("rows", []))}
    today = datetime.now(ZoneInfo("America/New_York")).date()
    F = leans(I, T, M.get("m") or {}, today)
    rows = []
    for t, x in F.items():
        d = [x.get(k, [0])[0] for k in "icq"]
        up, dn = d.count(1), d.count(-1)
        if t in S and (up >= 2 or dn >= 2 or (up and dn)):
            r = S[t]
            rows.append({"t": t, "n": r.get("n"), "sec": r.get("sec"), "cap": r.get("cap"), "m1": r.get("m1"), "k": "up" if up >= 2 and not dn else "dn" if dn >= 2 and not up else "mix", "z": max(up, dn), **{k: x.get(k) for k in "icq"}})
    rows.sort(key=lambda r: (-r["z"], -(r["cap"] or 0)))
    J = {"at": datetime.now(timezone.utc).isoformat(timespec="minutes"), "period": M.get("period"), "managers": M.get("managers"), "days": [INS_DAYS, CON_DAYS], "rows": rows}
    (docs / "together.json").write_text(json.dumps(J, separators=(",", ":")))
    (docs / "alerts.json").write_text(json.dumps({"at": J["at"], "a": alerts(I, T, L.get("ev", []), today)}, separators=(",", ":")))
    ppl = [[p["slug"], clean_name(p["name"]), "c", f"{p.get('chamber') or 'House'} · {p.get('district') or ''}".strip(" ·")] for p in C.get("people", [])]
    ppl += [[k, v["name"], "m", "13F manager"] for k, v in (X.get("inst") or {}).items() if (docs / "inst" / f"{k}.json").exists()]
    (docs / "people.json").write_text(json.dumps(ppl, separators=(",", ":")))
    if T:
        C["tk"] = {t: [S[t].get("n"), S[t].get("sec"), S[t].get("ind")] for t in sorted({x["t"] for x in T if x.get("t")}) if t in S}
        (docs / "congress.json").write_text(json.dumps(C, separators=(",", ":")))
    k = [r["k"] for r in rows]
    print(f"  together: {k.count('up')} buying, {k.count('dn')} selling, {k.count('mix')} split; {len(ppl)} people and managers")
