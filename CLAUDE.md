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
- **AI brief:** `huihui_ai/qwen3-abliterated:14b` via Ollama inside the Actions runner (free, no limits). Optional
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
- `docs/CNAME` = capitalcircuit.org is committed. **GitHub Pages is not enabled yet**, and DNS isn't pointed yet (see Next steps).
- Work PC (WSL): Ollama install failed on missing zstd (now fixed in setup-local.sh). Local scheduling isn't finished.
  The owner plans to continue from their home PC.
- Separate repo `capitalcircuit/wsl-dotfiles` (private) holds the WSL/bash setup and desktop shortcut.

## Next steps
1. Owner: Settings → Pages → Deploy from branch `main` `/docs`; custom domain capitalcircuit.org; Enforce HTTPS.
2. Owner (at the registrar): A records `@` → 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153;
   CNAME `www` → `capitalcircuit.github.io`. Remove the registrar's default parking records.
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
- 2026-12-10: Not financial advice; keep content general, never personalized.
