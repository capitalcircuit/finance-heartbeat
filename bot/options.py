"""Options activity across the most traded names -> docs/options.json, once per session after the close (contract volume is final, open interest is the morning's).
Per stock, first 4 expiries: call/put volume and open interest, at-the-money implied volatility, expected move by the nearest expiry at least 5 days out, and contracts whose volume is above their open interest."""
import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

ETFS = ["SPY", "QQQ", "IWM", "TLT", "GLD", "SLV", "HYG", "XLF", "XLE", "SMH", "IBIT", "EEM"]
N, EXP = 90, 4


def _one(sym):
    import yfinance as yf
    t = yf.Ticker(sym)
    E = t.options[:EXP]
    if not E:
        return None
    r, px = {"s": sym, "cv": 0, "pv": 0, "co": 0, "po": 0, "iv": None, "mv": None, "md": None}, None
    U, traded = [], None
    for e in E:
        ch = t.option_chain(e); px = px or ch.underlying.get("regularMarketPrice")
        C, P = ch.calls.fillna(0), ch.puts.fillna(0)
        for k, o, df in (("cv", "co", C), ("pv", "po", P)):
            r[k] += int(df.volume.sum()); r[o] += int(df.openInterest.sum())
        for k, df in (("C", C), ("P", P)):
            if len(df):
                m = df.lastTradeDate.max(); m = m.tz_convert("America/New_York").date().isoformat(); traded = max(traded or m, m)
            for x in df[(df.volume >= 1000) & (df.volume > 2 * df.openInterest)].itertuples():
                if px and (px - x.strike if k == "C" else x.strike - px) > .05 * px:
                    continue   # deep in the money: mostly dividend, exercise and arbitrage trades, not new bets
                if x.lastTradeDate.tz_convert("America/New_York").date().isoformat() == traded:
                    U.append([sym, k, e, x.strike, round(x.lastPrice, 2), int(x.volume), int(x.openInterest), round(x.impliedVolatility * 100, 1) or None, round(x.lastPrice * x.volume * 100)])
        if r["mv"] is None and px and (date.fromisoformat(e) - datetime.now(ZoneInfo("America/New_York")).date()).days >= 5:
            K = sorted(set(C.strike) & set(P.strike), key=lambda k: abs(k - px))
            if K:
                c, p = C[C.strike == K[0]].iloc[0], P[P.strike == K[0]].iloc[0]
                mid = lambda x: (x.bid + x.ask) / 2 if x.bid > 0 and x.ask > 0 else x.lastPrice
                iv = [v * 100 for v in (c.impliedVolatility, p.impliedVolatility) if v > .01]
                r.update(mv=round((mid(c) + mid(p)) / px * 100, 2), md=e, iv=round(sum(iv) / len(iv), 1) if iv else None)
    r["p"] = px
    return r, U, traded


def run(docs, rows, force=False):
    """rows = [(symbol, dollar volume)] of the stocks the bot follows."""
    p, now = docs / "options.json", datetime.now(ZoneInfo("America/New_York"))
    try:
        J = json.loads(p.read_text())
    except Exception:
        J = {}
    sess = json.loads((docs / "scan" / "A.json").read_text())["sess"] if (docs / "scan" / "A.json").exists() else None
    open_ = now.weekday() < 5 and 4 <= now.hour < 17   # the day's volume isn't final yet
    if not force and (open_ or not sess or J.get("day") == sess or time.time() - J.get("tried", 0) < 3 * 3600):
        print(f"  options: {'waiting for the close' if open_ else 'up to date'} ({J.get('day')})"); return
    L = ETFS + [s for s, _ in sorted(rows, key=lambda x: -(x[1] or 0)) if s not in ETFS][:N - len(ETFS)]
    S, U, fail, days = [], [], 0, []
    def safe(s):
        try:
            return _one(s)
        except Exception as e:
            return str(e)[:80]
    with ThreadPoolExecutor(3) as ex:
        for s, r in zip(L, ex.map(safe, L)):
            if isinstance(r, tuple):
                S.append(r[0]); U += r[1]; days.append(r[2])
            else:
                fail += 1
    if len(S) < len(L) * .6:
        J["tried"] = int(time.time()); p.write_text(json.dumps(J)); print(f"  options: only {len(S)} of {len(L)} answered, keeping {J.get('day')}"); return
    U = sorted(U, key=lambda x: -x[8])[:80]
    tot = lambda k: sum(r[k] for r in S)
    p.write_text(json.dumps({"day": sess, "traded": max(d for d in days if d), "tried": int(time.time()), "at": datetime.now(timezone.utc).isoformat(timespec="minutes"), "exp": EXP, "rows": S, "u": U,
                             "pcv": round(tot("pv") / max(tot("cv"), 1), 2), "pco": round(tot("po") / max(tot("co"), 1), 2)}, separators=(",", ":")))
    print(f"  options: {len(S)} symbols, {fail} failed, {len(U)} contracts above open interest")
