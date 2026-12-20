# Data for backtests: what each strategy needs, where to get it, what we already have (2026-12-19)

Rule of thumb: test with the finest data the strategy's EXITS depend on. Daily strategies: daily bars. Stops/targets within a day: hourly
or 1-minute bars. Limit orders, market making, scalping: trades (ticks) or order book. Always include delisted coins/stocks (survivorship)
and the real costs (fees, slippage, funding).

## Already on this PC (not in the repo: data folders are gitignored or outside it)
| Data | Where | Span | Fetch script |
|---|---|---|---|
| Binance perps hourly OHLC + quote volume + funding, 904-919 coins incl. delisted | ~/pump-fade/data/binance/*.npz | Dec 2023 - Nov 2026 | research/fetch_big_candle.py (pattern) |
| Binance perps, 40 large coins, daily / hourly / 5-min (8 coins) | research/bn_data, bn_data_1h, bn_data_5m | 2020 - 2026 | bn_fetch.py, bn_fetch_1h.py, bn_fetch_5m.py |
| Open interest, top-trader + all-account long/short ratios, taker ratio (daily summaries of 5-min snapshots), taker buy volume, trades/hour, perp premium (basis) | ~/research-data/bn_flow/*.npz | universe days, Dec 2023 - Nov 2026 | bn_fetch_flow.py |
| Tick trades as 1-second bars (o/h/l/c, taker buy/sell volume, count) | ~/research-data/bn_ticks/ | on demand | bn_fetch_ticks.py |
| Hyperliquid daily candles (all markets incl. delisted), hourly (last ~5000 h), hourly funding (top 30) | research/hl_data, hl_data_1h | 2023 - Dec 2026 | hl_fetch.py, hl_fetch_1h.py |
| Hyperliquid stock/commodity perps (HIP-3 xyz): hourly candles + funding + premium | research/xyz_data | candles May 2026 -, funding Jan 2026 - | xyz_fetch.py (merges older candles by hand: API keeps only 5000 h) |
| Hyperliquid leaderboard + top accounts (portfolio, fills, positions) | ~/research-data/hl_whales | Dec 2026 snapshot | hl_whales.py |
| S&P 500 daily prices (Yahoo, research only) | ~/research-data/prices.pkl | 10+ years | fetch_prices.py |
| SEC Form 3/4/5 bulk | ~/research-data/form345 | 2012 - 2026 | backfill_insiders.py |
| House + Senate trades, 13F, contracts, earnings history | data/*.json, live branch | 2 years+ | the bot |

## Free sources not used yet, by strategy
| Strategy idea | Data needed | Free source | Notes |
|---|---|---|---|
| Limit-order / maker execution, scalping, queue effects | trades (ticks) | data.binance.vision `futures/um/monthly/aggTrades` (and `trades`) | SOL ~115 MB/month zipped, alts 10-20 MB. bn_fetch_ticks.py turns them into 1-second bars. Fill rule: price must trade THROUGH the limit. |
| Slippage / depth, order-book imbalance | depth snapshots | data.binance.vision `futures/um/daily/bookDepth` (depth at +-1..5% from mid), `bookTicker` (best bid/ask) | bookDepth ~0.4 MB/day per coin |
| Same on Hyperliquid itself | hourly L2 book snapshots, every fill on the chain | AWS S3 `hyperliquid-archive` (market_data/<date>/<hour>/l2Book/<COIN>.lz4) and `hl-mainnet-node-data` (node_fills_by_block) | REQUESTER PAYS: needs an AWS account; transfer is billed to you (cents per GB). Owner decision. Uploaded ~monthly, gaps possible. |
| Liquidation cascades | liquidations | Hyperliquid fills from node data (liquidation flag); Binance stopped publishing liquidation snapshots | via the S3 node data above |
| Options / volatility selling | option chains, implied vol | Tardis.dev: first day of every month free without a key (Deribit from 2019, incl. options); Deribit public API (current + recent); data.binance.vision `option/daily/BVOLIndex`, `EOHSummary` | full history is paid (Tardis) |
| Market-neutral spreads (long/short coins) | what we have | ~/pump-fade/data/binance | owner trades short only: not tested yet |
| Cross-exchange (Bybit, OKX) funding/price | candles + funding | Bybit public data (public.bybit.com), OKX historical-data page | US access to those exchanges is restricted |
| Macro filters | rates, CPI, jobs | FRED CSV downloads, Treasury.gov, BLS | free, no key for CSV |
| Stocks, survivorship-free | delisted stocks' prices | none truly free; Stooq/Yahoo only have survivors | paid: Norgate, CRSP (academic), Databento, Polygon |
| Stocks intraday | minute bars, quotes | Yahoo 1-minute only 7-30 days back | paid: Polygon, Databento, Alpaca (free tier for its own customers) |

## Paid, when free data runs out
Tardis.dev (crypto ticks/books/options, all major venues), Kaiko / Amberdata / CoinAPI (institutional crypto), Databento / Polygon (stocks, options, futures),
Norgate (survivorship-free stock lists). Check each one's licence before showing anything on capitalcircuit.org (research use and publishing differ).

## Checks before trusting a new data set
1. Rebuild hourly candles from it and compare with ~/pump-fade/data/binance (bn_fetch_ticks.py output matched WIFUSDT Nov 2026 exactly).
2. Look for gaps (missing hours/days) and timestamps in micro- vs milliseconds (Binance switched some files to microseconds).
3. Delisted symbols present? A backtest on today's survivors overstates every long strategy and understates shorts' losses.
| Binance perps 1-minute klines (o/h/l/c, quote vol, taker buy quote vol), ~83 coins that were top-40 by volume in 2025-26 | ~/research-data/bn_1m/*.npz | Jan 2025 - Oct 2026 | bn_fetch_1m.py |
| US stocks/ETFs hourly (23 names incl. NVDA, TSLA, COIN, MSTR, IBIT, QQQ, SMH, GLD, TLT, UUP), Yahoo, research only | ~/research-data/stocks_1h.pkl | Jan 2024 - Dec 2026 | inline yfinance (see leadlag.py docstring) |
