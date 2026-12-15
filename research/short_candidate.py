"""Account-level check of the best short setup from short_regime.py: short after 3 green hours while the coin is below its 7-day average, only while the
equal-weight alt index is down over the last 30 days (known the day before); take 5%, stop 8%, out after 7 days; 0.15% + funding.
Each trade risks a fixed slice of the account (no compounding). Reports months, worst stretch, open positions, and the same without the market filter.
    python research/short_candidate.py <npz folder> <label>  -> research/short_candidate_<label>.txt"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import short_regime as S

if __name__ == "__main__":
    folder, label = Path(sys.argv[1]), sys.argv[2]; files = sorted(folder.glob("*.npz"))
    with ProcessPoolExecutor(10) as ex:
        X = pd.concat([x for x in ex.map(S.trades, files) if x is not None], ignore_index=True)
        D = pd.concat([x for x in ex.map(S.daily, files) if x is not None], axis=1).sort_index()
    R = S.regimes(D); X["day"] = pd.to_datetime(X.t, unit="ms").dt.normalize(); X = X.join(R, on="day"); X = X[X.day >= R.dropna().index[0]]
    L = [f"{label}: {X.coin.nunique()} coins, {X.day.min().date()} to {X.day.max().date()}"]
    for name, sel in (("with filter (alt index down 30 days)", (X.kind == "3 green, below 7-day avg") & (X["alt index down over 30 days"] == True)),
                      ("no filter", X.kind == "3 green, below 7-day avg"), ("random shorts, no filter (reference)", X.kind == "random")):
        T = X[sel]; r = T["5/8"]
        m = r.groupby(T.day.dt.to_period("M")).agg(["sum", "size"])          # each trade = 1 unit of size
        cum = m["sum"].cumsum(); dd = (cum - cum.cummax()).min()
        opened = T.groupby("day").size()
        L += [f"\n{name}: {len(T):,} trades, won {(r > 0).mean() * 100:.0f}%, average {r.mean() * 100:+.3f}% per trade, worst trade {r.min() * 100:.1f}%",
              f"  monthly result in 'trade units' (sum of % per trade): months up {(m['sum'] > 0).sum()} of {len(m)}, best {m['sum'].max() * 100:+.0f}, worst {m['sum'].min() * 100:+.0f}, deepest fall {dd * 100:.0f}",
              f"  t (months) {m['sum'].mean() / m['sum'].std() * len(m) ** .5:+.2f} | trades opened per day: median {opened.median():.0f}, 95th pct {opened.quantile(.95):.0f}, max {opened.max()}",
              "  by year (sum of % per trade): " + "  ".join(f"{y}: {g['sum'].sum() * 100:+.0f} ({g['size'].sum()} trades)" for y, g in m.groupby(m.index.year)),
              "  example: risking 2% of the account per trade (position = 2% / 8% stop = 25% of the account, at most 4 open) is NOT modeled; see the note in RESULTS_CRYPTO.md."]
        L.append("  months: " + " ".join(f"{p.strftime('%y-%m')}:{v * 100:+.0f}" for p, v in m["sum"].items()))
    Path(__file__).with_name(f"short_candidate_{label}.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))
