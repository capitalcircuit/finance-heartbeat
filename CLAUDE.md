# Finance Heartbeat: project notes for Claude

Read this first. It replaces the original chat (which isn't stored in the repo, because it contained secrets).
Owner: GitHub user `capitalcircuit`. Site domain: **capitalcircuit.org** (registered 2026-12-10).

## Auto-save rule (do this every session)
Before ending a session where anything changed, update **Status**, **Next steps** and **Decision log** below,
then commit and push (`git add CLAUDE.md && git commit -m "notes: ..." && git push`). Use absolute dates.
Never write tokens, passwords, emails or other secrets into this file or anywhere in the repo, because the repo is PUBLIC.

## What it is
A free market bot. GitHub Actions runs it on a schedule. It writes `docs/index.html` (a dark dashboard served by
Cloudflare Pages at capitalcircuit.org), plus `reports/latest.md`, `reports/YYYY/MM/DD/HHMM-ET.md` and `data/*.json`.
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

## Status (end of 2026-12-10, work PC; owner continuing from home PC)
- **Hosting moved GitHub Pages → Cloudflare Pages (done 2026-12-10).** nameservers at Porkbun switched to
  annabel/ricardo.ns.cloudflare.com; DNSSEC off. Pages project **capitalcircuit** = https://capitalcircuit.pages.dev
  (repo finance-heartbeat, branch main, output `docs`, no build command, watch paths `docs/*` + `functions/*`).
  Custom domains capitalcircuit.org + www were added; at hand-off they showed "Initializing"/"Verifying" (waiting on the
  nameserver switch). Always Use HTTPS is on. Verified: `capitalcircuit.pages.dev/api/chart?s=NVDA&r=1y` returns live data.
- Live site content at hand-off was still the 3:37 PM ET build (old TradingView version). Queued bot runs rebuild docs/ with:
  own charts, Funds tab, Markets heatmaps, the AI retry fix. Cloudflare redeploys automatically when the bot commits docs/.
- AI brief was EMPTY on the first gpt-oss-20b runs (suspected: reasoning used up all tokens). Fix pushed (num_predict 12000,
  retry with low reasoning, fallback qwen3 14B). **Check `data/llm_debug.json` after the next run** to confirm.
- **Two-phase runs (2026-12-10):** each run publishes fresh data in ~3-5 min (`--phase data`), then the AI brief
  ~20-40 min later (`--phase ai`, reads the gitignored data/payload.json). Schedule: every 30 min in market hours + 6:15pm ET.
  Smarter AI: gpt-oss reasons "high" on the daily wrap, "medium" hourly, and gets the previous brief (state.last_brief) to say what changed.
- Bot runs take ~25-40 min each (20B model on CPU). Save step retries on push races (fixed after a lost save).
- Work PC (WSL): local bot not set up (Ollama install needed zstd; fixed in setup-local.sh). Not needed now.
- Separate repo `capitalcircuit/wsl-dotfiles` (private) holds the WSL/bash setup and desktop shortcut.

- **2026-12-10 21:30 UTC: capitalcircuit.org is served by Cloudflare Pages** (server: cloudflare; /api/chart works on the domain).
- Site has NO outbound links (owner's request): headlines and filings are shown as plain text. Charts on 1D/5D and the
  ticker tape refresh live every 60 s from /api/chart (edge cache 60 s).

## Next steps
1. DONE 2026-12-10: capitalcircuit.org and www both return `server: cloudflare`, and /api/chart works on the domain.
   `docs/CNAME` was deleted. **Owner still to do:** turn GitHub Pages off (repo Settings → Pages → Unpublish), because
   capitalcircuit.github.io/finance-heartbeat still answers.
2. (merged into 1)
3. Read `data/llm_debug.json`; if the brief is still empty, inspect the calls (done_reason, content_chars, errors).
   If runs are too slow, set the repo variable OLLAMA_MODEL to huihui_ai/qwen3-abliterated:14b.
4. Growth/money: email signup box (Beehiiv), Discord alerts channel (bot supports DISCORD_WEBHOOK_URL), later paid
   instant alerts (Whop), affiliate links. Post the best signals daily on X and Reddit.
5. Before charging money: replace Yahoo/yfinance (its terms bar commercial use) with a source licensed for commercial
   use, and get advice on the Congress data (5 U.S.C. §13107 restricts commercial use; news/media use is the norm).
6. Optional: making the repo private is possible with Cloudflare Pages, but Actions minutes (2,000/mo) can't cover
   ~9 runs/day × 30 min. Cut to ~3 runs/day with the 14B model first, or move the bot to an Oracle free VM.
7. Security: the owner pasted two GitHub tokens (ghp_… and github_pat_…) into the work-PC chat. Both should be revoked.
   At home, use `gh auth login` (browser login), never paste tokens into chat.

## Home PC quick start
```bash
# Windows PowerShell (admin): wsl --install   (then reboot, open Ubuntu)
sudo apt update && sudo apt install -y git gh python3-venv zstd
gh auth login                     # GitHub.com → HTTPS → login with browser
git clone https://github.com/capitalcircuit/finance-heartbeat.git ~/finance-heartbeat
cd ~/finance-heartbeat && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m bot --no-llm --no-notify   # local test run (don't commit its outputs; the bot on GitHub owns docs/ data/ reports/)
claude                            # then say: "continue from CLAUDE.md"
```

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
- 2026-12-10: Cloudflare move finished. The data phase no longer writes `data/llm_debug.json` (it used to overwrite the
  AI phase's diagnosis with "skipped"), so that file always describes the last real AI run.
- 2026-12-10: Added 🏦 SoFi tab (`#sofi`, in dashboard_template.html): the owner's SoFi referral link, HYSA benefits, a savings
  calculator and how-to steps. It's the ONE allowed outbound link (rel="sponsored"), with a referral disclosure on the tab and in
  the footer (FTC). No specific APY or bonus amounts are written on the site, because SoFi changes them, and there's no SoFi logo (trademark).
