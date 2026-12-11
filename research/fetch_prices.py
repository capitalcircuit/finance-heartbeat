"""Downloads daily prices for the current S&P 500 + SPY into a local pickle (research only, not used by the bot)."""
import json, pickle, sys
from pathlib import Path
import yfinance as yf
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bot import screener

out = Path(sys.argv[1])
cfg = json.loads((Path(__file__).resolve().parent.parent / "config.json").read_text())
info = {k: v for k, v in screener.universe(cfg).items() if v["sector"] != "Watchlist"}
syms = sorted(info) + ["SPY"]
frames = {}
for i in range(0, len(syms), 100):
    chunk = syms[i:i + 100]
    df = yf.download(chunk, start=sys.argv[2] if len(sys.argv) > 2 else None, period=None if len(sys.argv) > 2 else "7y", interval="1d", group_by="ticker", progress=False, auto_adjust=True, threads=True)
    for s in chunk:
        try:
            d = df[s][["Open", "High", "Low", "Close", "Volume"]].dropna()
            if len(d) > 300:
                frames[s] = d
        except KeyError:
            pass
    print(f"{min(i + 100, len(syms))}/{len(syms)} -> {len(frames)} ok", flush=True)
pickle.dump({"prices": frames, "info": info}, open(out, "wb"))
