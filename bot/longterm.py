"""Ten Hyperliquid wallets that hold for days to months and were profitable in most months: what they hold now, per coin and per wallet.
List + the history of their closed shorts: bot/hl_longterm.json (made by research/hl_longterm.py, 2026-12-25; wallets were picked by looking back).
Read on every data run (10 small requests). Writes docs/smart/longterm.json; if too few wallets answer, the last file stays. Main exchange only.
Recent moves: each wallet/coin has a saved size (docs/smart/_longterm_state.json, the bot's memory: don't delete on `live`). When the position differs from it by $100K+ and
10%+ (or opens/closes at $25K+), that is one move and the saved size becomes the new one, so slow TWAP orders add up instead of slipping under the limit. Moves started 2026-12-26.
New positions: the ten plus 22 more long holders ("x" in the json, [address, typical hold in days]) are watched for positions that went from flat (under 10% of the
new size) to open; st["o"] = {address/coin: [time, side]}, seeded once from "o" in the json (research/hl_openings.py, traced to the trade that opened each). Only ones still
held at $100K+ are shown, for 45 days, with the exchange's own entry price and PnL. "t" in the json = the test of past openings (no better than any other day).
Page wording: what they hold and what happened; no advice."""
import json
import time
from concurrent.futures import ThreadPoolExecutor

from .winners import _post

MOVE, EDGE, KEEP = 100_000, 25_000, 60 * 86400
BIG, SHOW = 100_000, 45 * 86400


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


def moves(base, new, px, now):
    """base {coin: size} is updated in place; returns [[time, coin, action, side, $ change, $ after, price]]"""
    out = []
    for c in sorted(set(base) | set(new)):
        o, n, p = base.get(c, 0.0), new.get(c, 0.0), px.get(c)
        if not p or o == n:
            continue
        d, a, b = abs(n - o) * p, abs(o) * p, abs(n) * p
        if o * n < 0 and max(a, b) >= EDGE:
            act, side = "flip", n
        elif not o:
            act, side = "open", n
        elif not n:
            act, side = "close", o
        else:
            act, side = ("add" if abs(n) > abs(o) else "cut"), n
        if act in ("add", "cut") and (d < MOVE or d < .1 * max(a, b)) or act in ("open", "close") and d < EDGE:
            if act == "close":
                base.pop(c)
            continue                                     # too small so far: the saved size stays, so slow changes add up
        out.append([now, c, act, 1 if side > 0 else -1, round(d), round(b), p])
        if n:
            base[c] = n
        else:
            base.pop(c, None)
    return out


def openings(st, seed, P, evs, now):
    """st["o"] is kept up to date; P = {address: {coin: [size, $ value, entry, PnL]}}; returns [[time, address, coin, side, $ now, entry, price now, PnL]], newest first"""
    O = st.setdefault("o", {f"{a}/{c}": [t, s] for t, a, c, s in seed})
    for t, a, c, act, s, d, b, _ in evs:
        if act in ("open", "flip") or act == "add" and b - d < .1 * b:
            O[f"{a}/{c}"] = [t, s]
    out = []
    for k, (t, s) in list(O.items()):
        a, c = k.split("/", 1)
        if a not in P:
            continue                                     # not read this time
        q = P[a].get(c)
        if not q or q[0] * s <= 0 or now - t > SHOW:
            O.pop(k)
        elif q[1] >= BIG:
            out.append([t, a, c, s, round(q[1]), q[2], q[1] / abs(q[0]), round(q[3])])
    return sorted(out, key=lambda r: -r[0])


def run(docs, here):
    J = json.loads((here / "hl_longterm.json").read_text())

    def one(w):
        try:
            return w[0], _post({"type": "clearinghouseState", "user": w[0]}), dict(_post({"type": "portfolio", "user": w[0]})).get("perpAllTime", {}).get("pnlHistory") or []
        except Exception:
            return w[0], None, None

    def more(w):
        try:
            return w[0], _post({"type": "clearinghouseState", "user": w[0]})
        except Exception:
            return w[0], None
    with ThreadPoolExecutor(3) as ex:
        R = [r for r in ex.map(one, J["w"]) if r[1] and r[2]]
        X = [r for r in ex.map(more, J["x"]) if r[1]]
    if len(R) < 0.8 * len(J["w"]):
        return None
    coins, W = summarize({a: d for a, d, _ in R})
    now = int(time.time())
    sp = docs / "smart" / "_longterm_state.json"
    sp.parent.mkdir(exist_ok=True)
    try:
        st = json.loads(sp.read_text())
    except Exception:
        st = {"since": now, "b": {}, "ev": []}
    try:
        px = {k: float(v) for k, v in _post({"type": "allMids"}).items()}
    except Exception:
        px = {}
    P = {a: {p["position"]["coin"]: [float(p["position"][k]) for k in ("szi", "positionValue", "entryPx", "unrealizedPnl")] for p in d["assetPositions"] if float(p["position"]["szi"])}
         for a, d in [r[:2] for r in R] + X}
    fresh = []
    if px:
        for a, q in P.items():
            new = {c: v[0] for c, v in q.items()}
            if a in st["b"]:
                fresh += [[e[0], a, *e[1:]] for e in moves(st["b"][a], new, px, now)]
            else:
                st["b"][a] = new
        st["ev"] += fresh
        st["ev"] = sorted((e for e in st["ev"] if now - e[0] <= KEEP), key=lambda e: -e[0])[:300]
    new = openings(st, J["o"], P, fresh, now)
    sp.write_text(json.dumps(st, separators=(",", ":")))
    pnl = {a: round(float(h[-1][1])) for a, _, h in R}
    rows = [[*w, pnl[w[0]], *W[w[0]]] for w in J["w"] if w[0] in W]
    keep = [r for i, r in enumerate(coins) if i < 15 or r[0] in J["h"]]
    out = {"at": now, "since": st["since"], "ev": st["ev"][:100], "new": new, "test": J["t"], "hd": dict(J["x"]), "np": len(P), "npof": len(J["w"]) + len(J["x"]), "n": len(R), "of": len(J["w"]), "coins": keep, "more": len(coins) - len(keep), "w": rows, "h": J["h"], "hat": J["at"]}
    (docs / "smart" / "longterm.json").write_text(json.dumps(out, separators=(",", ":")))
    return len(R)
