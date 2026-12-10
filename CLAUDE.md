# Finance Heartbeat: project notes for Claude

Read this first. It replaces the original chat (which isn't stored in the repo, because it contained secrets).
Owner: GitHub user `capitalcircuit`. Site domain: **capitalcircuit.org** (registered 2026-12-10).

## Auto-save rule (do this every session)
Before ending a session where anything changed, update **Status**, **Next steps** and **Decision log** below,
then commit and push (`git add CLAUDE.md && git commit -m "notes: ..." && git push`). Use absolute dates.
Never write tokens, passwords, emails or other secrets into this file or anywhere in the repo, because the repo is PUBLIC.

## What it is
A free market bot. GitHub Actions runs it on a schedule. It writes `docs/index.html` (a dark dashboard served by
GitHub Pages at capitalcircuit.org), plus `reports/latest.md`, `reports/YYYY/MM/DD/HHMM-ET.md` and `data/*.json`.
- **Screener:** S&P 500 + watchlist (gainers, losers, 5D, 1M momentum, near 52w high, unusual volume, sectors, breadth)
- **Insider trades:** SEC EDGAR Form 4 open-market buys and sells, a 30-day "huge buys" list, cluster buys (2+ insiders in 14 days)
- **Congress trades:** U.S. House Clerk PTR PDFs, parsed with pypdf
- **Market:** indices, VIX, 10Y, DXY, gold, oil, BTC via yfinance; headlines from MarketWatch, CNBC and Seeking Alpha RSS
- **AI brief:** `huihui_ai/gpt-oss-abliterated:20b` (fallback `qwen3-abliterated:14b`) via Ollama inside the Actions runner (free, no limits).
  `signals.py` computes FACTS first (regime, insider scores 0-12, per-ticker Yahoo news for movers, Congress multi-member buys,
  crypto). The model writes from FACTS, then a second review pass fact-checks the draft. The model name is never shown on the site.
- **Crypto tab:** `crypto.py` (CoinGecko public API, alternative.me Fear & Greed, crypto RSS). Dashboard has Stocks / Crypto tabs (`#crypto`). Optional
  `VENICE_API_KEY` secret switches the brief to Venice AI.
- **Alerts:** comments on the "📈 Finance Heartbeat alerts" issue, plus optional Discord/Telegram secrets

## Layout
`bot/main.py` orchestrates. Modules: `market.py`, `screener.py`, `insiders.py`, `congress.py`, `news.py`, `llm.py`,
`report.py`, `notify.py`, `dashboard.py` + `dashboard_template.html` (data is embedded as JSON; the page is rendered by vanilla JS).
`config.json` holds the watchlist, thresholds, feeds, model and site_url. Workflow: `.github/workflows/heartbeat.yml`
(runs hourly at :40 during market hours, a daily wrap at 23:15 UTC, on push to bot/config changes, and on manual dispatch).
`setup-local.sh` sets up a local run with the 4B model + cron. Local runs don't push.
Run locally: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python -m bot --no-llm`

## Status (2026-12-10)
- First GitHub Actions run succeeded with the 14B model. The brief, screener (503 stocks), insiders and Congress (221 trades) all work.
- **Site LIVE at https://capitalcircuit.org** (2026-12-10). Pages serves main:/docs, DNS points at GitHub's IPs, and HTTPS works on the bare domain.
  www.capitalcircuit.org was still waiting for its certificate at launch. http→https redirect confirmed (301).
- Work PC (WSL): Ollama install failed on missing zstd (now fixed in setup-local.sh). Local scheduling isn't finished.
  The owner plans to continue from their home PC.
- Separate repo `capitalcircuit/wsl-dotfiles` (private) holds the WSL/bash setup and desktop shortcut.

## Next steps
1. Owner: tick "Enforce HTTPS" in Settings → Pages once it's available, then confirm www.capitalcircuit.org works.
2. (done 2026-12-10) Pages + DNS.
3. Make the dashboard an installable PWA (manifest + service worker + icons).
4. Monetization plan: free dashboard plus a paid instant-alerts tier (Discord/Telegram via Whop/Patreon), a daily email
   newsletter (Beehiiv), and broker affiliate links.
5. Before charging money: replace Yahoo/yfinance (its terms bar commercial use) with a source licensed for commercial
   use, and get advice on the Congress data (5 U.S.C. §13107 restricts commercial use of the disclosures; news/media use is the norm).

## Decision log
- 2026-12-10: Free, no-limit LLM = an abliterated open model run via Ollama in GitHub Actions. Public repo = unlimited minutes.
  Hosted free tiers are rate-limited; the owner rejected them.
- 2026-12-10: Senate eFD is excluded: it requires accepting a terms-of-use agreement, which the owner must decide on.
  The unofficial third-party congress-trade APIs aren't used; only official government sources are.
- 2026-12-10: SEC requests use the generic User-Agent `FinanceHeartbeat/1.0` (override with the `SEC_USER_AGENT` repo variable).
- 2026-12-10: Work PC has 7 GB RAM and no GPU, so local runs use the 4B model. Prefer the home PC or GitHub for real use.
- 2026-12-10: Hosting decided: the bot stays on GitHub Actions (~9 min/run with the 14B model) and the site on GitHub Pages.
  Cloudflare Workers was rejected (10 ms CPU limit on the free plan; Workers AI is rate-limited). Oracle Always Free is deferred
  until real-time paid alerts or subscriber accounts need an always-on server.
- 2026-12-10: AI brief must quote real dollar amounts; "heavy/large" only for ≥$1M (insiders) or ≥$250K (Congress).
  Congress trades older than 90 days (config `congress_max_age_days`) are hidden, because late filers made the table look stale.
- 2026-12-10: Owner said the AI info was "dumb" and didn't want the model name shown. Fix: code-computed signals plus a
  2-pass brief; upgraded to gpt-oss-20b (MoE, ~3.6B active, so it's faster and sharper on CPU). 14 GB is over the cache limit,
  so it's downloaded each run after freeing runner disk space. Added the crypto tab.
- 2026-12-10: Branded the site "Capital Circuit". Logo = a circuit-trace "C" with a green heartbeat arrow breaking out
  (`brand/logo.svg`; PNG icons rendered by `brand/make_icons.py docs` with Pillow). PWA: `docs/manifest.webmanifest` +
  `docs/sw.js` (added by the owner on GitHub) + icons in docs/. The dashboard only rewrites docs/index.html, so these files persist.
- 2026-12-10: Owner didn't want clicks going to Yahoo. Every ticker/coin now opens an on-site page (`#s/NVDA`, `#c/BTC`)
  with free TradingView embed widgets (advanced chart + drawing tools, technical rating, financials, profile) plus our own
  signals for that ticker. Added a TradingView ticker tape and a 🌐 Markets tab (S&P heatmap, crypto heatmap, economic calendar,
  market overview). TradingView's free-widget terms require keeping the attribution (it's in the footer).
  Test the page JS with: `.venv/bin/pip install nodejs-bin` + jsdom (see git history for the test script).
- 2026-12-10: Added 💼 Funds tab (`bot/funds.py`): ~76 ETFs + mutual funds in 7 categories (edit FUNDS or config "funds"),
  with returns, expense ratio, size, yield, fund news and leaderboards. Fund facts feed the AI. Empty AI boxes now fall back to
  the code-computed facts. `data/llm_debug.json` records each AI call (time, tokens, retries, errors), so check it when the brief is missing.
- 2026-12-10: Owner rejected TradingView ("make it my own"). All TradingView removed. Own SVG charts (candles/line,
  1D-5Y, MA20/50/200, volume, RSI, crosshair), own Key Stats + Technical Snapshot, own ticker tape and heatmaps.
  Price history comes from `functions/api/chart.js`, a Cloudflare Pages Function (`/api/chart?s=AAPL&r=1y`) that fetches
  Yahoo chart data server-side and caches it at the edge. **Charts only work when the site is served by Cloudflare Pages**
  (on GitHub Pages the chart falls back to a 30-day sparkline). Pages "Build watch paths" must include `docs/*` and `functions/*`.
- 2026-12-10: Not financial advice; keep content general, never personalized.
