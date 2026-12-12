"""Measures how a normal day's volume builds up by half hour (for the scanner's relative volume). Prints bot/scan.py's VOL_CURVE.
5-minute candles, last 30 days, 80 stocks of mixed size, share of the full day's reported volume."""
import sys
import numpy as np
import yfinance as yf
S = "AAPL MSFT NVDA AMZN META TSLA AMD JPM BAC XOM CVX WMT KO PFE JNJ UNH HD DIS NFLX INTC CSCO ORCL CRM QCOM MU PLTR SOFI F GM T VZ C WFC GS UBER ABNB SNAP RIVN LCID GME AMC HOOD COIN MARA RIOT DKNG ROKU PINS ETSY CROX ANF URBN DDS FIVE WING CAVA SHAK TXRH BLDR POOL SAIA XPO RRC AR MTDR CELH ELF ONON IONQ RKLB ASTS UPST AFRM LMND OPEN CVNA CHWY BROS DUOL APP SMCI".split()
df = yf.download(S, period="1mo", interval="5m", group_by="ticker", progress=False, prepost=False, threads=8)
dd = yf.download(S, period="1mo", interval="1d", group_by="ticker", progress=False, threads=8)
rows = []
for s in S:
    try:
        v, full = df[s]["Volume"].dropna(), dd[s]["Volume"].dropna()
    except KeyError:
        continue
    v.index = v.index.tz_convert("America/New_York")
    for d, g in v.groupby(v.index.date):
        tot = next((x for t, x in full.items() if t.date() == d), None)
        if len(g) < 77 or not tot:
            continue
        m = g.index.hour * 60 + g.index.minute - 570
        rows.append([g[m < k * 30].sum() / tot for k in range(14)])
c = np.median(np.array(rows), axis=0)
print(len(rows), "stock-days", file=sys.stderr)
print([round(float(x), 3) for x in c])
