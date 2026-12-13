"""World markets page: indexes, currencies and commodities with returns over many periods, trend and risk -> docs/world.json.
The page (docs/world.js) puts the live price on top: return = live price / the reference close stored here.
  rows: {g: index|fx|com, s, n, r region, cc, cty, cur, about, tr (index includes dividends), etf, tz, hrs, p last, d date, ref {d1,d5,m1,m3,m6,ytd,y1,y3,y5: close}, rd {same: date},
         ur (the same closes in U.S. dollars), up (last in dollars), hi, lo, v20, v1, rsi, ma50, ma200, dd, sd, cor, k: column in hist}
  hist: {d: [dates: weekly for 5 years, then daily for the last year], c: {symbol: [closes]}, u: {symbol: [closes in dollars]}}"""
import json
import time
from datetime import date, timedelta

import yfinance as yf

from . import quotes

# symbol, name, country code, country, currency, what it is, dividends included?, a U.S.-listed fund for that market, time zone, trading hours
I = {
    "World": [("ACWI", "World stocks (ACWI fund)", "", "48 countries", "USD", "Fund of about 2,500 large and mid-size companies, in U.S. dollars", 0, "ACWI", "America/New_York", "9:30-16:00"),
              ("EFA", "Developed, ex U.S. (EFA fund)", "", "21 countries", "USD", "Fund of large companies in 21 developed markets outside North America, in U.S. dollars", 0, "EFA", "America/New_York", "9:30-16:00"),
              ("EEM", "Emerging markets (EEM fund)", "", "24 countries", "USD", "Fund of large companies in about 24 emerging markets, in U.S. dollars", 0, "EEM", "America/New_York", "9:30-16:00")],
    "Americas": [("^GSPC", "S&P 500", "US", "United States", "USD", "About 500 of the largest U.S. companies, weighted by market value", 0, "SPY", "America/New_York", "9:30-16:00"),
                 ("^DJI", "Dow Jones", "US", "United States", "USD", "30 large U.S. companies, weighted by share price", 0, "DIA", "America/New_York", "9:30-16:00"),
                 ("^IXIC", "Nasdaq Composite", "US", "United States", "USD", "Nearly every stock listed on Nasdaq", 0, "ONEQ", "America/New_York", "9:30-16:00"),
                 ("^NDX", "Nasdaq-100", "US", "United States", "USD", "The 100 largest non-financial companies on Nasdaq", 0, "QQQ", "America/New_York", "9:30-16:00"),
                 ("^RUT", "Russell 2000", "US", "United States", "USD", "About 2,000 smaller U.S. companies", 0, "IWM", "America/New_York", "9:30-16:00"),
                 ("^GSPTSE", "S&P/TSX Composite", "CA", "Canada", "CAD", "The largest companies in Toronto, heavy in banks, energy and mining", 0, "EWC", "America/Toronto", "9:30-16:00"),
                 ("^BVSP", "Bovespa", "BR", "Brazil", "BRL", "The most traded stocks in São Paulo", 1, "EWZ", "America/Sao_Paulo", "10:00-17:00"),
                 ("^MXX", "S&P/BMV IPC", "MX", "Mexico", "MXN", "35 of the largest stocks in Mexico City", 0, "EWW", "America/Mexico_City", "8:30-15:00")],
    "Europe": [("^STOXX50E", "Euro Stoxx 50", "EU", "Eurozone", "EUR", "50 of the largest companies in the euro area", 0, "FEZ", "Europe/Paris", "9:00-17:30"),
               ("^STOXX", "Stoxx Europe 600", "EU", "Europe", "EUR", "600 companies of all sizes in 17 European countries", 0, "VGK", "Europe/Paris", "9:00-17:30"),
               ("^FTSE", "FTSE 100", "GB", "United Kingdom", "GBP", "The 100 largest companies in London", 0, "EWU", "Europe/London", "8:00-16:30"),
               ("^GDAXI", "DAX", "DE", "Germany", "EUR", "The 40 largest companies in Frankfurt", 1, "EWG", "Europe/Berlin", "9:00-17:30"),
               ("^FCHI", "CAC 40", "FR", "France", "EUR", "40 of the largest companies in Paris", 0, "EWQ", "Europe/Paris", "9:00-17:30"),
               ("FTSEMIB.MI", "FTSE MIB", "IT", "Italy", "EUR", "40 of the largest companies in Milan, heavy in banks", 0, "EWI", "Europe/Rome", "9:00-17:30"),
               ("^IBEX", "IBEX 35", "ES", "Spain", "EUR", "The 35 most traded stocks in Spain", 0, "EWP", "Europe/Madrid", "9:00-17:30"),
               ("^SSMI", "SMI", "CH", "Switzerland", "CHF", "The 20 largest companies in Switzerland", 0, "EWL", "Europe/Zurich", "9:00-17:30"),
               ("^AEX", "AEX", "NL", "Netherlands", "EUR", "The most traded stocks in Amsterdam", 0, "EWN", "Europe/Amsterdam", "9:00-17:30"),
               ("^BFX", "BEL 20", "BE", "Belgium", "EUR", "The 20 largest companies in Brussels", 0, "EWK", "Europe/Brussels", "9:00-17:30"),
               ("^OMX", "OMX Stockholm 30", "SE", "Sweden", "SEK", "The 30 most traded stocks in Stockholm", 0, "EWD", "Europe/Stockholm", "9:00-17:30"),
               ("^OMXC25", "OMX Copenhagen 25", "DK", "Denmark", "DKK", "25 of the largest companies in Copenhagen", 0, "EDEN", "Europe/Copenhagen", "9:00-17:00"),
               ("OBX.OL", "OBX", "NO", "Norway", "NOK", "The 25 most traded stocks in Oslo", 1, "ENOR", "Europe/Oslo", "9:00-16:20"),
               ("^ATX", "ATX", "AT", "Austria", "EUR", "The 20 largest companies in Vienna", 0, "EWO", "Europe/Vienna", "9:00-17:30"),
               ("PSI20.LS", "PSI", "PT", "Portugal", "EUR", "The largest companies in Lisbon", 0, "", "Europe/Lisbon", "8:00-16:30")],
    "Asia-Pacific": [("^N225", "Nikkei 225", "JP", "Japan", "JPY", "225 large companies in Tokyo, weighted by share price", 0, "EWJ", "Asia/Tokyo", "9:00-15:30"),
                     ("^HSI", "Hang Seng", "HK", "Hong Kong", "HKD", "The largest companies listed in Hong Kong, many from mainland China", 0, "EWH", "Asia/Hong_Kong", "9:30-16:00"),
                     ("000001.SS", "Shanghai Composite", "CN", "China", "CNY", "All stocks listed in Shanghai", 0, "ASHR", "Asia/Shanghai", "9:30-15:00"),
                     ("399001.SZ", "Shenzhen Component", "CN", "China", "CNY", "500 large stocks in Shenzhen, with more technology than Shanghai", 0, "ASHR", "Asia/Shanghai", "9:30-15:00"),
                     ("^KS11", "KOSPI", "KR", "South Korea", "KRW", "All stocks on Korea's main market, led by chipmakers", 0, "EWY", "Asia/Seoul", "9:00-15:30"),
                     ("^TWII", "Taiwan Weighted", "TW", "Taiwan", "TWD", "All stocks on the Taiwan exchange, led by TSMC", 0, "EWT", "Asia/Taipei", "9:00-13:30"),
                     ("^BSESN", "Sensex", "IN", "India", "INR", "30 large companies in Mumbai", 0, "INDA", "Asia/Kolkata", "9:15-15:30"),
                     ("^NSEI", "Nifty 50", "IN", "India", "INR", "50 large companies on India's National Stock Exchange", 0, "INDY", "Asia/Kolkata", "9:15-15:30"),
                     ("^AXJO", "S&P/ASX 200", "AU", "Australia", "AUD", "The 200 largest companies in Australia, heavy in banks and mining", 0, "EWA", "Australia/Sydney", "10:00-16:00"),
                     ("^NZ50", "S&P/NZX 50", "NZ", "New Zealand", "NZD", "The 50 largest companies in New Zealand", 1, "ENZL", "Pacific/Auckland", "10:00-16:45"),
                     ("^STI", "Straits Times", "SG", "Singapore", "SGD", "The 30 largest companies in Singapore", 0, "EWS", "Asia/Singapore", "9:00-17:00"),
                     ("^JKSE", "IDX Composite", "ID", "Indonesia", "IDR", "All stocks listed in Jakarta", 0, "EIDO", "Asia/Jakarta", "9:00-16:00"),
                     ("^KLSE", "FTSE Bursa Malaysia KLCI", "MY", "Malaysia", "MYR", "The 30 largest companies in Malaysia", 0, "EWM", "Asia/Kuala_Lumpur", "9:00-17:00")],
    "Middle East and Africa": [("XU100.IS", "BIST 100", "TR", "Turkey", "TRY", "100 large stocks in Istanbul. High inflation lifts it: compare in U.S. dollars", 0, "TUR", "Europe/Istanbul", "10:00-18:00"),
                               ("^TA125.TA", "TA-125", "IL", "Israel", "ILS", "The 125 largest companies in Tel Aviv", 0, "EIS", "Asia/Jerusalem", "10:00-17:15"),
                               ("^J203.JO", "FTSE/JSE All Share", "ZA", "South Africa", "ZAR", "Nearly the whole Johannesburg market, heavy in mining", 0, "EZA", "Africa/Johannesburg", "9:00-17:00")],
}
FX = {"Against the U.S. dollar": [("DX-Y.NYB", "U.S. Dollar Index", "DXY", "The dollar against six currencies, mostly the euro"), ("EURUSD=X", "Euro", "EUR/USD", "Dollars per euro"), ("GBPUSD=X", "British pound", "GBP/USD", "Dollars per pound"),
                                  ("AUDUSD=X", "Australian dollar", "AUD/USD", "U.S. dollars per Australian dollar"), ("JPY=X", "Japanese yen", "USD/JPY", "Yen per dollar: up means a weaker yen"), ("CNY=X", "Chinese yuan", "USD/CNY", "Yuan per dollar: up means a weaker yuan"),
                                  ("CAD=X", "Canadian dollar", "USD/CAD", "Canadian dollars per U.S. dollar: up means a weaker Canadian dollar"), ("CHF=X", "Swiss franc", "USD/CHF", "Francs per dollar: up means a weaker franc"),
                                  ("MXN=X", "Mexican peso", "USD/MXN", "Pesos per dollar: up means a weaker peso"), ("BRL=X", "Brazilian real", "USD/BRL", "Reais per dollar: up means a weaker real"),
                                  ("INR=X", "Indian rupee", "USD/INR", "Rupees per dollar: up means a weaker rupee"), ("KRW=X", "South Korean won", "USD/KRW", "Won per dollar: up means a weaker won")]}
COM = {"Metals": [("GC=F", "Gold", "", "Dollars per ounce"), ("SI=F", "Silver", "", "Dollars per ounce"), ("PL=F", "Platinum", "", "Dollars per ounce"), ("HG=F", "Copper", "", "Dollars per pound")],
       "Energy": [("CL=F", "Crude oil, WTI", "", "Dollars per barrel"), ("BZ=F", "Crude oil, Brent", "", "Dollars per barrel"), ("NG=F", "Natural gas", "", "Dollars per million BTU")],
       "Crops": [("ZC=F", "Corn", "", "Cents per bushel"), ("ZW=F", "Wheat", "", "Cents per bushel"), ("ZS=F", "Soybeans", "", "Cents per bushel"), ("KC=F", "Coffee", "", "Cents per pound")]}
PER = {"CAD": "CAD=X", "BRL": "BRL=X", "MXN": "MXN=X", "CHF": "CHF=X", "SEK": "SEK=X", "DKK": "DKK=X", "NOK": "NOK=X", "JPY": "JPY=X", "HKD": "HKD=X", "CNY": "CNY=X", "KRW": "KRW=X", "TWD": "TWD=X", "INR": "INR=X", "NZD": "NZD=X",
       "SGD": "SGD=X", "IDR": "IDR=X", "MYR": "MYR=X", "TRY": "TRY=X", "ILS": "ILS=X", "ZAR": "ZAR=X"}   # units per dollar
DOL = {"EUR": "EURUSD=X", "GBP": "GBPUSD=X", "AUD": "AUDUSD=X"}                                          # dollars per unit


def _clean(c, lim):
    """Drop single bad prints (a Johannesburg close 100 times too large, currency spikes that vanish the next day)."""
    c = c[c > 0].dropna(); c = c[~c.index.duplicated(keep="last")]
    if len(c) < 10:
        return c
    m = c.rolling(5, center=True, min_periods=3).median()
    return c[(c / m - 1).abs() < lim]


def _stats(c, today):
    """Reference closes and risk figures from one series of daily closes (index = datetime, no time zone)."""
    import numpy as np
    import pandas as pd
    L = c.index[-1]; R, D = {}, {}
    def put(k, s):
        if len(s):
            R[k], D[k] = float(s.iloc[-1]), s.index[-1].strftime("%Y-%m-%d")
    put("d1", c.iloc[:-1]); put("d5", c.iloc[:-5])
    for k, off in (("m1", pd.DateOffset(months=1)), ("m3", pd.DateOffset(months=3)), ("m6", pd.DateOffset(months=6)), ("y1", pd.DateOffset(years=1)), ("y3", pd.DateOffset(years=3)), ("y5", pd.DateOffset(years=5))):
        s = c[:L - off]
        if len(s) and (L - off - s.index[-1]).days < 15:
            put(k, s)
    put("ytd", c[:f"{L.year - 1}-12-31"])
    y = c[L - pd.DateOffset(years=1):]; r = np.log(c).diff().dropna(); g = c.diff(); up, dn = g.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean(), (-g.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    return {"ref": R, "rd": D, "hi": float(y.max()), "lo": float(y.min()), "v20": round(float(r[-20:].std() * 252 ** .5 * 100), 1), "v1": round(float(r[-252:].std() * 252 ** .5 * 100), 1), "sd": round(float(r[-61:-1].std() * 100), 3),
            "rsi": round(100 - 100 / (1 + float(up.iloc[-1]) / max(float(dn.iloc[-1]), 1e-9))), "ma50": float(c[-50:].mean()), "ma200": float(c[-200:].mean()) if len(c) >= 200 else None, "dd": round(float((y / y.cummax() - 1).min() * 100), 1)}


def run(docs, max_age=50 * 60):
    import pandas as pd
    p = docs / "world.json"
    try:
        old = json.loads(p.read_text())
        if time.time() - old["ts"] < max_age:
            return print("  world markets: up to date")
    except Exception:
        pass
    rows = [dict(zip(("s", "n", "cc", "cty", "cur", "about", "tr", "etf", "tz", "hrs"), x), g="index", r=r) for r, L in I.items() for x in L]
    rows += [dict(zip(("s", "n", "cc", "about"), x), g=g, r=r) for g, G in (("fx", FX), ("com", COM)) for r, L in G.items() for x in L]
    syms = list(dict.fromkeys([r["s"] for r in rows] + list(PER.values()) + list(DOL.values())))
    df = yf.download(syms, period="6y", interval="1d", auto_adjust=False, progress=False, threads=8)["Close"]
    df.index = pd.to_datetime([d.strftime("%Y-%m-%d") for d in df.index])
    S, Q = {}, quotes.get([r["s"] for r in rows])
    for s in syms:
        if s not in df:
            continue
        c = S[s] = _clean(df[s], .5 if s == "NG=F" else .12 if s.endswith("=X") else .25)
        q = Q.get(s)   # Yahoo's history sometimes lacks the session before the newest one: take that close from the quote
        if q and q.get("prev") and len(c) > 2 and not s.endswith(("=X", "=F")) and abs(q["price"] / c.iloc[-1] - 1) < .002 and abs(q["prev"] / c.iloc[-2] - 1) > .0003:
            gap = [d for d in pd.bdate_range(c.index[-2], c.index[-1]) if c.index[-2] < d < c.index[-1]]
            if gap and abs(q["prev"] / c.iloc[-2] - 1) < .2:
                c.loc[gap[-1]] = q["prev"]; S[s] = c.sort_index(); print(f"  world: {s} history lacked {gap[-1]:%Y-%m-%d}, filled from the quote")
            elif q["prev"] != q["price"] and s != "DX-Y.NYB" and abs(q["prev"] / c.iloc[-2] - 1) < .05:
                print(f"  world: {s} previous close {c.iloc[-2]:.2f} in the history, {q['prev']:.2f} in the quote (used)"); c.iloc[-2] = q["prev"]
    today = date.today(); days = pd.bdate_range(today - timedelta(days=366), today); wk = pd.bdate_range(today - timedelta(days=5 * 365 + 10), days[0] - timedelta(days=1), freq="W-FRI"); cal = wk.append(days)
    num = lambda v: None if v is None or pd.isna(v) else float(f"{v:.6g}") if abs(v) < 1e5 else round(v, 1)
    spx = S["^GSPC"].resample("W-FRI").last().pct_change(fill_method=None); out, H, U = [], {}, {}
    for r in rows:
        c = S.get(r["s"])
        if c is None or len(c) < 300 or (today - c.index[-1].date()).days > 12:
            print("  world: no usable history for", r["s"]); continue
        st = _stats(c, today); r.update({k: ({a: num(b) for a, b in v.items()} if k == "ref" else num(v) if k in ("hi", "lo", "ma50", "ma200") else v) for k, v in st.items()}, p=num(float(c.iloc[-1])), d=c.index[-1].strftime("%Y-%m-%d"))
        at = lambda s: [num(v) for v in s.reindex(s.index.union(cal)).ffill(limit=12).reindex(cal)]
        H[r["s"]] = at(c)
        w = pd.concat([c.resample("W-FRI").last().pct_change(fill_method=None), spx], axis=1).dropna()[-104:]
        r["cor"] = round(float(w.iloc[:, 0].corr(w.iloc[:, 1])), 2) if len(w) > 60 and r["s"] != "^GSPC" else None
        cur = r.get("cur")
        if cur and cur != "USD":
            f = S.get(PER.get(cur) or DOL.get(cur))
            if f is not None and len(f) > 300:
                f = f.reindex(f.index.union(c.index)).ffill(); u = (c / f if cur in PER else c * f).dropna(); u = u.reindex(c.index).dropna()
                r["up"], r["ur"], U[r["s"]] = num(float(u.iloc[-1])), {k: num(float(u[d])) for k, d in st["rd"].items() if pd.Timestamp(d) in u.index}, at(u)
        out.append(r)
    if sum(r["g"] == "index" for r in out) < 20:
        return print("  world markets: too little data, keeping the last file")
    p.write_text(json.dumps({"ts": int(time.time()), "rows": out, "hist": {"d": [d.strftime("%Y-%m-%d") for d in cal], "c": H, "u": U}}, separators=(",", ":"), ensure_ascii=False))
    print(f"  world markets: {len(out)} rows, {p.stat().st_size // 1024} KB")
