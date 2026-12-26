"""Largest Hyperliquid positions per perp, long/short split, and recent whale moves.

Hyperliquid has no public "who holds this coin" list, so we watch a fixed set of large accounts: the 500 biggest by account value
among those that traded $1M+ in the last 30 days (from the public leaderboard; `crypto.hl_leaders` writes data/hl_whales_list.json
hourly). Each run reads the positions of the ~200 wallets checked longest ago (clearinghouseState, weight 2 each, 4 at a time), so
every wallet is re-read about every 15 minutes. A move is a change of $500K+ in one wallet's position since its last reading.

Both files sit in docs/smart/ because the data workflow already publishes that folder to `live` (changing the workflow file needs a token
with the `workflow` scope). docs/smart/_whales_state.json = last reading per wallet + the move log: the bot's memory, don't delete it on `live`.
docs/smart/whales.json (loaded only by coin pages and the wallet tracker):
  {"at", "nw" (wallets with a reading in the last 2 h), "min" (smallest account value watched),
   "c": {coin: {"L": long $, "S": short $, "nl", "ns" (accounts), "top": [[addr, name, side 1/-1, $ value, entry, uPnL, leverage, liq px], ...10]}},
   "ev": [[unix time, addr, name, coin, kind, side, $ change, $ after, price], ...]}   kind = open/add/cut/close/flip
"sh" = sharp whales (see `sharp`), "ns" = how many of the watched accounts qualify.
Main exchange only (HIP-3 / xyz markets need a dex parameter)."""
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .util import http

PER_RUN, BUDGET, MOVE, KEEP_S = 200, 45, 500_000, 7 * 86400


def _read(addr):
    d = json.loads(http("https://api.hyperliquid.xyz/info", data={"type": "clearinghouseState", "user": addr}, timeout=15, retries=1))
    out = {}
    for a in d.get("assetPositions") or []:
        p = a.get("position") or {}
        try:
            sz = float(p["szi"])
            if not sz:
                continue
            v = float(p["positionValue"])
            lev = (p.get("leverage") or {}).get("value")
            out[p["coin"]] = [sz, round(v), float(p["entryPx"]), round(float(p.get("unrealizedPnl") or 0)), lev,
                              float(p["liquidationPx"]) if p.get("liquidationPx") else None]
        except (KeyError, TypeError, ValueError):
            continue
    return out


def _moves(addr, name, old, new, now):
    ev = []
    for c in set(old) | set(new):
        a, b = old.get(c), new.get(c)
        s0, s1 = (a[0] if a else 0.0), (b[0] if b else 0.0)
        if s0 == s1:
            continue
        px = (b[1] / abs(s1)) if b else (a[1] / abs(s0))   # mark price at this reading (or at the last one, for a close)
        if s0 and s1 and (s0 > 0) != (s1 > 0):
            kind, d = "flip", abs(s1) * px
        elif not s0:
            kind, d = "open", abs(s1) * px
        elif not s1:
            kind, d = "close", abs(s0) * px
        else:
            kind, d = ("add" if abs(s1) > abs(s0) else "cut"), abs(abs(s1) - abs(s0)) * px
        if d < MOVE:
            continue
        side = 1 if (s1 or s0) > 0 else -1
        ev.append([now, addr, name, c, kind, side, round(d), round(abs(s1) * px), px])
    return ev


def sharp(ev, W, good, now):
    """Sharp whales = watched accounts that are up $1M+ all-time and up over 30 days (crypto.hl_leaders). Their $500K+ moves of the last 24 h, netted per wallet and coin
    (+ bought, - sold; a flip counts its new side): [[last time, address, name, coin, net $, position now $ (+ long, - short), price at the last move, all-time profit, 30-day profit]]"""
    N = {}
    for t, a, nm, c, kind, side, d, _, px in ev:                      # newest first
        if a in good and t > now - 86400:
            r = N.setdefault((a, c), [t, a, nm, c, 0, 0, px, *good[a]])
            r[4] += d * side * (1 if kind in ("open", "add", "flip") else -1)
    for (a, c), r in N.items():
        p = W.get(a, {}).get("p", {}).get(c)
        r[5] = (1 if p[0] > 0 else -1) * p[1] if p else 0
    return sorted((r for r in N.values() if abs(r[4]) >= MOVE), key=lambda r: -r[0])[:60]


def run(docs, data):
    try:
        L = json.loads((data / "hl_whales_list.json").read_text())
    except Exception:
        return None
    sp = docs / "smart" / "_whales_state.json"
    sp.parent.mkdir(exist_ok=True)
    try:
        st = json.loads(sp.read_text())
    except Exception:
        st = {}
    W, now = st.get("w", {}), int(time.time())
    names = {r[0]: (r[1], r[2]) for r in L["w"]}
    good = {r[0]: r[3] for r in L["w"] if len(r) > 3 and r[3]}
    W = {a: w for a, w in W.items() if a in names}
    todo = sorted(names, key=lambda a: W.get(a, {}).get("t", 0))[:PER_RUN]
    ev, t0, done = st.get("ev", []), time.time(), 0
    with ThreadPoolExecutor(4) as ex:
        futs = {a: ex.submit(_read, a) for a in todo}
        for a, f in futs.items():
            left = BUDGET - (time.time() - t0)
            try:
                p = f.result(timeout=max(0.1, left))
            except Exception:
                continue
            old = W.get(a)
            if old:
                ev += _moves(a, names[a][0], old["p"], p, now)
            W[a] = {"t": now, "p": p}
            done += 1
        if time.time() - t0 > BUDGET:
            for f in futs.values():
                f.cancel()
    ev = sorted([e for e in ev if e[0] > now - KEEP_S], key=lambda e: -e[0])[:1000]
    sp.write_text(json.dumps({"w": W, "ev": ev}, separators=(",", ":")))
    C, nw = {}, 0
    for a, w in W.items():
        if w["t"] < now - 7200:
            continue
        nw += 1
        for c, (sz, v, e, u, lev, liq) in w["p"].items():
            x = C.setdefault(c, {"L": 0, "S": 0, "nl": 0, "ns": 0, "top": []})
            k = "L" if sz > 0 else "S"
            x[k] += v
            x["n" + k.lower()] += 1
            x["top"].append([a, names[a][0], 1 if sz > 0 else -1, v, e, u, lev, liq])
    for x in C.values():
        x["top"] = sorted(x["top"], key=lambda r: -r[3])[:10]
    try:
        st_ = json.loads((Path(__file__).parent / "hl_sharp_test.json").read_text())     # what prices did after past trades like these (research/hl_sharp_after.py)
    except Exception:
        st_ = None
    out = {"at": now, "nw": nw, "min": round(min(av for _, av in names.values())), "c": C, "ev": ev[:250], "sh": sharp(ev, W, good, now), "ns": len(good), "st": st_}
    (docs / "smart" / "whales.json").write_text(json.dumps(out, separators=(",", ":")))
    print(f"  whales: read {done}/{len(todo)} wallets, {nw} current, {len(C)} coins, {len(ev)} moves")
    return out
