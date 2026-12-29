"""Hyperliquid outcome markets (HIP-4): current odds for games, season winners, the Fed decision and crypto price questions.

Hyperliquid only: Polymarket and Kalshi terms bar sharing their data (CLAUDE.md, 2026-12-13), so they are not used.
Comparisons that are allowed:
  - Fed decision vs the odds from 30-day fed funds futures (data/expect.json, written by expect.py).
  - Games vs sportsbooks (median no-vig chance across U.S. books) from The Odds API, whose terms allow showing odds on a
    website. Only when the ODDS_API_KEY secret is set; read at most every ODDS_EVERY_MIN minutes (default 720: twice a day fits the free 500 credits a month) per league,
    only for leagues with a Hyperliquid game in the next 3 days, and kept in docs/smart/_odds_cache.json.

Prices: an outcome coin "#<outcome id><side>" pays $1 if that side wins, so its price = the implied chance. midPx (book mid),
markPx (Hyperliquid's mark: median of best bid, best ask, last trade); "thin" = no usable book. 24h volume = both sides' dayNtlVlm (side 0 + side 1 = contracts traded).

docs/smart/outcomes.json: {"at", "g": games, "f": season winners, "fed", "x": crypto price questions, "ob": sportsbook read times}
  game: {"id", "lg", "sp", "st" (unix start), "stg", "v" (venue), "vol", "o": [[name, coin, px, prev px, thin 0/1], ...], "bk": [chance per o, ...] | null, "nb": books}
  season winner: {"id", "lg", "o": [[name, coin, px, prev], ...], "vol"}
  fed: {"label", "d", "o": [[name, coin, px, prev], ...], "fut": [cut, hold, hike] % | null}
  crypto: {"id", "a" (asset), "k" ("above"/"touch"), "lvl", "t" (unix), "coin", "px", "prev", "vol", "v", "src" (price it settles on)}"""
import json
import os
import re
import statistics
import time
from calendar import timegm
from pathlib import Path

from .util import http

INFO = "https://api.hyperliquid.xyz/info"
ODDS_SPORT = {"NBA": "basketball_nba", "NFL": "americanfootball_nfl", "NCAAF": "americanfootball_ncaaf", "Premier League": "soccer_epl",
              "La Liga": "soccer_spain_la_liga", "Serie A": "soccer_italy_serie_a", "NHL": "icehockey_nhl", "Champions League": "soccer_uefa_champs_league"}
LEAGUE = [(r"^NBA", "NBA"), (r"NFL", "NFL"), (r"College Football|NCAA ?F|NCAA College Football", "NCAAF"), (r"^EPL$|English Premier League", "Premier League"),
          (r"La Liga", "La Liga"), (r"Serie A", "Serie A"), (r"NHL", "NHL"), (r"Champions League", "Champions League")]
DROP = {"fc", "afc", "cf", "sc", "the", "and", "de", "of", "club", "rcd", "ac", "as", "ssc", "us", "calcio", "hotspur", "&"}


def _kv(s):
    return dict(x.split(":", 1) for x in (s or "").split("|") if ":" in x)


def _t(s):
    """'20261230-1930' (UTC) -> unix"""
    try:
        return timegm(time.strptime(s, "%Y%m%d-%H%M"))
    except (TypeError, ValueError):
        return None


def _league(c):
    c = (c or "").strip()
    return next((n for p, n in LEAGUE if re.search(p, c, re.I)), c)


def _words(n):
    return {w for w in re.findall(r"[a-z0-9]+", (n or "").lower().replace("&", " and ")) if w not in DROP}


def _same(a, b):
    """How well two team names match: shared words (a 1-3 letter word may stand for a longer one, e.g. 'LA C' ~ 'Clippers')."""
    A, B = _words(a), _words(b)
    s = len(A & B)
    s += 0.5 * sum(1 for x in A - B if len(x) <= 3 and any(y.startswith(x) for y in B - A))
    return s / max(1, min(len(A), len(B)))


def _thin(c):
    """No usable order book: one side empty (midPx missing) or so wide that Hyperliquid's mid sits at 0.5 far from the mark."""
    try:
        return c.get("midPx") is None or (float(c["midPx"]) == 0.5 and abs(float(c["markPx"]) - 0.5) > 0.05)
    except (KeyError, TypeError, ValueError):
        return True


def _px(ctx, coin):
    """(price, price a day ago, 24h $ volume, thin). Price = markPx (median of best bid, best ask and last trade): midPx is 0.5
    whenever a book is empty or very wide, which is common in these markets."""
    c = ctx.get(coin) or {}
    try:
        return (round(float(c["markPx"]), 4), (round(float(c["prevDayPx"]), 4) if c.get("prevDayPx") else None), float(c.get("dayNtlVlm") or 0), int(_thin(c)))
    except (KeyError, TypeError, ValueError):
        return None, None, 0.0, 1


def _odds(sp, key, cache, now, every):
    """Sportsbook h2h odds for one league, cached. Returns the events list (possibly from cache)."""
    c = cache.get(sp) or {}
    if c.get("t", 0) > now - every * 60:
        return c.get("ev") or []
    try:
        raw = http(f"https://api.the-odds-api.com/v4/sports/{sp}/odds/?apiKey={key}&regions=us&markets=h2h&oddsFormat=decimal", timeout=20, retries=1)
        ev = []
        for e in json.loads(raw):
            books = []
            for b in e.get("bookmakers") or []:
                m = next((m for m in b.get("markets") or [] if m.get("key") == "h2h"), None)
                if not m:
                    continue
                inv = {o["name"]: 1 / float(o["price"]) for o in m.get("outcomes") or [] if float(o.get("price") or 0) > 1}
                tot = sum(inv.values())
                if len(inv) >= 2 and tot:
                    books.append({k: v / tot for k, v in inv.items()})   # vig removed: chances scaled to add to 100%
            if books:
                names = set().union(*books)
                ev.append({"st": timegm(time.strptime(e["commence_time"], "%Y-%m-%dT%H:%M:%SZ")), "h": e.get("home_team"), "a": e.get("away_team"),
                           "p": {n: round(statistics.median([b[n] for b in books if n in b]), 4) for n in names}, "nb": len(books)})
        cache[sp] = {"t": now, "ev": ev}
        return ev
    except Exception as e:   # noqa: BLE001 (keep the last good copy)
        print(f"  odds {sp}: {e}")
        cache[sp] = {**c, "t": now - every * 60 + 1800}   # retry in 30 min
        return c.get("ev") or []


def _match(g, evs):
    """Sportsbook chances in the order of g['o'] ('Draw' = the draw), or (None, 0). The two teams are paired with the book's
    two names the way that fits best; each must share at least half its words."""
    teams = [x[0] for x in g["o"] if x[0] != "Draw"]
    if len(teams) != 2:
        return None, 0
    best = None
    for e in evs:
        if abs(e["st"] - g["st"]) > 12 * 3600:
            continue
        names = [k for k in e["p"] if k != "Draw"]
        if len(names) != 2:
            continue
        pairs = [(names[0], names[1]), (names[1], names[0])]
        sc, (n0, n1) = max(((_same(teams[0], x) + _same(teams[1], y), (x, y)) for x, y in pairs), key=lambda z: z[0])
        if _same(teams[0], n0) < 0.5 or _same(teams[1], n1) < 0.5:
            continue
        pick = {teams[0]: n0, teams[1]: n1, "Draw": "Draw"}
        out = [e["p"].get(pick[x[0]]) for x in g["o"]]
        if None in out:
            continue
        key = (-sc, abs(e["st"] - g["st"]))
        if best is None or key < best[0]:
            best = (key, out, e["nb"])
    return (best[1], best[2]) if best else (None, 0)


def run(docs, data):
    now = int(time.time())
    meta = json.loads(http(INFO, data={"type": "outcomeMeta"}, timeout=20))
    _, ctxs = json.loads(http(INFO, data={"type": "spotMetaAndAssetCtxs"}, timeout=30))
    ctx = {c["coin"]: c for c in ctxs if str(c.get("coin", "")).startswith("#")}
    O = {o["outcome"]: o for o in meta.get("outcomes") or []}
    games, fut, fed, xs = [], [], None, []

    def side(oid, s):
        return _px(ctx, f"#{oid}{s}")

    for q in meta.get("questions") or []:
        d, nm = _kv(q.get("description")), q.get("name")
        named = [O[i] for i in q.get("namedOutcomes") or [] if i in O]
        if nm == "template:sportsContestResult":
            st = _t(d.get("scheduledStart"))
            rows, vol = [], 0.0
            for o in named:
                p, prev, v, _ = side(o["outcome"], 0)
                vol += v + side(o["outcome"], 1)[2]
                name = _kv(o["description"]).get("participant") or ("Draw" if "Draw" in o["name"] else "?")
                rows.append([name, f"#{o['outcome']}0", p, prev, side(o["outcome"], 0)[3]])
            if st and rows and any(r[2] is not None for r in rows):
                games.append({"id": q["question"], "lg": _league(d.get("competition")), "sp": "soccer", "st": st, "stg": d.get("stage") or "",
                              "v": (named[0].get("venue") if named else None), "vol": round(vol), "o": rows})
        elif nm == "template:sportsTournamentWinner":
            rows, vol = [], 0.0
            for o in named:
                p, prev, v, _ = side(o["outcome"], 0)
                vol += v + side(o["outcome"], 1)[2]
                rows.append([_kv(o["description"]).get("participant") or "?", f"#{o['outcome']}0", p, prev, side(o["outcome"], 0)[3]])
            if rows:
                fut.append({"id": q["question"], "lg": _league(d.get("competition")), "season": d.get("season") or "", "vol": round(vol),
                            "o": sorted(rows, key=lambda r: -(r[2] or 0))})
        elif nm == "template:policyRateDecision":
            lab = {"template:policyRateNoChange": "No change", "template:policyRateDecrease": "Cut", "template:policyRateIncrease": "Hike"}
            rows = [[lab.get(o["name"], o["name"]), f"#{o['outcome']}0", *side(o["outcome"], 0)[:2], side(o["outcome"], 0)[3]] for o in named]
            sd = (d.get("scheduledDecision") or "")[:8]
            fed = {"label": d.get("decisionLabel") or "", "d": f"{sd[:4]}-{sd[4:6]}-{sd[6:]}" if len(sd) == 8 else "", "o": rows, "fut": None}

    for o in O.values():
        d, nm = _kv(o.get("description")), o.get("name")
        if nm == "template:sportsContestWinner":
            st = _t(d.get("scheduledStart"))
            pa, pva, va, ta = side(o["outcome"], 0)
            pb, pvb, vb, tb = side(o["outcome"], 1)
            if st and (pa is not None or pb is not None):
                games.append({"id": o["outcome"], "lg": _league(d.get("competition")), "sp": (d.get("sport") or "").lower(), "st": st, "stg": d.get("stage") or "",
                              "v": o.get("venue"), "vol": round(va + vb),
                              "o": [[d.get("participantA") or "A", f"#{o['outcome']}0", pa, pva, ta], [d.get("participantB") or "B", f"#{o['outcome']}1", pb, pvb, tb]]})
        elif nm in ("template:binaryPrice", "template:priceTouch", "template:binaryPriceExternal", "Recurring"):
            if nm == "Recurring" and d.get("class") != "priceBinary":
                continue
            asset = d.get("perp") or d.get("shortName") or d.get("underlying") or (d.get("instrument") or "").split("/")[0]
            lvl = d.get("threshold") or d.get("target") or d.get("targetPrice")
            t = _t(d.get("time") or d.get("expiry"))
            p, prev, v, th = side(o["outcome"], 0)
            v += side(o["outcome"], 1)[2]
            if asset and lvl and t and t > now and p is not None:
                pd = (d.get("priceDescription") or "").lower()
                src = "Chainlink" if "chain.link" in (d.get("feed") or "") else "1-second VWAP" if "vwap" in pd else "Hyperliquid mark" if "mark" in pd else "Hyperliquid trades" if "trade" in pd else ""
                xs.append({"id": o["outcome"], "a": asset, "k": "touch" if nm == "template:priceTouch" else "above", "lvl": float(lvl), "t": t,
                           "coin": f"#{o['outcome']}0", "px": p, "prev": prev, "vol": round(v), "v": o.get("venue"), "src": src, "th": th})

    if fed:
        try:
            rows = json.loads((Path(data) / "expect.json").read_text())["fed"]["rows"]
            r = next((r for r in rows if r["d"] == fed["d"]), None)
            if r:
                fed["fut"] = r["step"]   # [cut, hold, hike] in %
        except (OSError, KeyError, ValueError, TypeError):
            pass

    # sportsbooks (optional)
    key, ob = os.environ.get("ODDS_API_KEY", "").strip(), {}
    cpath = Path(docs) / "smart" / "_odds_cache.json"
    if key:
        try:
            cache = json.loads(cpath.read_text())
        except (OSError, ValueError):
            cache = {}
        every = int(os.environ.get("ODDS_EVERY_MIN") or 720)
        soon = {g["lg"] for g in games if now - 6 * 3600 < g["st"] < now + 3 * 86400}
        for lg, sp in ODDS_SPORT.items():
            if lg not in soon:
                continue
            evs = _odds(sp, key, cache, now, every)
            ob[lg] = (cache.get(sp) or {}).get("t")
            for g in games:
                if g["lg"] == lg:
                    g["bk"], g["nb"] = _match(g, evs)
        cpath.write_text(json.dumps(cache, separators=(",", ":")))

    games.sort(key=lambda g: (g["st"], -g["vol"]))
    xs.sort(key=lambda x: (x["t"], x["a"], x["lvl"]))
    out = {"at": now, "g": games, "f": sorted(fut, key=lambda f: -f["vol"]), "fed": fed, "x": xs, "ob": ob}
    (Path(docs) / "smart").mkdir(parents=True, exist_ok=True)
    (Path(docs) / "smart" / "outcomes.json").write_text(json.dumps(out, separators=(",", ":")))
    print(f"  outcomes: {len(games)} games, {len(fut)} season markets, {len(xs)} crypto, fed {'yes' if fed else 'no'}, books {list(ob)}")
    return out
