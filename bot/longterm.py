"""Ten Hyperliquid wallets that hold for days to months and were profitable in most months: what they hold now, per coin and per wallet.
List + the history of their closed shorts: bot/hl_longterm.json (made by research/hl_longterm.py, 2026-12-25; wallets were picked by looking back).
Read on every data run (10 small requests). Writes docs/smart/longterm.json; if too few wallets answer, the last file stays. Main exchange only.
Page wording: what they hold and what happened; no advice."""
import json
import time
from concurrent.futures import ThreadPoolExecutor

from .winners import _post


def summarize(read):
    """{address: clearinghouseState} -> (coins [[coin, wallets long, wallets short, $ long, $ short, open PnL]], wallets {address: [$ long, $ short, open PnL, positions, biggest 3]})"""
    C, W = {}, {}
    for a, d in read.items():
        P = []
        for p in d["assetPositions"]:
            p = p["position"]
            if float(p["szi"]):
                P.append([p["coin"], 1 if float(p["szi"]) > 0 else -1, round(float(p["positionValue"])), float(p["entryPx"]), round(float(p["unrealizedPnl"]))])
        P.sort(key=lambda p: -p[2])
        W[a] = [sum(p[2] for p in P if p[1] > 0), sum(p[2] for p in P if p[1] < 0), sum(p[4] for p in P), len(P), P[:3]]
        for c, s, v, _, u in P:
            r = C.setdefault(c, [c, 0, 0, 0, 0, 0])
            k = 0 if s > 0 else 1
            r[1 + k] += 1
            r[3 + k] += v
            r[5] += u
    return sorted(C.values(), key=lambda r: -(r[3] + r[4])), W


def run(docs, here):
    J = json.loads((here / "hl_longterm.json").read_text())

    def one(w):
        try:
            return w[0], _post({"type": "clearinghouseState", "user": w[0]}), dict(_post({"type": "portfolio", "user": w[0]})).get("perpAllTime", {}).get("pnlHistory") or []
        except Exception:
            return w[0], None, None
    with ThreadPoolExecutor(3) as ex:
        R = [r for r in ex.map(one, J["w"]) if r[1] and r[2]]
    if len(R) < 0.8 * len(J["w"]):
        return None
    coins, W = summarize({a: d for a, d, _ in R})
    pnl = {a: round(float(h[-1][1])) for a, _, h in R}
    rows = [[*w, pnl[w[0]], *W[w[0]]] for w in J["w"] if w[0] in W]
    keep = [r for i, r in enumerate(coins) if i < 15 or r[0] in J["h"]]
    out = {"at": int(time.time()), "n": len(R), "of": len(J["w"]), "coins": keep, "more": len(coins) - len(keep), "w": rows, "h": J["h"], "hat": J["at"]}
    p = docs / "smart" / "longterm.json"
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(out, separators=(",", ":")))
    return len(R)
