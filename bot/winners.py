"""Wallets up $1M+ on Hyperliquid perps: what they added or cut in each coin over the last 24 h, with a running record of what the price did next.

Follows research/hl_sharp_24h.py (RESULTS_CRYPTO.md, 2026-12-25): freshly added shorts were a weak 24 h lead, sitting short meant nothing.
Candidates: data/hl_winners_list.json (crypto.hl_leaders). Each run vets a few (portfolio = perp profit without spot holdings; 5 days of fills =
too-fast bots are left out, as in the test), re-vetted weekly; bot/hl_winners_seed.json gives a head start. Every ~3 h the positions of the
vetted wallets are read and compared with the reading closest to 24 h earlier. The first reading of each UTC day is logged for coins with 3+ wallets that
moved $25K+, and scored at the first reading 24 h later. Nothing is ever removed from the log because it did badly.
docs/smart/_winners_state.json = the bot's memory (don't delete on `live`); docs/smart/winners.json = the page's file. Main exchange only.
Page wording: say what they did and the record; no "smart money", no buy/sell advice."""
import json
import time
from concurrent.futures import ThreadPoolExecutor

from .util import http

VET, EVERY, MOVE, MINP, WEEK, DAY = 6, 2.8 * 3600, 25_000, 1e6, 7 * 86400, 86400


def _post(body):
    return json.loads(http("https://api.hyperliquid.xyz/info", data=body, timeout=15, retries=1))


def _vet(a):
    pf = dict(_post({"type": "portfolio", "user": a})).get("perpAllTime", {}).get("pnlHistory") or []
    pnl = float(pf[-1][1]) if pf else 0.0
    if pnl < MINP:
        return [int(time.time()), round(pnl), 0]
    f = _post({"type": "userFillsByTime", "user": a, "startTime": int((time.time() - 5 * DAY) * 1000), "aggregateByTime": True})
    return [int(time.time()), round(pnl), int(len(f) < 2000)]


def _pos(a):
    d = _post({"type": "clearinghouseState", "user": a})
    return {p["position"]["coin"]: float(p["position"]["szi"]) for p in d["assetPositions"] if float(p["position"]["szi"])}


def compare(new, old, px):
    """{coin: [sellers, buyers, net $, accounts long, accounts short, $ long, $ short]}; only wallets present in both readings count as movers."""
    C = {}
    for a, P in new.items():
        O = old.get(a) if old else None
        for c in set(P) | set(O or {}):
            if c not in px:
                continue
            q = P.get(c, 0.0) * px[c]
            r = C.setdefault(c, [0, 0, 0.0, 0, 0, 0.0, 0.0])
            if abs(q) >= MOVE:
                k = 0 if q > 0 else 1
                r[3 + k] += 1
                r[5 + k] += abs(q)
            if O is not None:
                d = q - O.get(c, 0.0) * px[c]
                if abs(d) >= MOVE:
                    r[0 if d < 0 else 1] += 1
                    r[2] += d
    return C


def flag(r):
    """-1 = more wallets sold than bought and net selling, 1 = the reverse, 0 = neither; None = fewer than 3 wallets moved."""
    if r[0] + r[1] < 3:
        return None
    return -1 if r[0] > r[1] and r[2] < 0 else 1 if r[1] > r[0] and r[2] > 0 else 0


def score(log, px, now):
    for e in log:                                        # e = [time, coin, flag, sellers, buyers, net $, price, change % | None, 1 = scored/void]
        if e[8] or now - e[0] < DAY - 600:
            continue
        if now - e[0] <= 32 * 3600 and e[1] in px:
            e[7] = round((px[e[1]] / e[6] - 1) * 100, 2)
        e[8] = 1                                         # no reading within 32 h: left unscored


def record(log):
    f = lambda L: {"n": len(L), "down": round(100 * sum(x < 0 for x in L) / len(L)), "avg": round(sum(L) / len(L), 2)} if L else {"n": 0}
    done = [e for e in log if e[7] is not None]
    return {"s": f([e[7] for e in done if e[2] == -1]), "b": f([e[7] for e in done if e[2] == 1]), "all": f([e[7] for e in done])}


def run(docs, data, here):
    try:
        L = json.loads((data / "hl_winners_list.json").read_text())["w"]
    except Exception:
        return None
    sp = docs / "smart" / "_winners_state.json"
    sp.parent.mkdir(exist_ok=True)
    try:
        st = json.loads(sp.read_text())
    except Exception:
        st = {"v": {}, "s": [], "log": []}
        try:
            st["v"] = json.loads((here / "hl_winners_seed.json").read_text())
        except Exception:
            pass
    V, now = st["v"], int(time.time())
    names = {a: nm for a, nm in L}
    for a in sorted((a for a in names if now - V.get(a, [0])[0] > WEEK), key=lambda a: V.get(a, [0])[0])[:VET]:
        try:
            V[a] = _vet(a)
        except Exception:
            continue
    st["v"] = V = {a: v for a, v in V.items() if a in names}
    use = [a for a, v in V.items() if v[2] and v[1] >= MINP]
    if use and (not st["s"] or now - st["s"][-1][0] >= EVERY):
        m, cx = _post({"type": "metaAndAssetCtxs"})
        X = {a["name"]: x for a, x in zip(m["universe"], cx) if x.get("midPx")}
        px = {c: float(x["midPx"]) for c, x in X.items()}
        new = {}
        with ThreadPoolExecutor(4) as ex:
            for a, f in [(a, ex.submit(_pos, a)) for a in use]:
                try:
                    new[a] = f.result()
                except Exception:
                    continue
        if len(new) >= 0.7 * len(use):
            now = int(time.time())
            prev = min((s for s in st["s"] if 20 * 3600 <= now - s[0] <= 28 * 3600), key=lambda s: abs(now - s[0] - DAY), default=None)
            C = compare(new, prev[1] if prev else None, px)
            score(st["log"], px, now)
            if prev and not any(e[0] // DAY == now // DAY for e in st["log"]):
                st["log"] += [[now, c, flag(r), r[0], r[1], round(r[2]), px[c], None, 0] for c, r in C.items() if flag(r) is not None]
            st["s"] = [s for s in st["s"] if now - s[0] <= 28 * 3600] + [[now, new]]
            rows = [[c, r[0], r[1], round(r[2]), r[3], r[4], round(r[5]), round(r[6]), flag(r), px[c], round((px[c] / float(X[c]["prevDayPx"]) - 1) * 100, 2),
                     round(float(X[c]["funding"]) * 876000, 1)] for c, r in C.items() if r[0] + r[1] or r[3] + r[4] >= 3]
            rows.sort(key=lambda r: ({-1: 0, 1: 1, 0: 2, None: 3}[r[8]], -abs(r[3]), -(r[6] + r[7])))
            out = {"at": now, "n": len(new), "vet": [len(V), len(names)], "since": prev[0] if prev else None, "first": st["s"][0][0], "rows": rows[:120],
                   "log": sorted((e[:8] for e in st["log"] if e[2]), key=lambda e: -e[0])[:60], "rec": record(st["log"])}
            (docs / "smart" / "winners.json").write_text(json.dumps(out, separators=(",", ":")))
            print(f"  winners: {len(new)}/{len(use)} wallets read, {len(rows)} coins, compared: {bool(prev)}, log {len(st['log'])}")
    sp.write_text(json.dumps(st, separators=(",", ":")))
    return len(use)
