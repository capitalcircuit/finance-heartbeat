"""Public records per stock for the stock pages: docs/smart/<first letter>.json = {TICKER: {i: insider trades, c: House trades, q: 13F managers last quarter, g: government contracts, e: 8-K filings, w: 13D/13G stakes}}.
Built from the files the other modules publish, so a stock page loads one small file instead of four big ones. Also adds company name, sector and size to docs/insiders.json."""
import json
from pathlib import Path

PER = 40   # rows per stock and kind


def _read(p):
    return json.loads(p.read_text()) if p.exists() else {}


def run(docs, react=None):
    docs = Path(docs)
    I, C, M, G, S = (_read(docs / f) for f in ("insiders.json", "congress.json", "inst/_moves.json", "gov.json", "scan.json"))
    L = _read(docs / "filings.json")
    if I.get("rows") and S.get("rows"):   # a price 50 times today's is a typing error in the filing
        px = {r[S["cols"].index("s")]: r[S["cols"].index("p")] for r in S["rows"]}
        I["rows"] = [r for r in I["rows"] if not px.get(r[1]) or r[6] < 50 * px[r[1]]]
    out = {}
    add = lambda t, k, v: out.setdefault(t, {}).setdefault(k, []).append(v)
    for r in I.get("rows", []):
        if len(out.get(r[1], {}).get("i", ())) < PER:
            add(r[1], "i", [r[0], *r[3:]])
    for t in sorted(C.get("trades", []), key=lambda t: (t["f"], t["d"]), reverse=True):
        if t.get("t") and len(out.get(t["t"], {}).get("c", ())) < PER:
            add(t["t"], "c", [t["ty"], t["p"], t["amt"], t["d"], t["f"], t.get("u"), t.get("o")])
    for t, m in (M.get("m") or {}).items():
        out.setdefault(t, {})["q"] = {k: m[k] for k in ("up", "dn", "new", "out", "dv", "top")}
    for x in G.get("co", []):
        out.setdefault(x["t"], {})["g"] = {"c": x["c"], "p": x["p"], "sh": x["sh"]}
    for r in L.get("ev", []):
        if len(out.get(r[1], {}).get("e", ())) < 12:
            add(r[1], "e", [r[0], r[3], r[4]])
    for r in L.get("own", []):
        if len(out.get(r[1], {}).get("w", ())) < 12:
            add(r[1], "w", [r[0], *r[3:]])
    for t, L in ((react or {}).get("q") or {}).items():   # earnings reactions, see bot/reactions.py
        if L:
            out.setdefault(t, {})["r"] = L
    for t, p in ((react or {}).get("p") or {}).items():
        out.setdefault(t, {})["rp"] = p
    folder = docs / "smart"
    folder.mkdir(exist_ok=True)
    by = {}
    for t, v in out.items():
        if t[:1].isalpha():
            by.setdefault(t[0], {})[t] = v
    for L, v in by.items():
        (folder / f"{L}.json").write_text(json.dumps({"period": M.get("period"), "managers": M.get("managers"), "gov_to": G.get("to"), "s": v}, separators=(",", ":")))
    if I.get("rows") and S.get("rows"):
        c = {k: S["cols"].index(k) for k in ("s", "n", "sec", "cap", "ind")}
        have = {r[1] for r in I["rows"]}
        I["tk"] = {r[c["s"]]: [r[c["n"]], r[c["sec"]], r[c["cap"]], r[c["ind"]]] for r in S["rows"] if r[c["s"]] in have}
        (docs / "insiders.json").write_text(json.dumps(I, separators=(",", ":")))
    print(f"  public records: {len(out)} stocks, {len(by)} files")
