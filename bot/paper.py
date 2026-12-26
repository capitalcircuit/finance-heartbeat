"""Paper trading of the Hyperliquid strategies tested in research/hlbt (rules: research/hlbt/RULES.md). No orders are ever sent: this only keeps score, from Dec 26 2026 on.
Every data run reads one request (all prices, funding, volume); new decisions once an hour (C), a day (B) or a week (A, D1), at the price seen at that moment, 0.095% cost per side, real funding.
docs/smart/_paper_state.json = the books and 7 days of hourly prices: the bot's memory, don't delete it on `live`. docs/smart/paper.json = what the page shows.
A: weekly, long top / short bottom 20% by 28-day return. B: BTC above its 50-day average, else cash. C: short after 3 green hours below the 7-day average, +5% / -8% / 7 days, 20 slots.
D1: weekly, long the 20% with the lowest 7-day funding, short the 20% with the highest. Universe: $5M+ a day over 30 days, 60+ days of history. If data is missing or old, no new trade is made."""
import json
import time

from .util import http

API, COST, DAY = "https://api.hyperliquid.xyz/info", .00095, 86400
NAMES = ("A", "B", "C", "D1")


def _post(b):
    for k in range(3):
        try:
            return json.loads(http(API, data=b, timeout=20, retries=1))
        except Exception:                                      # most often the request limit
            if k == 2:
                raise
            time.sleep(8)


def book():
    return {"nav": 1.0, "peak": 1.0, "dd": 0.0, "pos": {}, "n": 0, "won": 0, "sum": 0.0, "log": [], "hist": [], "fund": 0.0, "cost": 0.0}


def close(b, c, px, now):
    s, e, q, t, acc = b["pos"].pop(c)
    fee = q * COST * px / e
    pnl = s * q * (px / e - 1) + acc - fee
    b["nav"] += s * q * (px / e - 1) - fee
    b["cost"] -= fee
    b["n"] += 1; b["won"] += pnl > 0; b["sum"] += pnl / q
    b["log"] = [[now, c, s, e, px, round(pnl / q * 100, 2), t]] + b["log"][:49]


def open_(b, c, s, q, px, now):
    b["nav"] -= q * COST; b["cost"] -= q * COST
    b["pos"][c] = [s, px, q, now, -q * COST]


def equity(b, px):
    return b["nav"] + sum(s * q * (px[c] / e - 1) for c, (s, e, q, _, _) in b["pos"].items() if c in px)


def target(b, w, px, now):
    """weekly / daily books: close what is no longer wanted on that side, open what is new, and resize the rest by closing and reopening only if it is off by a quarter"""
    eq = equity(b, px)
    for c in list(b["pos"]):
        s, e, q, _, _ = b["pos"][c]
        want = w.get(c, 0) * eq
        if c in px and (want * s <= 0 or abs(q * px[c] / e - abs(want)) > .25 * abs(want)):
            close(b, c, px[c], now)
    for c, x in w.items():
        if x and c not in b["pos"] and c in px:
            open_(b, c, 1 if x > 0 else -1, abs(x) * eq, px[c], now)


def legs(rank, frac=.2):
    """rank = coins best first -> weights: 0.5 long over the top fifth, 0.5 short over the bottom fifth"""
    if len(rank) < 10:
        return None
    n = max(1, round(len(rank) * frac))
    return {**{c: .5 / n for c in rank[:n]}, **{c: -.5 / n for c in rank[-n:]}}


def step(st, px, fund, now, uni, m28, btc50=None, fund7=None):
    """one run; everything it needs is passed in, so it can be tested without the network"""
    B, hr = st["b"], now // 3600
    gap = min(hr - st.get("hr", hr), 24)
    for b in B.values():
        for c, p in b["pos"].items():
            if gap and c in fund and c in px:
                g = -p[0] * p[2] * px[c] / p[1] * fund[c] * gap
                p[4] += g; b["nav"] += g; b["fund"] += g
        for c in [c for c in b["pos"] if c not in px]:         # delisted: out at the entry-side last price we have
            h = st["px"].get(c); close(b, c, h[-1][1] if h else b["pos"][c][1], now)
    c_ = B["C"]
    for c in list(c_["pos"]):
        s, e, q, t, _ = c_["pos"][c]
        r = s * (px[c] / e - 1)
        if r <= -.08 or r >= .05 or now - t >= 7 * DAY:
            close(c_, c, px[c], now)
    if gap or "hr" not in st:                                  # a new hour: store the prices, look for signal C
        H = st["px"]
        for c in uni:
            if c in px:
                H[c] = [x for x in H.get(c, []) if x[0] > hr - 172] + [[hr, px[c]]]
        for c in [c for c in H if H[c][-1][0] < hr - 172]:
            H.pop(c)
        st["hr"] = hr
        for c in uni:
            h = H.get(c, [])
            if len(h) < 150 or [x[0] for x in h[-5:]] != list(range(hr - 4, hr + 1)) or c in c_["pos"] or len(c_["pos"]) >= 20:
                continue
            v = [x[1] for x in h]
            if v[-1] > v[-2] > v[-3] > v[-4] and v[-4] <= v[-5] and v[-1] < sum(v[-168:]) / len(v[-168:]):
                open_(c_, c, -1, equity(c_, px) / 20, px[c], now)
    if btc50 is not None and "BTC" in px:
        target(B["B"], {"BTC": 1.0} if btc50 else {}, px, now) if bool(B["B"]["pos"]) != btc50 else None
    if m28:
        w = legs(sorted((c for c in m28 if c in uni), key=lambda c: -m28[c]))
        if w: target(B["A"], w, px, now); st["wA"] = now // DAY
    if fund7:
        w = legs(sorted((c for c in fund7 if c in uni), key=lambda c: fund7[c]))
        if w: target(B["D1"], w, px, now); st["wD"] = now // DAY
    for b in B.values():
        eq = equity(b, px); b["peak"] = max(b["peak"], eq); b["dd"] = min(b["dd"], eq / b["peak"] - 1); d = now // DAY
        b["hist"] = [x for x in b["hist"] if x[0] != d][-399:] + [[d, round(eq, 5)]]


def run(docs, data):
    """data/perps.json (crypto.perps) holds the daily table {"d": day, "c": {symbol: [28-day %, 14-day %, 30-day volume $, days, close]}}"""
    J = json.loads((data / "perps.json").read_text()); mom = J.get("mom") or {}
    now = int(time.time()); day = now // DAY; sp = docs / "smart" / "_paper_state.json"
    sp.parent.mkdir(exist_ok=True)
    st = json.loads(sp.read_text()) if sp.exists() else {"since": now, "px": {}, "b": {k: book() for k in NAMES}}
    meta, ctx = _post({"type": "metaAndAssetCtxs"})
    px, fund = {}, {}
    for u, c in zip(meta["universe"], ctx):
        p = c.get("midPx") or c.get("markPx")
        if p and not u.get("isDelisted"):
            px[u["name"]] = float(p); fund[u["name"]] = float(c.get("funding") or 0)
    if len(px) < 100 or "BTC" not in px:
        return None
    fresh = mom.get("d") == day * DAY                          # 28-day table of the last completed UTC day
    M = {(s if s in px else "k" + s): r for s, r in (mom.get("c") or {}).items() if r[2] >= 5e6 and r[3] >= 60}
    uni = set(M) if fresh else st.get("uni", set())
    st["uni"] = sorted(uni)
    if len(st["px"]) < .8 * len(uni) and st.get("seed", 0) < 5:  # first run: fill the last 7 days from hourly candles
        st["seed"] = st.get("seed", 0) + 1
        for c in sorted(uni - set(st["px"])):
            try:
                k = _post({"type": "candleSnapshot", "req": {"coin": c, "interval": "1h", "startTime": (now - 170 * 3600) * 1000, "endTime": now * 1000}})
                st["px"][c] = [[x["t"] // 3600000 + 1, float(x["c"])] for x in k if x["T"] < now * 1000]
            except Exception:
                pass
            time.sleep(.6)
    btc50 = m28 = f7 = None
    if st.get("dB") != day:
        k = [float(x["c"]) for x in _post({"type": "candleSnapshot", "req": {"coin": "BTC", "interval": "1d", "startTime": (day - 51) * DAY * 1000, "endTime": now * 1000}}) if x["T"] < day * DAY * 1000 + 5]
        if len(k) >= 50:
            btc50 = k[-1] > sum(k[-50:]) / 50; st["dB"] = day
    if fresh and day - st.get("wA", 0) >= 7:
        m28 = {c: r[0] for c, r in M.items()}
    if fresh and day - st.get("wD", 0) >= 7:
        f7 = {}
        for c in uni:
            try:
                q = _post({"type": "fundingHistory", "coin": c, "startTime": (now - 7 * DAY) * 1000})
                if len(q) > 140:
                    f7[c] = sum(float(x["fundingRate"]) for x in q)
            except Exception:
                pass
            time.sleep(.6)
        if len(f7) < .8 * len(uni):
            f7 = None                                          # too much missing: no trade
    step(st, px, fund, now, uni, m28, btc50, f7)
    sp.write_text(json.dumps(st, separators=(",", ":")))
    out = {"at": now, "since": st["since"], "b": {}}
    for k, b in st["b"].items():
        out["b"][k] = {"ret": round((equity(b, px) - 1) * 100, 2), "dd": round(b["dd"] * 100, 2), "n": b["n"], "won": b["won"], "avg": round(b["sum"] / b["n"] * 100, 2) if b["n"] else None, "fund": round(b["fund"] * 100, 2),
                       "cost": round(b["cost"] * 100, 2), "pos": [[c, s, e, px.get(c), round(s * (px.get(c, e) / e - 1) * 100, 2)] for c, (s, e, q, t, _) in sorted(b["pos"].items(), key=lambda x: -x[1][2])], "log": b["log"][:10], "hist": b["hist"][-120:]}
    (docs / "smart" / "paper.json").write_text(json.dumps(out, separators=(",", ":")))
    print("  paper: " + ", ".join(f"{k} {v['ret']:+.2f}% ({len(v['pos'])} open, {v['n']} closed)" for k, v in out["b"].items()))
    return out
