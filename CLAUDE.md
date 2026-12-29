# Finance Heartbeat: project notes for Claude

Read this first. It replaces the original chat (which isn't stored in the repo, because it contained secrets).
Owner: GitHub user `capitalcircuit`. Site domain: **capitalcircuit.org** (registered 2026-12-10).

## Auto-save rule (do this every session)
Before ending a session where anything changed, update **Status**, **Next steps** and **Decision log** below,
then commit and push (`git add CLAUDE.md && git commit -m "notes: ..." && git push`). Use absolute dates.
Never write tokens, passwords, emails or other secrets into this file or anywhere in the repo, because the repo is PUBLIC.

## What it is
A free market bot. GitHub Actions runs it on a schedule. It writes `docs/index.html` (a light/dark dashboard served by
Cloudflare Pages at capitalcircuit.org), plus `reports/latest.md`, `reports/YYYY/MM/DD/HHMM-ET.md` and `data/*.json`.
- **Screener:** S&P 500 + watchlist (gainers, losers, 5D, 1M momentum, near 52w high, unusual volume, sectors, breadth)
- **Insider trades:** SEC EDGAR Form 4 open-market buys and sells, a 30-day "huge buys" list, cluster buys (2+ insiders in 14 days)
- **Congress trades:** U.S. House Clerk PTR PDFs, parsed with pypdf
- **Market:** indices, VIX, 10Y, DXY, gold, oil, BTC via yfinance; headlines from MarketWatch, CNBC and Seeking Alpha RSS
- **Market brief:** since 2026-12-12 written by CODE (`bot/brief.py`) in the data run, no AI. The rest of this bullet describes the retired AI brief.
- **AI brief (retired):** `huihui_ai/gpt-oss-abliterated:20b` (fallback `qwen3-abliterated:14b`) via Ollama inside the Actions runner (free, no limits).
  `signals.py` computes FACTS first (regime, insider scores 0-12, per-ticker Yahoo news for movers, Congress multi-member buys,
  crypto). The model writes from FACTS, then a second review pass fact-checks the draft. The model name is never shown on the site.
- **Crypto tab:** `crypto.py` (CoinGecko public API, alternative.me Fear & Greed, crypto RSS). Dashboard has Stocks / Crypto tabs (`#crypto`). Optional
  `VENICE_API_KEY` secret switches the brief to Venice AI.
- **Alerts:** comments on the "📈 Finance Heartbeat alerts" issue, plus optional Discord/Telegram secrets

## Layout
`bot/main.py` orchestrates. Modules: `market.py`, `screener.py`, `insiders.py`, `congress.py`, `news.py`, `llm.py`,
`report.py`, `notify.py`, `dashboard.py` + `dashboard_template.html` (data is embedded as JSON; the page is rendered by vanilla JS).
`config.json` holds the watchlist, thresholds, feeds, model and site_url. Two workflows:
- `.github/workflows/heartbeat.yml` = DATA only (~2 min): every 10 min Mon-Fri 13-21 UTC, hourly otherwise (weekends too),
  daily wrap 23:15 UTC. Commits docs/index.html, docs/version.json, data/, reports/. Sends event alerts.
- `.github/workflows/heartbeat-ai.yml` = AI brief (~10 min): every 30 min Mon-Fri 13-21 UTC + daily 23:35 UTC. Gathers numbers
  itself (unpublished), writes the brief, and commits ONLY docs/ai.json, data/llm_debug.json and reports/.../HHMM-ET-brief.md.
  Sends the daily-wrap alert with the brief.
- The page polls /ai.json and /version.json every 60 s: a new brief appears by itself, and new data shows a "🔄 New data" button
  (or reloads quietly if the tab is hidden). Data runs also embed the latest brief from docs/ai.json.
`setup-local.sh` sets up a local run with the 4B model + cron. Local runs don't push.
Run locally: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python -m bot --no-llm`

## Status (2026-12-11: data now published via the `live` branch, 24/7 schedule, overnight + pre-market briefs; design v3 (light default + dark toggle) shipped; live prices + after hours shipped; earlier notes below from end of 2026-12-10, work PC; owner continuing from home PC)
- **Hosting moved GitHub Pages → Cloudflare Pages (done 2026-12-10).** nameservers at Porkbun switched to
  annabel/ricardo.ns.cloudflare.com; DNSSEC off. Pages project **capitalcircuit** = https://capitalcircuit.pages.dev
  (repo finance-heartbeat, branch main, output `docs`, no build command, watch paths `docs/*` + `functions/*`).
  Custom domains capitalcircuit.org + www were added; at hand-off they showed "Initializing"/"Verifying" (waiting on the
  nameserver switch). Always Use HTTPS is on. Verified: `capitalcircuit.pages.dev/api/chart?s=NVDA&r=1y` returns live data.
- Live site content at hand-off was still the 3:37 PM ET build (old TradingView version). Queued bot runs rebuild docs/ with:
  own charts, Funds tab, Markets heatmaps, the AI retry fix. Cloudflare redeploys automatically when the bot commits docs/.
- AI brief was EMPTY on the first gpt-oss-20b runs (suspected: reasoning used up all tokens). Fix pushed (num_predict 12000,
  retry with low reasoning, fallback qwen3 14B). **Check `data/llm_debug.json` after the next run** to confirm.
- **Data and AI are separate workflows (2026-12-10 evening)**, see Layout. Before that, the AI blocked data runs for 40+ min
  (site stuck at 4:53 PM). gpt-oss now always uses "low" reasoning (~3 min/call at ~6 tokens/s on the CPU runner).
- **The AI brief had NEVER been published before this change**: medium/high reasoning burned all 12,000 tokens (33 min) with no
  answer. **Check `data/llm_debug.json` and https://capitalcircuit.org/ai.json after the first heartbeat-ai run.**
- Owner wants "smarter language". Done so far: a STYLE block in llm.SYSTEM (desk-note voice, examples, word rules) and a sharper
  editor pass. The real jump needs a bigger model than the free CPU runner can run; the options are in Next steps.
- **First real AI brief published 2026-12-10 17:40 ET** (10 min run). It had made-up numbers (invented signal scores, wrong
  prices, "Staples rose" when it fell least), so `llm.verify()` now fact-checks in code (see Decision log).
- Work PC (WSL): local bot not set up (Ollama install needed zstd; fixed in setup-local.sh). Not needed now.
- Separate repo `capitalcircuit/wsl-dotfiles` (private) holds the WSL/bash setup and desktop shortcut.

- **2026-12-10 21:30 UTC: capitalcircuit.org is served by Cloudflare Pages** (server: cloudflare; /api/chart works on the domain).
- Site has NO outbound links (owner's request; since 2026-12-12 links to official SEC/House filings are the exception): headlines are shown as plain text. Charts on 1D/5D and the
  ticker tape refresh live every 60 s from /api/chart (edge cache 60 s).

## Next steps
0. (2026-12-11) **Publishing moved to the `live` branch** (see Decision log). After the first runs, check: `curl -sI https://capitalcircuit.org/ | grep x-live-commit`
   should change every ~10 min; `git ls-remote origin live` = one commit. Cloudflare Pages builds should now only happen on code pushes.
1. DONE 2026-12-10: capitalcircuit.org and www both return `server: cloudflare`, and /api/chart works on the domain.
   `docs/CNAME` was deleted. **Owner still to do:** turn GitHub Pages off (repo Settings → Pages → Unpublish), because
   capitalcircuit.github.io/finance-heartbeat still answers.
2. (merged into 1)
3. Read `data/llm_debug.json`; if the brief is still empty, inspect the calls (done_reason, content_chars, errors).
   Smarter-AI options for the owner to pick (each is a decision the owner must make; none is free AND unlimited AND big):
   GitHub Models (free with GITHUB_TOKEN, ~150 requests/day; enough for ~2 calls x 20 runs), Claude/OpenAI API (paid, about
   cents per day), Venice (already supported via VENICE_API_KEY, paid credits), or a home-PC GPU running Ollama.
3b. DONE 2026-12-11: Cloudflare Worker `capitalcircuit-timer` (code in `cron/`, cron */5) starts the workflows via
   workflow_dispatch: data every 10 min Mon-Fri 13-21 UTC, hourly at :35 otherwise, daily wrap 23:15; brief :20/:50 in market
   hours + 23:35. Secret GH_TOKEN = the owner's `gh` CLI login token (all repos). Optional hardening: replace it with a
   fine-grained PAT (this repo only, Actions read/write): `gh`-less, run `wrangler secret put GH_TOKEN` in cron/.
   Deploy changes: `cd cron && npx wrangler deploy` (needs `wrangler login` once per machine).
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
- 2026-12-10: Split DATA (every 10 min) and AI (every 30 min) into separate workflows with separate concurrency groups, so
  data is never queued behind the AI. The AI only commits docs/ai.json (the page loads it live), so it can't overwrite newer data.
  gpt-oss reasoning fixed at "low", num_predict 3000, 20-min call timeout. save.sh takes the paths to commit and hard-resets
  everything else before rebasing.
- 2026-12-10: Code fact-check of the AI brief (`llm.verify`): every number in a sentence must appear in a FACTS/DATA line about the
  same ticker/sector/index/asset the sentence names (rounding allowed); otherwise the sentence is removed and logged under
  `fact_check_dropped` in data/llm_debug.json. Empty sections are removed. If the Bottom line goes or <60 words remain, nothing is
  published and the page keeps the last checked brief. Limitation: a right number pinned to the wrong claim can still get through.
- 2026-12-11: Financial statements (`bot/fundamentals.py`): SEC XBRL companyfacts for every S&P 500 company, refreshed once a day
  (age check on docs/fin/_index.json, ~1 min), written to docs/fin/TICKER.json (6 fiscal years + 8 quarters: income, balance
  sheet, cash flow). Rules learned the hard way: the tag a company uses NOW leads (older tags only fill gaps); for revenue the
  largest current tag wins (RFCC is often a component: URI, INVH, AMT); banks = InterestIncomeExpenseNet + NoninterestIncome;
  Q4 = FY minus Q1-Q3; Q4 EPS = Q4 net income / shares; TTM EPS = TTM net income / latest diluted shares (split-proof, e.g.
  BKNG 25:1); dividend yield = dividends paid / market cap; share counts < 1e5 are in millions (MCD); stale (>450 d) or
  wildly different (>3x vs diluted) cover-page share counts are ignored (FOX, BKNG); XOM falls back to its old CIK 34088.
  Caps < $1B are treated as bad data. HONA and VYLR have no SEC data yet.
- 2026-12-11: 🔎 Stock Screener tab (`#screener`, command EQS): payload "fscreen" (one row per S&P 500 stock: price moves +
  P/E, P/S, revenue growth, margins, ROE, debt/equity, FCF yield, dividend yield, insider-buying flag); presets + custom filters,
  saved in localStorage "cc-screener-v1". Stock pages: Financial statements card (FA) and Ownership card (HDS; Yahoo
  quoteSummary institutionOwnership/majorHoldersBreakdown, derived from 13F; needs replacing before monetizing, like all Yahoo data).
- 2026-12-11: Professional design pass (owner: "very professional, not vibe coded"): no emoji anywhere on the site (SVG line icons
  in menus, ISO country codes instead of flags, ✓/✗ marks), flat surfaces, 10px radius, restrained palette, accounting-style
  statements (parentheses for negatives, units in the header), tabular numbers. Phone header = one slim bar (logo, search
  button, ☰) opening a full-width menu panel (the old two-row nav took a third of the screen). Market strip tiles link to charts.
  Layout is checked with real screenshots: Playwright (Node) + Chromium in the scratchpad; the 5 missing system libraries come from
  `apt-get download` + `dpkg-deb -x` with LD_LIBRARY_PATH (no sudo).
- 2026-12-11: SEO: `functions/stock/[sym].js` serves /stock/TICKER (the normal app via env.ASSETS, rewritten with
  HTMLRewriter: unique title/description/canonical/OG/Twitter tags, WebPage+Breadcrumb+Corporation JSON-LD, and a visible
  text overview card with price, cap, P/E, dividend, next earnings, about and news from /api/info). Lowercase → 301; unknown
  ticker → 404 + noindex. Edge-cached 10 min. The app turns /stock/X into #s/X on load. `/?q=` fills the search box (WebSite
  SearchAction). `bot/dashboard.py` writes docs/sitemap.xml (home + every S&P 500 stock and tracked fund); docs/robots.txt.
  Owner to do: add the site in Google Search Console and Bing Webmaster Tools and submit the sitemap.
- 2026-12-11: Design + navigation: sticky blurred top bar (logo, dropdown menus Overview / Markets ▾ / Invest ▾ / My Money ▾ /
  SoFi, search), Inter font (Google Fonts), view fade-in, sticky table headers, focus rings, reduced-motion support, and a 4-column
  footer. Menus open on click/tap, hover on desktop, arrow keys + Esc. View hashes are unchanged.
- 2026-12-11: Bloomberg-style features (owner asked to "combat" the Terminal): command bar in the search box (WEI, GC, ECO,
  ERN, DVD, TOP, HEAT, PORT, WATCH, HELP; "<TICKER> DVD|ERN|DES|CN|FA|ANR|GP|COMP x y"), deep links (#s/AAPL/dvd,
  #s/AAPL/comp/MSFT,NVDA, #markets/wei, #calendar/eco); 🌍 World indices (22, live via /api/chart) and 📉 Treasury yield curve
  (Treasury.gov CSV, today/1M/1Y, 10Y-2Y & 10Y-3M spreads) on Markets; 📅 Calendar tab (Nasdaq public calendar API, next 5
  weekdays: earnings $2B+ or tracked, ex-dividends, economic events; `bot/calendar_data.py`). Nasdaq's "gmt" time field is
  actually US Eastern. "Actual" values are hidden until the release time passes (Nasdaq pre-fills some).
  ⚖️ Compare chart on stock pages (vs S&P 500). ⭐ Watchlist (localStorage "cc-watchlist-v1") with next earnings/ex-div/yield.
- 2026-12-11: 📁 Portfolio tab (`#portfolio`): simulated portfolios like Yahoo's, NO accounts: saved in the visitor's browser
  (localStorage "cc-portfolios-v1"), with Export/Import JSON to back up or move devices. Buy/sell trades (any symbol; price
  auto-fills live, or the close on a past date), average-cost basis, realized gains, live prices every 60 s, allocation bar,
  and a performance chart vs the same cash flows into the S&P 500. Syncing across devices would need accounts (not built).
- 2026-12-11: Stock pages show 📰 news, 💵 dividends (yield, rate, ex-date, pay date, next ex-date estimated from past spacing
  and labeled so, frequency, payout, 5y avg, history), 📅 earnings (next date, confirmed/estimated, EPS + revenue estimates, last 4
  quarters beat/miss), 🎯 valuation & analysts, 🏢 about. Source: `functions/api/info.js` (Yahoo quoteSummary via a cookie+crumb
  session kept at the edge 1 h; dividend history from the chart API; news from Yahoo search, by name if the ticker finds none).
  Edge cache 15 min; partial answers aren't cached. News is plain text (no outbound links), ticker chips open our pages.
- 2026-12-11: SoFi: stronger pitch on the tab, a live SOFI stock card (price, 5-min sparkline, opens #s/SOFI) and a slim
  referral banner on the Stocks tab (labeled "Referral", rel=sponsored). The tab notes the stock card is not a reason to buy.
- 2026-12-11: 📊 Index Funds tab (`#index`): `funds.INDEX_FUNDS` (override: config "index_funds") groups ETFs + mutual funds by
  the index they track (S&P 500, Total US, Nasdaq-100, ..., Total Bond); sorted by expense ratio, cheapest marked ★; fee
  calculator (lump sum + monthly, years, return). Extra symbols get category "Index Funds" and are kept out of the Funds tab
  lists/strip. SPLG was renamed SPYM (2025), so the list uses SPYM.
- 2026-12-11: 5-minute charts: 1D and 5D both use 5-min candles (chart.js, edge cache 60 s, page refetches every 60 s);
  stock pages open on 1D by default; the chart header names the candle size. Cache key now __chart3.
- 2026-12-10: Stock search in the header (`/` focuses it). Instant matches from today's data (payload "names" = S&P 500 names,
  plus funds, indices, coins), then any ticker via `functions/api/search.js` (Yahoo search, server-side, edge-cached 1 day;
  US listings first; crypto only -USD). Picking a result opens #s/TICKER or #c/COIN; any Yahoo symbol gets a chart.
- 2026-12-10: **GitHub's cron has NEVER fired on this repo** (created 2026-12-10 15:56 UTC; 0 schedule events by 00:15 UTC).
  Every run so far came from pushes. Fix needed: an external trigger (see Next steps).
- 2026-12-10: Accuracy audit: site prices match Yahoo exactly. Fixed: stock-page "Previous close" showed the close from BEFORE THE
  CHART RANGE (2 years ago; Yahoo's chartPreviousClose). `functions/api/chart.js` now derives it from the daily bars (cache key
  bumped to __chart2). Bitcoin in the market strip now uses CoinGecko's rolling 24h, like the Crypto tab (Yahoo's bar resets at UTC midnight).
- 2026-12-10: Cloudflare move finished. The data phase no longer writes `data/llm_debug.json` (it used to overwrite the
  AI phase's diagnosis with "skipped"), so that file always describes the last real AI run.
- 2026-12-10: Added 🏦 SoFi tab (`#sofi`, in dashboard_template.html): the owner's SoFi referral link, HYSA benefits, a savings
  calculator and how-to steps. It's the ONE allowed outbound link (rel="sponsored"), with a referral disclosure on the tab and in
  the footer (FTC). No specific APY or bonus amounts are written on the site, because SoFi changes them, and there's no SoFi logo (trademark).
- 2026-12-11: STALE DAILY CHANGE fixed: Yahoo's daily history for stocks/funds often lacks today's bar until the next morning
  (indices have it), so screener 1D, gainers/losers, sectors, breadth, heatmap and funds showed YESTERDAY's move. `bot/quotes.py`
  (Yahoo v7 quote, cookie+crumb) patches the current quote onto the end of each series in screener.py, funds.py and market.py.
- 2026-12-11: Live prices: `functions/api/quote.js` (`/api/quote?s=`, up to 60 symbols, Yahoo v7 + CoinGecko for coins, edge cache
  15 s, includes pre-market/after-hours). The page polls it every 15 s 4 AM-8 PM ET on weekdays (60 s otherwise, paused when the
  tab is hidden). Elements opt in with data-lp / data-lc / data-lx attributes (strip, tape, tables, watchlist, screener,
  heatmap, stock header). Market-state badge under "updated". Stock header shows "After hours"/"Pre-market" price; 1D/5D charts
  include extended-hours bars, shaded (chart.js includePrePost, `reg` windows, cache key __chart4).
- 2026-12-11: Brief redesign: "Market Brief" card (lead sentence, labeled sections in a left column, numbered Watch list,
  colored numbers, tickers link to our pages) + "Market Signals" panel (regime, S&P/VIX/10Y, breadth bar, sector bars,
  leaders/laggards, smart money, crypto fear & greed); the full signal list sits under "All signals". User-facing text says
  "indexes" (not "indices").
- 2026-12-11: Institutions (`bot/institutions.py`, `#inst`, `#inst/<slug>`): managers = every name Yahoo lists as a top-10 holder of
  an S&P 500 stock (refreshed weekly, ~215), matched to an SEC filer via EDGAR name search + "actually files 13F-HR" (JPMorgan,
  Morgan Stanley, Wells Fargo pinned in FIXED_CIK: the search ranks their subsidiaries first). Latest vs previous 13F-HR (empty
  placeholder filings skipped, e.g. Norges Bank) -> docs/inst/<slug>.json (top 400 holdings, buys, sells) + _index.json. CUSIP->ticker
  by issuer name (SEC official names, spaces ignored, "EXXON MOBIL"="EXXONMOBIL") accepted only if value/shares is near today's price
  (wide band for exact names); rows merge by ticker (a new CUSIP is not "sold out + new"). Learned CUSIPs in data/inst_cusip.json.
  Queue: new filings only, 150 s budget per run. Page: holdings heatmap (live), est. P&L today, holdings/purchases/sales. Stock-page
  holder names link to these pages.
- 2026-12-11: Congress portfolios (`#politicians`, `#politicians/<slug>`): data/congress_history.json keeps 2 years of House PTR trades
  (backfilled once with `congress.backfill`, ~1,000 PDFs, 7,074 trades; the bot appends new ones). docs/congress.json (daily): per
  member, estimated position per ticker = disclosed buys minus sells at range midpoints, plus % move since each buy. Labeled as an
  estimate, not their full portfolio.
- 2026-12-11: Sector pages (`#sector/<name>`): heatmap by market cap, boards (biggest, gainers, losers, $ volume, unusual volume, 3M,
  dividend), SPDR sector ETF, news (ETF headlines + movers). Sector tiles, signal rows and heatmap headers link there.
- 2026-12-11: Leaderboards (`#leaders/<board>`): 17 boards from fscreen (balance-sheet score 0-100, FCF, FCF yield, net cash, cash,
  current ratio, low debt, ROE/ROA, margins, growth, buybacks, shareholder yield, dividend yield, low P/E) with sector / size / top-N
  filters and sortable columns. Data rules: market cap = Yahoo's when the SEC share count is off by >1.5x (SNDK); net cash = Yahoo
  totalCash - totalDebt (data/balance.json, daily; SEC debt tags miss e.g. Ford Credit); banks/insurers (no current assets) get no
  cash, FCF or net cash; SEC long-term debt "0" with large long-term liabilities = unknown (ORCL). fundamentals IDX_VERSION=2.
- 2026-12-11: Short interest on stock pages (info.js `short`, cache key __info3): short % of float, shares short, days to cover,
  change vs prior month; plus FINRA Reg SHO daily short-sale VOLUME for the last 20 days (`bot/shorts.py` -> docs/short.json),
  labeled as different from short interest.
- 2026-12-11: Brief fact-check now also checks MEANING (`llm.meaning_errors`): a stock called defensive/cyclical/tech/bank/etc. must be
  in a matching sector, and the up/down word nearest each ticker or sector must match today's sign. Owner flagged "a 2.91% drop
  benefited defensive stocks like MU and SNPS" (wrong label, and MU's +11% was yesterday's stale move). Ticker links in the brief
  skip single letters and the P in "S&P".
- 2026-12-11: Crypto tab redesigned exchange-style (owner: "like Hyperliquid / Binance / Coinbase"): BTC/ETH/SOL hero cards (price,
  24h pill, 7-day area chart, 24h high/low), overview row (market cap, volume, BTC/ETH dominance bar, 24h breadth, fear & greed
  gauge), mover panels (gainers, losers, highest volume, trending), markets table (live flashing prices, 1h/24h/7d, 24h range bar,
  7-day area chart, tabs, search, "hide stablecoins & tokenized funds"). Live via `functions/api/coins.js` (CoinGecko top 100,
  edge cache 30 s), polled every 30 s only while the tab is open.
- 2026-12-11: Scheduling moved to a Cloudflare Worker cron (`cron/worker.js`): GitHub's schedule never fired on this repo (0 scheduled
  runs; workflows active). The GitHub cron lines stay as a harmless backup (concurrency groups prevent pile-ups).
- 2026-12-11: Design v3 (owner's friend said it looked "AI-made"; goal: look like Yahoo/WSJ/Finviz/Koyfin). Light theme by default,
  dark via the moon button or the system setting (localStorage "cc-theme"; tokens --bg/--panel/--text/--strong/--soft/--hover/--mark
  in the "Design system v3" block at the end of <style>; never hard-code #fff/dark colors, except white text on colored tiles: .ht,
  .sec-tile, .cx-mono). Removed AI-template tells: gradient glow background, colored pill badges on every %, the scrolling tape,
  the ad-style SoFi banner (now a quiet "Sponsored · referral" box in the right rail), uppercase headers, boxed tabs (now underline
  tabs), empty "No data" cards (hidden instead). Home = main column (brief, Market Movers, Insider Buying, Congress) + right rail
  (Market Signals with all sectors, SoFi, headlines). Index row = one bordered strip (swipeable row on phones). Heatmap colors =
  Finviz-style solid grey->green/red. Stock pages are full pages on the site background (no dark overlay). Dates "Dec 10",
  Congress amounts "$1K–$15K", SEC all-caps names title-cased (niceName).
- 2026-12-11: Page skins (owner: "like Bloomberg for stocks, like Hyperliquid for crypto"): `html[data-skin]` set by setSkin() from
  PG_KIND / lastView. Stock pages = "term": black, amber headers, monospace, square corners, function-key row (GP DES FA ERN DVD ANR
  HDS SI CN COMP -> #s/SYM/<section>; indexes only GP CN COMP), title suffix US Equity / US Fund / Index. Crypto tab + coin pages =
  "hl": dark teal, mint accent, coin pages get a market stats bar (price, 24h/7d/30d, volume, cap, rank, from ATH). The rest of the
  site keeps the light/dark theme. Chart candle/volume colors now use var(--up)/var(--down). Only the look is borrowed: no names,
  logos or branding of either company appear on the site.
- 2026-12-11: Design v4 "editorial" (owner: "look like a real project, not AI coded"): white page (dark #101215), sections separated
  by a 2px top rule instead of boxed cards (scoped to `:root:not([data-skin])`, so the terminal/exchange skins keep their panels),
  Source Serif 4 for page titles, section titles and the brief's lead; Inter for UI/numbers. Every view gets a page heading
  (VHEAD map + viewHead(); views with their own ent-head hide it). New flat logo (navy square, white "C", green dot; brand/logo.svg,
  PNGs via `brand/make_icons.py docs`), one-color wordmark. Copy de-hyped: nav "SoFi" -> "Savings", SoFi page = "Sponsored ·
  referral" + plain description + "Open an account"; filler "·" subtitles trimmed; "Capital Circuit signals" -> "Signals".
- 2026-12-11: Chart indicators: EMA 9/21/50 (warm-up bars blank) and VWAP (per regular session 9:30-4:00 ET from the chart's `reg`
  windows, typical price x volume, resets daily; button shown only on 1D/5D) next to MA20/50/200. LINES map = label, color, dash,
  tooltip text. Legend shows each line's latest value; the hover box shows values at the cursor. Toggle choices persist in
  localStorage "cc-chart-ind-v1" (defaults: MA50, MA200, VWAP, volume on).
- 2026-12-11: Pre-market brief (owner: "the recap should be premarket stuff"): weekdays 4:00-9:30 AM ET, `bot/premarket.py` adds
  index futures (ES/NQ/YM/RTY), oil, gold, 10Y, dollar, BTC, overseas indexes, S&P 500 pre-market movers (Yahoo preMarketPrice,
  +-1.5% or more, with their latest headline labeled "may be unrelated") and today's U.S. releases + earnings to the FACTS. The run's
  kind becomes "premarket": llm.PREMARKET_FORMAT (headers Bottom line / Futures & overnight / Pre-market movers / Today's calendar /
  Crypto / Watch next), the fact-check's up/down check uses the pre-market moves, and the page titles it "Pre-Market Brief"
  (ai.json "kind"). The existing :20/:50 brief runs at 13:20 and 13:50 UTC fall in the pre-market window, so no timer change was needed.
- 2026-12-11: **24/7 updates + no more Pages builds for data.** Cloudflare Pages Free allows 500 builds/month and every bot commit to
  docs/ was a build (~75/day, so the site would have frozen mid-month). Now the bot publishes its site files (index.html, version.json,
  ai.json, sitemap.xml, short.json, congress.json, fin/, inst/) to the orphan branch `live` (ONE commit, force-pushed each time by
  `.github/scripts/publish-live.sh`, so the repo doesn't grow). `functions/_middleware.js` + `_live.js` serve those paths from
  raw.githubusercontent.com at the branch's latest commit (read from GitHub's public git endpoint `info/refs`, no token, 15 s edge
  cache; files cached by commit hash). Any failure falls back to the docs/ copy (now stale; only a fallback). Workflows first restore
  docs/ from `live`, then publish; main only gets data/ + reports/ commits, marked [CI Skip]. `docs/_routes.json` limits Functions
  to the paths that need them (100k requests/day free). Timer (cron/worker.js) now uses New York time: data every 10 min around the
  clock every day; brief :20/:50 from Sunday 7 PM to Friday 6 PM, hourly on weekends; daily wrap 6:15/6:35 PM; no brief 6-7 PM.
- 2026-12-11: Overnight brief (owner: "overnight China and Japan and overseas news ... one sum-up prior to 6 AM"): 7 PM-6 AM ET on
  nights before a trading day, `bot/overnight.py` adds Asia (Nikkei, Shanghai, Shenzhen, Hang Seng, KOSPI, TAIEX, ASX, Sensex),
  Europe, U.S. futures, USD/JPY, USD/CNY, EUR/USD, oil, gold, 10Y, BTC and 18 hours of headlines (Japan Times business, SCMP business
  + China economy, CNBC world, BBC business) to FACTS; llm.OVERNIGHT_FORMAT; the page titles it "Overnight Brief". Pre-market brief
  now starts at 6 AM (was 4). The 5:20 AM run is the sum-up that is up before 6.
- 2026-12-11: Candle size picker on stock charts (owner: 5-min candles on 1D looked bad): /api/chart takes `&i=` (whitelist per
  range: 1D 1m-1h, 5D 5m-1h, 1M 1h/day, 6M+1Y day/week, 5Y week/month). Defaults: 1D 15-min, 5D 30-min. Choice per range saved in
  localStorage "cc-chart-iv-v1". Range windows are now by time (span days), not bar counts.
- 2026-12-11: **Dark mode is the default** (owner request). The head script sets data-theme="dark" unless localStorage "cc-theme"
  says "light"; one theme-color meta (#0d0f13). The moon button still switches, and the choice is remembered.
- 2026-12-11: **Heatmaps are real treemaps** (owner: "heatmap looks broken"). The old flex-wrap tiles were all the same size
  (AAPL = smallest stock) and the last row of each sector stretched to fill the width, so a few stocks (e.g. FOX, GOOGL, CF)
  showed as giant bars. Now `squarify()` lays out tiles by area = market cap (caps from D.fscreen; S&P map grouped by sector,
  sector headers link to #sector/...), labels scale with tile size, a color legend sits under the S&P map, and a
  ResizeObserver redraws on resize. Same engine for the sector, institution and Congress heatmaps (`heatInto`). Crypto map
  excludes stablecoins (grey, 0% boxes took a third of the area).
- 2026-12-11: **Brief can't go stale any more** (owner: the 7:20 AM brief was still up at 11 AM). Cause: every AI run since 8:22
  failed the fact-check (the free 20B model invents numbers in every draft; the checker was right most of the time), and a
  rejected run published nothing, so the old brief stayed. Fixes: (1) if only the Bottom line was dropped and >= 40 words
  survive, a bottom line built from the facts is put on top (`llm.facts_bottom_line`); (2) if the AI fails completely, the run
  publishes `llm.facts_brief()` (code-written from the facts, every number real) with `"source": "facts"` in ai.json, and the
  page labels it "Auto summary · from the data"; (3) the prompt now forbids quoting/comparing numbers from the previous brief
  (they're not in the evidence, so they always failed); (4) the page shows the brief's age and a note when it's > 150 min old.
  The real fix for quality is a stronger model (see Next steps 3); the checker also still misses some errors (e.g. SKYD as
  "defensive", insider "3.56x volume").
- 2026-12-11: **Institution pages have a P&L chart** (owner: "show a graph of fund profits and losses like a stock would").
  `instChart()` values the top 60 13F positions (by value; shares as reported) with /api/chart history and plots $ P&L
  with a hover crosshair, vs the same money in the S&P 500 (^GSPC). Ranges: 1D (5-min, from previous close), 5D, 1M,
  "Since <quarter end>" (default; starts at the 13F valuation date), 6M, 1Y. Each view fetches up to 61 price histories,
  8 at a time (edge-cached). Broad index managers are only partly covered (BlackRock top 60 = 55% of value); the note says so.
- 2026-12-11: **Fund screener: details cached, Morningstar + 5Y columns** (owner: Expense/Size/Yield showed "–", wants
  yield in % and Morningstar ratings). Cause of the dashes: Yahoo sometimes rate-limits the runner (429 / "Invalid Crumb")
  and `.info` came back empty. `funds._infos()` now caches details in `data/fund_info.json` (refreshed once a day, last good
  copy kept on failure). New fields: `ms` (Morningstar Overall Rating; Yahoo only has it for mutual funds, ETFs are empty
  there), `r5`/`r3` (5Y/3Y average yearly return), `family`. Morningstar ratings are Morningstar's licensed data: fine for a
  free research site via Yahoo, but before charging money, license it (Morningstar) or drop the column (see Next steps 5).
- 2026-12-11: **"Why it moved" reasons for the top 8 gainers/losers, by rules (no AI)** (owner: brief/Leaders need reasoning,
  fact-checked, not AI-written). `signals.explain_movers()` sets row["why"] (max 3) from this run's data only: earnings
  before the open today (Nasdaq calendar), a headline that NAMES the company (typed as earnings/analyst/deal/regulatory, else
  quoted), oil >= 2% for airlines/cruise lines (opposite) and Energy (same), 10Y >= 8 bp for Real Estate/Utilities, Bitcoin for
  crypto stocks, peers in the same group (`_GROUPS` name patterns, else sector) moving the same way >= 3%, sector >= 1%,
  >= 2x volume, rebound/give-back/52w high, insider buy. Shown under Leaders/Laggards ("Why:") and in Market Movers; also in
  the facts ("- why: ..."), so the AI brief and the facts summary carry the same reasons.
- 2026-12-11: **Signals: backtested, never empty** (owner: "No signals for GE... find a way to predict the next 30 days,
  backtest"). Research in `research/` (see RESULTS.md): 12 price factors, 10 chart setups and SEC insider buying (Form 4 bulk
  data 2012-2026) have NO reliable 30-day edge on S&P 500 stocks (out-of-sample 2019-2026). Oversold, 10 years: deep sell-offs
  bounce slightly more than the average stock (down 15%+ in 30 days: +2.73% avg vs +1.50% typical, t 3.3; down 25%+: +4.81%),
  RSI alone has none. Site: screener.py computes b30 (% vs 30-day avg), rsi (14), z20, t200 for every stock (into fscreen);
  stock pages show "Oversold check" (readings + each active rule's backtest record from `bot/signal_stats.json`, badge
  "Historical edge" only if t >= 2.5 and > +0.2% vs the average stock); screener preset "Oversold" (b30 < -10; renamed from "Oversold (backtested)" at the owner's request)
  and columns vs 30D avg / RSI. Wording rule: show the record (avg, % up, beat SPY, worst 10%), never "buy".
- 2026-12-11: Oversold stats now cover 1 week / 2 weeks / 30 days (5/10/21 trading days, same events);
  `bot/signal_stats.json` = rules[rule][H] + baseline[H], written by `research/backtest_oversold.py prices.pkl out.json
  bot/signal_stats.json`. Math triple-checked (independent loop version `research/verify_oversold.py` matches all 24 rows;
  raw-price spot checks exact). Deep sell-offs keep falling in week 1 (20%+ below avg: -2.85% avg) and bounce by day 30.
  Stock pages show a 3-column table per active rule; the "Historical edge" badge is about the 30-day result.
- 2026-12-11: Balance sheet x oversold backtest (`research/backtest_balance.py` + `fetch_balance_history.py`, point-in-time SEC
  XBRL by FILED date). Result: no balance-sheet filter reliably improves the average bounce (liquidity looked good in 2016-21 but
  not 2021-26); strong balance sheets mainly cut the bad tail (worst 10% ~1.5-5 points better). Weak/loss-making stocks bounce
  more on average with deeper losses (and survivorship bias flatters them most). Nothing changed on the site for this yet.
- 2026-12-11: Portfolio backtest of the oversold rules (`research/backtest_portfolio.py`): big returns 2016-21 (survivorship-
  inflated), but since 2021-07 the 10%/15% rules trailed an equal-weight hold of the same stocks with ~1.5x the volatility;
  balance-sheet filters made every version worse. Conclusion told to owner: no proven tradable edge; don't sell it as a strategy.
- 2026-12-11: RSI rules (`research/backtest_rsi.py`): on stocks every RSI rule lost to an equal-weight hold. On SPY (no
  survivorship bias, 2009-2026) RSI(2) < 10 dips did bounce (~2.4x an average day, both halves), but in the market 12% of the
  time, so far below buy and hold in total. Trend filter (SPY > 200-day) = smaller drawdowns, lower return.
- 2026-12-11: **Traffic check + lighter polling** (owner pasted 24h Cloudflare stats: 89.9k requests, 75k of them Functions =
  close to the free 100k/day Functions limit; /ai.json + /version.json = 48k; two IPs = 79%, one of them the owner's home IP).
  Cause: every tab polled both files every 60 s even when hidden, and hidden tabs reloaded the whole page on each data run.
  Now: no polling while hidden; on return, one check (reload if away > 5 min and data changed); version.json every 2 min and
  ai.json every 5 min while visible; every 10 min after 30 min without interaction. Service worker v2 caches only pages and
  static files (it was storing every ?t= poll forever). 503s come from /api/quote and /api/coins when Yahoo/CoinGecko fail.
  AdSense: not now (data licensing for commercial use, little real traffic, owner's own tabs = invalid-traffic risk, no
  privacy/about/contact pages, only / + /stock/* pages are indexable).
- 2026-12-11: Market dip / trend research on SPY since 1993 (`research/backtest_market_dip.py`): RSI(2) < 10 in an uptrend ->
  next week +0.57% vs +0.23% typical (t 3.1), holds in 1993-2008, 2009-17, 2018-26; classic exit +0.48% per trade, 72% wins,
  2.6 days. Below the 200-day line: similar average return but ~2x the swings and bad months twice as bad (risk gauge only).
  ON THE SITE (2026-12-11): Market Signals panel "S&P 500 dip check" + "Trend" (market.spy_gauge() -> payload mgauge;
  record = bot/market_stats.json from that script). Dip shown today and for 4 trading days after; uptrend dips get the
  1w/2w/1m table, downtrend dips the "no reliable bounce" record. Intraday reading labeled provisional until the close.
- 2026-12-11: **Polish pass (owner: "make it more professional")**. Brief: during the regular session (weekdays 9:30-4:00 ET,
  `llm.session_open()`), hourly briefs get a TIMING rule (never "closed/settled") and `llm.live_wording()` rewrites
  "closed at X" -> "was at X", "closed up" -> "is up", and drops sentences that still claim a close (logged as
  `dropped_close_wording`). Seen live: a 2:55 PM brief said "The S&P 500 closed at 7,084.98". New style bans: "breadth gain",
  "fear-to-risk shift", "momentum was driven by", 0.00% filler, "Congress added members to X", VIX as support; Watch next items
  must be full sentences. Page: insider names shown "First M. Last Jr./III" (`personName()`; SEC sends LAST FIRST; entities
  with LLC/Inc/Capital/... untouched), all-caps officer titles title-cased (`roleText()`), times without leading zeros
  (Python %-I, plus JS strip for old data), search placeholder shortened (commands in its tooltip), Trend line no longer shows
  SPY's 200-day value next to the S&P 500 index, "Data as of" -> "Lists updated". Still open from that review: About /
  Methodology / Disclaimer / Privacy / Contact pages, "Savings" referral out of the main menu, shorter "Why:" lines in
  Market Movers, sidebar declutter, phone overflow check (headless screenshot showed the brief running off the right edge).
- 2026-12-11: **Crypto perps edge search for Hyperliquid**. ~100 tests, see `research/RESULTS_CRYPTO.md`. Only two survived: BTC+ETH funding
  carry (~4-8%/yr, low drawdown) and daily trend on BTC+ETH (MA40-60, long/cash). Crash bounce failed on Hyperliquid; grids are a
  bar-resolution artifact; every 5/15-minute strategy lost after costs. Data dirs research/{hl,bn}_data* are gitignored
  (re-download with the fetch scripts; Hyperliquid API pacing 2.4 s/call, only the last 5000 candles per interval).
- 2026-12-11: More Hyperliquid tests (all in research/): day-trading setups (`daytrade.py`: ORB US/UTC, Asia range, prev-day H/L,
  intraday momentum; follow + fade) all lose after costs; candle-streak rebound (`streaks.py`, 330 combos with filters) is real
  but 3-20x smaller than costs, 0 of 11 in-sample winners survived; commodity trend (`trend_commod.py`, Yahoo 2000-2026) fails
  out-of-sample; memecoin strategies (`short_memes.py`, `meme_strats.py`, 44 memes incl. delisted) are pure regime bets (best
  in one period, -70 to -100% in the other). xyz (HIP-3) funding carry (`xyz_carry.py`, data since 2026-01 only): portfolio
  looks like +38%/yr, but it comes from NATGAS/oil (funding likely pays for the futures roll a real hedge would pay) and
  pre-IPO names (UNITREE, CXMT: no hedge exists); hedgeable US stocks/ETFs alone = -0.5%/yr out-of-sample. Not a strategy.
- 2026-12-11: **Perp Backtester** (`#backtest`, Invest menu; `docs/backtest.js`, loaded lazily by the page). Runs in the visitor's
  browser on Hyperliquid's public API (CORS open): daily candles + real hourly funding (cached per 500-hour window in
  localStorage "cc-bt-f1:<coin>"), main + xyz markets incl. delisted. Strategies: hold, short, MA trend, breakout, fade/follow
  big moves, short fading coins, hedged funding carry (constant leverage, spot leg, realistic liquidation loss). Costs = fee
  (0.045%, xyz 0.09%) + slippage by volume; liquidation on daily high/low. Benchmark = "hold perp" (pays funding: BTC hold perp
  -55% since 2023-05 while BTC rose). Verdict lines check both halves, trade count, drawdown, fees, and warn after 8+ runs.
  Requests are throttled (400 ms apart, 2 at a time, backoff on 429): the API limit is per IP (~1200 weight/min) and testing
  from the owner's connection hit it once. Keep automated tests minimal.
- 2026-12-11: **BTC trend signal card** on the Crypto tab (`cxTrend()` in the template): last completed daily close vs 50-day
  average from Hyperliquid candles (1 request, cached 30 min, localStorage "cc-btc-trend2"), days since the last cross, and a link
  to the matching backtest. Owner picked BTC 50-day trend (spot, 1x, long/cash) as the long-term strategy: the only one that held
  up in all the research; on perps funding ate over half the profit, so spot is the plan. Shown as a record, not advice.
- 2026-12-12: Perps research (`research/fetch_perps.py`, `backtest_perps.py`, `backtest_meme_short.py`; RESULTS.md). Shorting meme
  pumps with small targets: wins 91-95% of trades but rare losses up to ~3x the position eat it; liquidated often from 3x leverage.
  BTC/ETH: trend filter (long/flat) cut drops and held up in both halves; funding carry real but ~1-2% in the last year; funding is
  not a contrarian signal. Funding added 2026-12-12: no change (+0.02%
  per trade). Cross-coin carry on 30 Hyperliquid coins: no edge (-15.6%/yr net). Meme result is on the Signal Scorecard.
- 2026-12-12: **Niche decided: "public-record signals, with proof"** (owner: "figure out our niche, see what Finviz/Bloomberg have and I don't,
  and add it"). Bloomberg (~$32K/yr) sells data + network, Finviz Elite (~$40/mo) real-time + alerts + exports, Quiver (~$25-30/mo) Congress/
  insider data. Our difference: we publish whether signals work, failures included. Added:
  (1) **Signal Scorecard** `#evidence` (command TEST; data `bot/evidence.json` -> payload "evidence"; EDIT THAT FILE when a test is added or
  changes, numbers must match research/RESULTS*.md); "Does it work?" links from Insider Buying, Congress, watchlist.
  (2) **"What's new on your stocks"** on the watchlist (`wlEvents`/`wlNews`): insider buys, Congress, earnings, ex-div, +-4% moves, oversold,
  near high; "New" tracked in localStorage "cc-wl-seen-v1"; count chip in the page header. In-page only, no email/push (needs accounts).
  (3) Screener: "Congress buying" filter, more fields, saved screens ("cc-screens-v1"), share links (#screener/f=pe~<~15&sec=..&ins=1&con=1).
  Stock-page badge "Historical edge" -> "Mixed record" (links to the scorecard). CSV export deliberately NOT added: redistributing Yahoo data.
  New test: copying House trades after disclosure shows no edge (`research/backtest_congress.py`). Gaps left: email/push alerts, stocks
  outside the S&P 500, licensed real-time data.
- 2026-12-12: **Live crypto chart + exchange prices** (owner: "crypto chart looks bad, update real pricing"). Cause: `/api/coins` answered
  503 every time (CoinGecko blocks Cloudflare's shared IPs), so the "live" Crypto tab showed the bot's last run, and coin charts were Yahoo,
  once a minute. Now `docs/coinchart.js` (window.CCX, loaded only on #crypto and #c/COIN; bump `?v=` in ccLoad() when it changes) connects
  the visitor's browser straight to Coinbase (spot: REST candles + `matches`/`ticker`/`ticker_batch` WebSocket, no key) and
  Hyperliquid (perps: candles, trades, allMids, funding/open interest). Canvas chart: 1m-1W, pan/zoom, MA/EMA/VWAP/RSI, log, full
  screen, live trades, candle countdown, Spot/Perp switch; settings in localStorage "cc-lc-v1". Coins on neither exchange keep the
  Yahoo chart. A coin is matched by ticker AND price within 20% (different coins share tickers). Board data (market cap, 1h/7d, sparklines) =
  CoinGecko from the browser every 2 min, /api/coins only as backup. Sockets close 30 s after the tab is hidden. On coin pages the live
  price overrides /api/quote through LQ.live. Also fixed: page changes re-asked /api/quote nonstop while a symbol was failing or unknown
  (now once a minute per symbol). Before charging money: check Coinbase's and Hyperliquid's market-data terms, like Yahoo's.
- 2026-12-12: **Perp Backtester REMOVED** (owner asked to consider it). It was off-niche (a Hyperliquid tool on a public-records stock site),
  invited curve-fitting, and our tested results already live on the Signal Scorecard. Code is in git before this commit (docs/backtest.js);
  old #backtest links go to #evidence. Earlier log entries that mention it are history.
- 2026-12-12: **Site-wide audit fixes.** (1) ECONOMIC CALENDAR WAS ONE DAY LATE: Nasdaq files each event under the day after it happens
  (claims on Friday, bill auctions on Tuesday); `calendar_data._eco_shift()` re-checks this every run from fixed-weekday events. Earnings
  dates are not shifted (match Yahoo). CFTC rows dropped. (2) Brief: `meaning_errors` now rejects "Fear & Greed 7 ... bullish" and members of
  Congress called insiders (meta["members"]); coins never "closed"; weekend briefs use Friday/past tense (CLOSED_SESSION, past_tense);
  **Watch next is written by code** from the calendars (`watch_items`, meta["cal"]), not by the model. (3) `.vh[hidden]` was overridden by
  display:flex, so Congress/Institutions/Sector/Leaders showed the previous page's title. (4) Phones: tables in .scroll show 10 rows + "Show
  all" (`clipRows`); home went from ~17,000 to ~6,900 px. (5) BTC trend card quotes the scorecard's record (it said -33% worst drop, the
  scorecard 57%). (6) Congress: duplicate rows merged (x2), "John J Mr McGuire" cleaned for display (`clean_name`/`cleanMember`), real company
  names instead of "Common Stock". (7) New `#about` page: sources, how the brief is checked, privacy, disclaimer (keep it true when adding
  a data source or any tracking). Still open: a contact address (owner must choose one), CoinGecko 503s on /api/coins (backup only).
- 2026-12-12: Top menus rebuilt (owner: "not smooth, goes out and on"). Cause: hover opened the menu and the click that followed toggled it
  shut. Now mouse hover opens after 80 ms, a click pins it open, moving to the next tab swaps without a fade, leaving closes after 300 ms.
- 2026-12-12: **SEO: real addresses for the app's sections** (owner: "optimize in SEO, how can we get more traffic"). Before, only / and
  /stock/* could be indexed; everything else sat behind a #. `bot/seo.py` (called by dashboard.render) writes docs/seo/<key>.json and
  sitemap.xml (~298 pages + stocks): /congress-trades[/member], /institutions[/slug], /insider-buying, /signal-scorecard, /earnings-calendar,
  /crypto, /heatmap, /index-funds, /etf-screener, /stock-screener, /about. `functions/_page.js` puts title, description, canonical, JSON-LD and a
  readable text section (`#seo`) into the normal page; `<meta name="cc-route">` tells the app which view to open. The app keeps its # routes
  but shows the real address (PATHS/routePath/pathRoute in the template). NEW SECTION = add it to seo.sections(), PATHS,
  functions/[section].js and docs/_routes.json. Members with < 3 trades get no page. docs/404.html makes unknown addresses real 404s.
  Share image docs/og.png. www and pages.dev are NOT redirected (portfolios live in each address's localStorage and would seem lost);
  the canonical tag covers duplicates. Owner still to do: Google Search Console + Bing Webmaster Tools.
- 2026-12-12: Brief check fix: the model writes narrow no-break spaces (U+202F) inside names and numbers, so name-based checks missed them
  (House members called insiders got published). `llm.tidy()` now normalizes the text before `verify()`, and rewrites breadth as "N of M stocks
  rose" (it had published "241 up / 502 down" for 241 of 502).
- 2026-12-12: **Market scanner + new stock screener** (owner: "all of the metrics day traders, swing traders and hedge funds use ... look like someone spent
  200k"). `bot/scan.py` runs LAST in the data workflow (SKIP_SCAN=1 in the AI workflow): ~3,300 US stocks x ~100 metrics -> docs/scan.json (screener),
  docs/scan/<letter>.json (stock-page "Trading stats" card), docs/scan_state.json (working state, on the `live` branch, never served). Universe = Nasdaq's stock list, once a day.
  Yahoo quotes every run; daily candles boiled down to a "base" per stock after each session (base "a" = up to the day before, "b" = including the
  session, for the next day) and today's bar is added to it; company stats rolling, 600 lookups per run (thousands in a row got the address blocked, HTTP 429).
  VWAP + opening range only for the 200 busiest stocks. Piotroski, Altman, ROIC, accruals, 3-year growth: S&P 500 only (SEC; fundamentals IDX_VERSION 3 adds
  retained earnings). Relative volume is adjusted for the time of day with VOL_CURVE (measured by research/volume_curve.py; first 10 min = empty).
  Technicals checked against plain pandas: research/verify_scan.py, 264 of 276 match, the rest are definition differences.
  Page = `docs/screener.js` (window.SCN; bump ?v= in scLoad()): metrics M, ready-made screens P, column sets VIEWS. Old links/saved screens still open.
  A missing value never matches a filter. Thresholds are commonly published ones; the page says screens are not predictions and links to the scorecard.
  publish-live.sh now skips missing files (one missing path made git add drop ALL of them). Not available for free: real-time (undelayed) data, Level 2/order book,
  options flow, intraday scans by the second.
- 2026-12-12: **Design v5 "research desk"** (owner: "look less AI coded, more professional, like a quant created it"). ONE look for every page: the orange terminal and
  teal exchange color skins are gone (`data-skin` now only changes layout on stock/coin pages; the Crypto tab has none). IBM Plex Sans for text, Plex Mono for figures, square corners,
  hairlines, one amber accent; green/red only means direction. Rules live in the last CSS block of the template ("v5 research desk"), which wins over v3/v4.
  Don't bring back: serif headings, pills, gradients, icon menus, boxed stat tiles, gauges, colored numbers inside the brief.
  Home: the index tiles became a cross-asset table (`market._stats`: 1D z-score vs 60-day st. dev., 20-day vol, 1-year range position; 10Y changes in bp; 1M = 21 sessions);
  "Market Signals" became "S&P 500 conditions" (key-value rows + RSI(2) forward-return table with n); Leaders/Laggards removed there (same as Movers).
  Scorecard is a table (result, benchmark, sample, verdict). The site header stays visible on stock/coin pages. The AI disclosure stays, quieter: "AI draft, figures checked by code".
- 2026-12-12: **AI brief retired; the brief is written by code** (owner: "hide the ai"). Instead of hiding the label on an AI text (misleading), `bot/brief.py` builds the brief from
  templates filled with this run's numbers (regular live/closed, pre-market, overnight), so there is nothing to label. It runs inside every data run (docs/ai.json, source "code"; file name kept
  because open pages poll it), so it refreshes every ~10 min. The daily-wrap alert now goes out with the data run. `heartbeat-ai.yml` skips itself unless the repo variable USE_AI_BRIEF is "true"
  (the Cloudflare timer still pings it, harmless). If the AI is ever switched back on, the page must say so again. llm.py stays for watch_items/split_crypto. No AI is used anywhere on the site now.
  Also fixed: Bitcoin "1M" in the home table was 21 calendar days; now 30.
- 2026-12-12: Screener "Oversold" had drifted from the tested rule (it used RSI < 30, which showed no edge, on all 3,300 stocks). Now "Oversold (tested)" = S&P 500 + down 15%+ in 21
  trading days, exactly the backtested rule, with its record in the description (incl. trailing buy-and-hold since mid-2021); "Oversold, all stocks" is labeled untested.
- 2026-12-12: **Stock pages + watchlist to replace Finviz/Yahoo for everyday use** (owner: "allow for maximum amount of users ... replace whatever site they use"). (1) "Statistics" grid (56 figures,
  `SCN.snap` in docs/screener.js, from docs/scan/<letter>.json) and "Similar companies" (`scan.peers()`: same industry, at most 12x larger/smaller, filled from the sector) on every scanned stock; news moved up,
  empty Signals box hidden. (2) SEC statements outside the S&P 500: `fundamentals.more()`, 200 per data run (US first, biggest first), refreshed weekly, companies without usable data retried after 30 days;
  state docs/fin/_more.json. Foreign filers that report under IFRS (TSM, SONY...) have none. Check on 107 random small caps: 88 within 5% of Yahoo's revenue, the rest mostly different definitions
  (banks, reimbursed revenue) or stale foreign tags (dropped: newest fiscal year older than 550 days). Scores (Piotroski etc.) outside the S&P 500 only if SEC and Yahoo revenue are within ~30%.
  (3) Watchlist on the home page; paste many tickers or import a CSV with a Symbol/Ticker column (`wlParse`/`wlBulk`), limit 100, read in the browser only. (4) Sitemap covers every scanned stock worth $300M+.
  `--teal` is blue again: it is the second series in charts and must never equal `--accent`. Gaps left: alerts by email/push and accounts, real-time licensed prices, options data.
- 2026-12-12: **Readable for AI crawlers + Oversold page** (owner pasted an AI-visibility checklist; asked twice where Oversold went). Checked: GPTBot, ClaudeBot, PerplexityBot, OAI-SearchBot, CCBot, bingbot user agents all get
  200 with the full page. `<section id="seo">` now sits FIRST in <body>: the home page is filled by `seo.home()` at render time (removed by the app, which shows the same data), other pages by the functions
  (`section()` in functions/_faq.js); the app moves it to the bottom (`SEO_ROUTE`), on stock pages inside `#page`. Text must stay visible to people and equal to what crawlers get (no cloaking). Stock pages: dated summary,
  questions answered from the data, statements by year, similar companies. FAQPage/Article JSON-LD uses the same words as the page. `"q"` in bot/evidence.json = the question shown on /signal-scorecard.
  dashboard.render escapes `href="${` in the page's code (crawlers took it for links). docs/llms.txt: update when sections change. New page /oversold-stocks (route screener/oversold, menu Invest), same tested rule, with its record.
  Owner to do: Bing Webmaster Tools, check Cloudflare "Block AI bots" stays off, get mentions elsewhere.
- 2026-12-12: **Coin prices = Hyperliquid, 1:1** (owner: "crypto being 1:1 with real pricing on hyperliquid"). Charts open on the Hyperliquid perp (setting "m: 2" in cc-lc-v1 resets old "spot" defaults; Coinbase spot is a switch and the
  fallback for coins Hyperliquid doesn't list). The crypto table and every other BTC/ETH/... on the site (`coinSync()` -> `CCX.live`) use the mark price from the per-coin `activeAssetCtx` channel: pushed every second; `allMids` only
  comes every ~12 s, don't use it. `useCtx()` shares one subscription per coin. `hlDec()` = Hyperliquid's rounding. Coin key stats/technicals/1Y compare come from Hyperliquid daily candles (`CCX.hist`). Checked: 601 of 601 hourly candles
  identical on BTC, SOL, DOGE, PEPE. Market caps, volumes and 7-day moves in the table are still CoinGecko (Hyperliquid has none for the whole market).
  Stocks: `liveBar()` moves the newest candle with each live quote (15 s in market hours); /api/quote now sends open/high/low/vol/tz; chart cache 30 s intraday, 5 min daily; prices under $1 keep 6 significant digits.
- 2026-12-12: **Government Contractors page** `#gov` = /government-contractors (menu Invest, command GOV; owner asked for defense/government stocks and funds, "test then potentially build"). Test first: buying after a contract win
  has no reliable edge (research/RESULTS.md; on the scorecard as "contracts"), so the page is information, not a signal. `bot/contractors.py` -> docs/gov.json once a day from USAspending.gov: contract dollars per listed company for the
  latest 12 months whose defense data are complete (`_window`: they arrive ~90 days late; a fiscal year missing its September showed Lockheed -25% instead of +26%), latest $25M+ actions. Company names -> tickers is a hand-made
  table with ownership dates (`_T`): update it after mergers and spin-offs; national labs are left out on purpose. War.gov posts contracts the same day but blocks automated readers (403): don't work around it.
  Funds tab has a "Defense" category (ITA, XAR, PPA, SHLD).
- 2026-12-12: **Outside review worked through** (owner pasted a long review + roadmap). Bugs found on the way: clusters, insider sales and headlines were only shown for the 10-min run that found them; `seen_accessions` dropped random
  ids; 13F share counts weren't split-adjusted, so CRWD 4:1, APH 2:1, MNST 2:1 looked like billions of buying (`institutions.fix_splits`).
  (1) **Insider Trades** `#insiders` = /insider-buying (INS): docs/insiders.json = one year of buys >= $25K and sales >= $2M. It lives on the `live` branch and IS THE BOT'S MEMORY: never delete it there. First fill: research/backfill_insiders.py (SEC quarterly
  zips + daily filings). `catch_up()` reads the SEC daily index for missed filings. A cluster = 2+ separate officers/directors in 14 days; filings sharing a name count as one (`parties()`, same in the page). Absurd prices are dropped.
  (2) Stock pages: "Insiders, Congress and institutions" from docs/smart/<letter>.json (`bot/smart.py`). (3) Congress: searchable trades with "Reported after". (4) Institutions: most bought/sold from docs/inst/_moves.json.
  (5) Scorecard on the home page + 1/3/5-year columns (bot/evidence_recent.json) + "how" text per test; new test: cluster buys, no edge. (6) Movers show the rule that fired and its kind (company/common/group/clue; `explain_movers` rules).
  (7) Ctrl K / "/" opens a menu (recent stocks, pages); plain words work ("earnings", "nvda insiders"). (8) Backup file for everything in the browser (Portfolio page). (9) About: "How we decide what to show" + Changes: ADD A LINE there when something visible changes.
  **Outbound links**: still none, except SoFi and now links to the ORIGINAL OFFICIAL FILINGS (SEC, House Clerk), which the review asked for. CSV download only for public records, never Yahoo data.
  Not done: Senate (terms of use: owner must decide), alerts, accounts, two-stock comparison page.
- 2026-12-12: **Second outside review worked through** (owner: "once done fix these"). (1) Coins: /stock/SOL-USD opened as a company page (earnings, dividends, "the company is worth"). `s/X-USD` now becomes the coin page `c/X`, whose address is
  /stock/X-USD; functions/stock/[sym].js has its own wording for coins. (2) Quotes say "real-time" or "delayed N min" from Yahoo's own fields (`dly`, `src` in /api/quote; `qDelay()`). (3) Stock charts: MACD, Bollinger Bands, trend lines and price
  levels, saved per ticker in localStorage "cc-draw-v1" (also in the backup file). (4) **SEC filings & IPOs** `#filings` (/activist-stakes, /8-k-filings, /ipo-calendar): `bot/filings.py` -> docs/filings.json. Like insiders.json it lives on `live` and is the
  bot's memory: never delete it there. 8-K 30 days, 13D/13G 180 days, IPOs from Nasdaq. 8-K item wording: K8 in filings.py and in the page (keep equal). (5) **Options**: `bot/options.py` (once a day after the close, 90 names) -> docs/options.json for
  `#options` (/options-activity); `functions/api/options.js` for the chain on stock pages, loaded only when scrolled near. Contracts more than 5% in the money are left out of "above open interest" (mostly exercise and arbitrage trades). Never call a busy contract
  bullish or bearish: the data doesn't show buyer or seller. (6) **Rule tester** `#tester` (/strategy-tester), `docs/tester.js` (bump ?v= in rtLoad()): 6 rules on any ticker, full history via /api/chart r=all; signals trade at the NEXT close, costs included.
  Checked against an independent pandas version: 18 of 18 runs equal.
  Not done, owner must decide: Senate trades (terms of use), accounts/alerts/email (needs a service), public API (Yahoo data can't be redistributed; public records could), comments. Not free anywhere: call transcripts, licensed real-time quotes.
- 2026-12-13: **Ticket list from a third review (CC-001 to CC-030).** (1) `dashboard.split()`: index.html is now ~28 KB (was 1.2 MB): header, this page's own text (`#seo`), footer. The app's sections, code, styles and data are app.js, app.css and data.js on the `live`
  branch, asked for with ?v=<content hash>. Template markers `<!--VIEWS-->` and `<!--PAGE-->` mark what moves out: keep them. A new live file must be in _live.js, _routes.json AND the publish list. When a change needs both new functions and new bot output, push the
  functions first and wait for the deploy. (2) The screener page has its 100 largest stocks in the HTML. (3) Real addresses: /savings /portfolio /watchlist /sectors /leaderboards /world-markets; old # links still work. Links like /signal-scorecard#evidence/<id> open that result.
  (4) Names: no more 30-46 character cuts; `congress.canonical()` merges spellings of one member; `institutions.tidy()`; "Bank of America" had been matched to Bank of NOVA SCOTIA's 13F (now `GENERIC` + 60% word match, and pinned).
  (5) Oversold leads with the scorecard verdict. Fund screener has filters. Tables carry an "Updated" time.
  Claims in the review that were WRONG, checked at the source, nothing to fix: HON and FDX contract totals differ ($894,780,604 and $894,815,498); Micron's EPS estimate of $38 is right (last quarter $33.42); Anthropic (ANT) has been listed since 2026-11-19; Apple HomeView is a real product (Oct 2026);
  T. Rowe Price and Mitsubishi UFJ entries are separate SEC filers. The `agent:` meta tags are not ours: Cloudflare's AI Search feature adds them (owner can switch it off in the Cloudflare dashboard).
  Open: contact address for error reports (owner must choose one).
- 2026-12-13: **Senate trades added. The owner approved accepting the Senate site's terms** (asked, answered yes). This replaces the 2026-12-10 "Senate eFD is excluded" entry. `bot/senate.py`: accepts the agreement form each session, reads senators' and former senators' periodic reports, at most
  once an hour, 1 s between requests. THE TERMS (5 U.S.C. 13107): no commercial use other than by news and communications media for dissemination to the general public; no credit ratings; no soliciting money; civil penalty possible. So: keep these trades free for everyone, never behind a paywall
  or sold as data, and get legal advice before charging for anything that includes them. If the site starts refusing us, stop and tell the owner; no workarounds. Only asset type "Stock" counts (options, bonds and structured notes would be misread); about 1 report in 10 is a paper scan and can't be read.
  Two years were loaded into data/congress_history.json. The scorecard's Congress test covers House trades only. Never write that a late report broke the law: extensions exist.

- 2026-12-13: **Stock pages: Summary, trend, signal-to-noise, S&P 500 comparison, options note** (from a fourth pasted review: its priorities 1 and 2). All maths in `docs/stockread.js` (bump ?v= in rdLoad()), from dividend-adjusted daily closes (`a` in /api/chart r=2y). S/N = return / (daily sd x sqrt(days)).
  Trend = slope of 13 weeks of log prices / its random-walk standard error sd*sqrt(6/(5n)); the change is that slope week by week, turning points need half a unit of noise. Checked: 50 tickers equal to a separate Python version, random walks score 33% above 1, labels change on ~2% of days.
  Options note: `/api/options?s=X&n=1` works out implied volatility itself (Yahoo's own figure is ~2 points too high over a weekend) for the monthly expiry nearest 30 days; nothing is shown when quotes are missing or wide. It must not say "still": no options history is kept. These labels describe the past; never present them as signals, and keep the Scorecard link.
  "Technical snapshot" no longer gives its own trend verdict, so a page can't disagree with itself. Left out on purpose (the review said later): correlation matrix, support/resistance counts, percentile charts, options regimes.
- 2026-12-13: **Accuracy audit and money tests** (owner: "verify accuracy ... determine how we can make money"). Random samples from the live site vs the source: 30/30 Form 4s, 30/30 13D/Gs, 25/25 House PDFs, 10/10 closing prices vs Nasdaq, coins within 0.02% of Coinbase/Kraken, Treasury yields equal. Scorecard: earnings surprises and trend labels tested, no edge (research/RESULTS.md).
  The Senate site answered 403 to the owner's PC after about 900 page loads on Dec 12-13; the GitHub runs still work. Don't load it from the PC again. The bot now stops at the first 401/403/429 and waits a day.
- 2026-12-13: **Signals now, Earnings reactions, Public flow** (from a pasted "highest-potential differentiators" list). `bot/flow.py` -> docs/flow.json, drawn by `docs/flow.js` (bump ?v= in flLoad()). `#now` /signals-now: what is firing, last 4 weeks and last 6 months per signal (bought at the first close after it is public,
  minus the average S&P 500 stock), next to the Scorecard verdict. `#react` /earnings-reactions. `#flow` /public-flow: buying vs. the closest company in the same industry, concentration, and /disclosure-delays. /failed-signals = the Scorecard filtered to "No edge".
  `bot/reactions.py` keeps docs/earnings_hist.json on `live`. It IS THE BOT'S MEMORY (never delete it there; not served): up to 16 reports per S&P 500 company, and the move options priced in before a report, recorded only from 2026-12-14 on because free sources keep no history.
  Stock pages: one line on which way insiders (90 days, planned sales left out), Congress (180 days) and large managers (last 13F quarter) leaned, plus the reaction table. Wording rule: say what they DID; never "supportive" or "bullish", because copying them showed no edge. Fewer than 5 cases = no figure.
  Purchases over $25M and 10%-owner funds are left out of the comparison (mostly share offerings). RSI(2) and chart setups have few past months because only one year of closes is loaded.
  Owner decisions still open: weekly email sign-up, public contact address, alerts/accounts.
- 2026-12-13: **Crypto tab: every top-100 coin has a price feed and a chart** (owner: "fix the crypto tab, allow for current pricing and charting"). The big coins worked; 19 of 71 regular coins were on neither Hyperliquid nor Coinbase (PI, OKB, KCS...): prices up to 2 minutes old, some without a chart.
  Source order in docs/coinchart.js (?v=3): Hyperliquid -> Coinbase -> Gate.io spot (CORS open; pairs under $20K a day are skipped as too thin) -> CoinGecko (asked once a minute, approximate candles, few requests allowed, history kept 15 min) -> on coin pages the Yahoo chart.
  A source that fails hands over to the next. When a network blocks WebSockets, prices are asked for every 15 s instead of freezing. "Chart another coin" list on the tab. KuCoin and MEXC don't allow browser requests; Bybit answers 403.
- 2026-12-13: **IPO calendar: companies waiting to go public** (owner: "No IPO dates are set right now. fix this"). Nasdaq's calendar really was empty: it only lists dated deals. `bot/ipos.py` (every 3 h, inside filings.run) reads the cover page of each newest S-1/F-1 (price range, shares, ticker, exchange), 8-A12B (registered with an exchange),
  424B/RW (priced/withdrawn: removed) and NYSE's public calendar (expected week). Stored in filings.json: ipo.pend + ipod (cover pages already read). SPAC = $10 units. Checked by hand: 36 of 36 prices and share counts against the prospectus text after one fix. ETFs, resales and companies already trading (incl. OTC) are left out.
- 2026-12-13: **Crypto easier to find** (owner: "why cant i find the crypto ... not showing all the major coins"; all were there, but the list sat two phone screens down, 8 hand-picked coins on top, Crypto hidden under Invest). Now: own top-level menu item, 16 major coins on top by market value, the full list right under the chart with a live clock, USDT and USDC always listed,
  30 rows on phones, and the stock-market status line is hidden on this page ("Market closed" made live prices look old). Keep the list above the trend card, totals and movers.
- 2026-12-13: **World markets page rebuilt** (owner: "world indexes looks vibe coded ... more dates and metrics"). `bot/world.py` -> docs/world.json (hourly; on `live`), drawn by `docs/world.js` (bump ?v= in wmLoad()): 39 indexes + 3 world funds, 12 exchange rates, 11 commodities; 1 day to 5 years, local currency or U.S. dollars,
  trend and risk figures, comparison chart, Treasury yield changes in basis points (`curve.back`). 325 of 325 returns equal a separate calculation. Yahoo's history is sometimes wrong for the session before the newest (India, New Zealand, Johannesburg): the previous close from the quote is used there. DAX, Bovespa, OBX and NZX 50 include dividends; the page says so.
- 2026-12-13: **Search and coin list** (owner: "cannot find init-usdc perp", "not all of the cryptos are shown"). Search and the Crypto page only knew the top 100 coins. `crypto.perps()` (payload "perps", data/perps.json): every perp on Hyperliquid's main exchange, also by pair name ("INIT-USDC", "kPEPE"; `qPair()`); `crypto.more()` -> docs/coins.json: the 1,000 largest coins
  (one ticker = the largest coin), loaded by `moreCoins()`. Coins marked x don't open a Gate.io feed in the list (too many streams), only on their own page. Hyperliquid's builder markets (xyz: stocks, commodities) are not listed.
- 2026-12-13: **Home page: recap + heatmaps on top** (owner: "big heatmap crypto, stock on homepage, too much wording on top, maybe just small recap"). `.recap` shows only the brief's first sentence; the rest is behind "Full brief" (#brief-rest). `homeHeat()` draws both maps; live quotes only for the 100 largest stocks + coins Hyperliquid streams, to stay within the free request limit.
- 2026-12-13: **Scoreboard on the home page** (owner: "S&P 500 stock market style or scores style, green for up, red for down ... futures like soybeans corn eggs milk"). `bot/board.py` (payload "board", data/board.json keeps the last good values): index futures, 24 largest stocks, commodities, farm futures, and BLS average grocery prices (monthly, one request a day).
  Eggs have no futures market, so they come from BLS. Yahoo's quotes for coffee, cocoa, sugar, cotton and orange juice often say 0.00%: those tiles use daily closes.
- 2026-12-13: **Big gain candles** (owner: filter for coins after a big gain candle). `crypto._big_candles()` once an hour (about 90 requests to Hyperliquid, paced 1 per second): perps with $250K+ daily volume whose hourly candle closed 5%+ above its open in the last 24 hours. Tab "Big gain candles" on the Crypto page; the hour that is running is added in the browser.
  Backtest (research/backtest_big_candle.py, 919 Binance perps incl. delisted, Dec 2023 to Nov 2026, real funding): no edge. Short 24 h after a +10% hour = -0.44% per trade, 62% won, 8,268 trades; buying lost too. On the Scorecard as "bigcandle". Show the list as information, never as a signal.
- 2026-12-13: Coin list: CoinGecko refuses four pages in a row from GitHub (HTTP 429), so `crypto.more()` fetches ONE page of 250 per data run, in rotation ("at" in coins.json). Tokenized stocks are left out, so about 900 coins remain of the 1,000 largest. The home page now asks live quotes for the 60 largest stocks (was 100).
- 2026-12-13: **What markets expect** `#calendar/expect` = /market-expectations (command FED; owner said yes to a prediction-market section limited to money topics). **Don't use Kalshi or Polymarket data**: Kalshi's developer agreement allows the API only for a member's own trading and bars storing or sharing data; Polymarket's terms bar automated
  collection and market data distributors. Same answers instead from `bot/expect.py` (payload "expect", data/expect.json, hourly): Fed odds from 30-day fed funds futures + the New York Fed's rate, price ranges from option prices (smile fit, checked against an exact Black-Scholes case). Options are only re-read 10:00-16:30 ET on weekdays.
- 2026-12-13: **Methods backtest** (owner: "backtest anything to see what methods are profitable"): research/backtest_methods.py, about 40 rules; eight added to the Scorecard. Nothing reliably beat holding the S&P 500; the 10-month trend rule and stock/bond/gold mixes cut the worst drop by more than half.
- 2026-12-13: **Hyperliquid referral link** (added at the owner's request): labeled box under the coin list on /crypto, the second allowed paid outbound link. `functions/api/partner.js` sends the link only outside the US, Canada, the UK and sanctioned places; unknown country = hidden. Keep that check, the disclosure and the leverage warning. Don't put the link in the page source, SEO text or llms.txt, where US visitors would get it.
- 2026-12-14: **Congress lateness labels** (owner's pasted roadmap: section 1, "make filing status clearer"; its section 6, API/alerts/power mode, was dropped by the owner). Reports after more than 45 days also say "N days past the usual 45" (`lagTxt`/`lagLine` in the template, `lag()` in seo.py);
  a trade date later than the filing date (3 in two years, mistakes in the filings) shows "Date error". Keep the neutral wording: extensions exist. Senate trades from the same roadmap were already live since 2026-12-13; README corrected.
- 2026-12-14: **Site put back to its 7 AM version** (owner: "go back to the old site ... the one from this morning like 7 AM"). Only one code change had gone out since: 90e21a13 (Congress late-report labels, 8:09 AM), reverted. Do not bring it back without asking.
- 2026-12-14: **Layout fixes only** (owner: "look again fix what does not look right"); the late-report labels stay out. `.mini` tables: th and td share side padding (headers used to sit 8px off); `tmTile` shrinks or hides a percentage that doesn't fit; the option chain has separate Calls/Puts headings for phones (`.om`);
  seo.py `company()` / `asset()`: no more ALL-CAPS or blank company names in the text pages. The big grey boxes in quick screenshots are just the loading state: wait longer before judging a page.
- 2026-12-14: **28% of House trades had never been read** (found by the new daily check). `congress.ROW` needed text on the same line before "(TICKER)"; long names push the ticker to its own line, and a page end can cut a trade in two (`joined()`). 10,433 of 10,433 now match a second, separate reading.
  data/congress_history.json was rebuilt from all 1,050 House reports (8,764 -> 11,674 trades); `congress_v` = 2 in state.json refreshes the running list once. Congress tests run again: still no edge. Paper reports (144 of 1,050) are scans and stay missing.
- 2026-12-14: **Second roadmap** (owner pasted it: "fix do what you need to calculate scrape whatever you need"). Built:
  `bot/together.py` -> together.json (page #together = /moving-together, command TOG), alerts.json, people.json. The lean rules are the same as `flowLine()` in the template: change both or neither. Scorecard row "together" and `research/regimes.py` (bot/evidence_regimes.json, "Does the market matter?" on the scorecard): no edge in any kind of market except oversold stocks.
  `bot/verify.py` -> check.json (page #check = /data-check, command CHECK), once a day after 5 PM ET. It must not import from the modules it checks. It never samples the Senate's site. Nasdaq's prices are not published, only how many agree.
  Corrections: insiders.json has two new columns, `am` (corrected, Form 4/A) and `ts` (time the SEC accepted it); `correct()` replaces the old row. A change of COLS throws the year of history away unless load_log converts it: see how it was done. bot/form4_seed.json is only for that one conversion and can be deleted once live insiders.json has 15 columns.
  Filters on the Insider and Congress pages live in the address (`keepLink`, `fltQ`/`fltP`), with CSV/JSON/link/save (`xbar`). THEMES = groups that aren't a sector; the AI list is kept by hand. `qPlain()` turns plain words into those filters. Home page layout: `data-m` + HM_Z (cc-home-v1). Alerts: cc-alerts-v1, matched in the browser, work only while a tab is open. docs/together.js is loaded with ?v= (bump it in tgLoad()).
  Not built: a public API (the owner dropped it on 2026-12-14; the exports and the JSON files cover it), alerts with the site closed (needs a server that knows the watchlist).
- 2026-12-14: **Short "page not found" after a publish** fixed (seen on /data-check and /insider-buying): GitHub sometimes refuses the lookup of the `live` branch for some seconds, and then every page fell back to docs/. `liveSha()` now keeps the last known commit (cached a day) for that case. A new file can also be missing for a moment. `liveFile()` then asks jsDelivr (same commit) and GitHub once more, and section pages (`known` in _page.js) fall back to the plain app page instead of a 404.
- 2026-12-14: **Green in a row** (owner: show consecutive green candles for crypto + backtest what happens after 3 in a row or a quick 2% gain). Crypto tab "Green in a row" (`cxGreen`, `grRow`, `cxGreenLoad` in the template; `CCX.runs()` in docs/coinchart.js, ?v=6): the visitor's browser reads the last 40 candles of the 40 busiest Hyperliquid perps
  (5m/15m/1h; ~50 such requests a minute are allowed per visitor, so 4 at a time, cached 90 s, stops on 429). Only closed candles count. Test: research/backtest_green_run.py -> bot/evidence_green.json (payload evidence.green) + Scorecard "greenrun":
  lower later 52-60% of the time vs 50-53% at any moment, but the average change is the same, so no edge for a short. Show the list as information, never as a signal.

- 2026-12-15: **Momentum list + three crypto tests on the Scorecard** (owner: "add to my site" after the research below). `crypto._momentum()` once a UTC day: 70 daily Hyperliquid candles for each perp with $1M+ volume today (~60 requests,
  1 per second) -> 11th field of each perps row [28-day %, 14-day %, 30-day avg daily volume $, days, last close]. Crypto tab "Momentum" (`cxMom`): perps with $5M+ 30-day volume and 60+ days, top/bottom fifth marked.
  Research (RESULTS_CRYPTO.md): weekly 28-day momentum long-short +21%/yr 2023-2026, checked by two separate programs, but fragile (one day late +11%, coin-weeks capped at +-50% +5%) -> Scorecard "cxmomentum" = mixed.
  "tpsl" (5,920 entry x take-profit x stop combos on 1-minute candles: none in both years) and "candlescreen" (1,932 screens: winners at chance level) = no edge. Show the list as information, never as a signal.
- 2026-12-15: **"Short setup (tested)"** button in the Crypto tab's Green in a row list (owner said "ok" to the offer): 1-hour candles, 172 per coin (`CCX.runs(iv, syms, n)`, coinchart.js ?v=7), coins below the average of their last 168 hourly closes with 3+ green hours in a row; "New" = the 3rd just closed.
  Record on the Scorecard as "shortsetup" (mixed): research/short_candidate.py, +0.30%/trade on 40 coins 2020-2026 (6 of 7 years), +0.26% on 840 coins 2024-2026, chosen from 1,584 combinations, t ~1.5-1.7.
  No target or stop prices on the page on purpose: information, not a trade call. The owner only wants to short; research for that is in RESULTS_CRYPTO.md ("Short only", "Short-only grid", "Market filters for shorts").
- 2026-12-15: **Product spec pasted by the owner (Scorecard as hero, lag badges, Senate, palette, cross-links, mobile, watchlist, data depth).** Most of it was already live (Senate since 12-13, Moving Together, palette, watchlist events, contracts, earnings reactions, 13F pairing).
  Built: Scorecard as its own top-level menu item (data-g "evidence"); each row opens (click anywhere) to Rule / Sample / Measured as / How it was tested; `EV_RT` maps 8 tests to the closest Rule Tester setup, with a line saying how close it is.
  `LAG` map in the template = source + reporting delay line (#vlag) under the page heading for Congress, insiders, 13F, contracts, filings, options, screener, crypto, etc. Keep it true when a source changes. Status words stay plain text (Held up / Mixed / No edge), not pills (design v5).
- 2026-12-16: **"Less AI-like" pass + fresher data** (owner: "fix all"). Removed card-level disclaimers (analyst targets, "not a forecast", "not financial advice" on tables; the About page and Scorecard keep them). Stock-page Summary prose hidden (`rc.hidden = true` in pgRead; the trend card shows the same facts as numbers).
  Section links show plain names (codes GP/DES/... still work in search; `.fkeys a b` hidden), no "US Equity" label. Page subtitles (VHEAD second item) only shown on the home page (date). `LAG` = one short "Source: ..." line. Notes longer than one line are clipped to one line, click opens (`noteClip`, MutationObserver).
  Open stock page: price every 5 s 4 AM-8 PM ET weekdays (`/api/quote?s=X&f=1`, edge cache 5 s for that form). Data runs every 5 min (cron/worker.js, deployed with wrangler from a Node download in the scratchpad; runs take 2-4 min, concurrency group queues one).
  Real-time licensed stock prices still need a paid data license; Yahoo marks some stocks "delayed 15 min".
- 2026-12-17: **Small review fixes** (owner: "look at my site" then "do it"). seo.home(): "Latest insider buying" was in signal-rank order (huge_buys = rank_buys) and one insider filled 7 of 8 rows; now one row per insider+stock (latest date, total, "(N buys)"), newest first. "no clear driver..." shown as "–" in the movers' text table. Screener "100 measures" -> 114 (same as the menu). Logo links to / (was #); footer About links are /about#about/<part> (were bare #about/..., broken without JS and on other addresses). `_middleware.js`: app.js/app.css/data.js with ?v= are cached a year (was a day); without ?v= still a day. SoFi menu item left as is: it opens /savings, which carries the "Sponsored · referral" label.
- 2026-12-17: **Verified Signals: "No edge" results are off the site** (owner: "take off the no edge signals ... do verified signals"). This REPLACES the 2026-12-12 niche rule "publish whether signals work, failures included" for what the site shows. `main.verified()` drops items with v "none" from the payload (and their rows in evidence_regimes); bot/evidence.json, research/ and RESULTS*.md keep them, so keep adding every test there with its true verdict. The site shows held + mixed only: Scorecard renamed "Verified Signals" (menu, home card, page heading, SEO title; address stays /signal-scorecard), filter buttons Held up / Mixed only, /failed-signals removed (301 to /signal-scorecard in functions/[section].js; FAIL command gone). Removed no-edge notes and links: cluster buys (Insider page), flowLine "copying them hasn't beaten the market", stock-page trend-label note, government-contract test card, Congress "does copying work", Green in a row scorecard link, insider SEO note, Moving Together test sentence. Stock-page oversold check shows only setups with an edge (t >= 2.5). Don't bring no-edge results back onto pages without asking the owner.
- 2026-12-17: **Professional wording** (owner: "less AI like, use financial terms, helpful for hedge funds/professionals"). `bot/brief.py` regular brief now in desk shorthand: SPX/INDU/RTY, UST 10Y in bp, DXY, WTI, VIX change in vol points, implied minus SPX 20-day realized ("implied premium/discount"), sigma of the largest cross-asset move;
  new `_internals()`: A/D, % of constituents above the 200-day MA, # within 1% of the 52-week high, average constituent return vs index ("narrow leadership"/"broad participation" at a 0.5-point gap). Sections: Bottom line, Equities, Rates/FX/commodities, Volatility, Single names, Disclosed flows, Digital assets, Calendar.
  Pre-market: ES/NQ/YM/RTY, "cons."/"prior". Template column/heading renames: Disclosure lag, YTD, Expense ratio, 5Y ann., % of revenue, Total P&L, SPX regime, 13F changes, 13D/13G, 8-K filings, IPO pipeline (S-1/F-1), Market-implied expectations.
- 2026-12-18: **Quant-style factor screen for shorts** (owner: "back test methods like a hedgefund quant to find entry points"). research/quant_ic.py (rank IC of 24 signals, train/test, one-day-late check, decile short books, composite, Deflated Sharpe) and quant_stop.py (hourly stops).
  High-volatility / MAX / young coins rank worse next week (t -5 to -7 in both halves) but shorting them loses money even with stops (right tail). Details in research/RESULTS_CRYPTO.md. Nothing changed on the site.
- 2026-12-18: **Event-driven short methods** (owner: "find other methods"): research/quant_events.py, 7 methods / 36 versions (new listings, BTC lead-lag, relative weakness, funding settlement, day of week, blow-off exhaustion, breakdowns), each vs random shorts at the same hour. None held in both halves. Nothing changed on the site.
- 2026-12-18: **Deep quant screen** (owner: "look at all variables a quant fund would check ... dig really deep"): research/quant_deep.py, 89 features x 3 horizons, discovery 2024 / validation 2025 / holdout 2026, BH-FDR, equal/inverse-vol/vol-neutral short books, walk-forward gradient-boosted trees + ridge, 16 market-timing variables.
  Ranks are predictable (one volatility/lottery factor, ML IC t 7.6 in 2026) but no short-only book beat shorting everything; market timing nothing. Long low-vol / short high-vol is the untested way to use it (needs a long leg). Nothing changed on the site.
- 2026-12-19: **"Guaranteed profit" check** (owner: "look at guaranteed profit ways on there", i.e. Hyperliquid): research/hl_arb.py. Cross-exchange funding spread (short HL / long Binance) +16.7% (2024) -> +3.3% (2026) of notional, ~half on capital; HLP vault +79% / +19% / +10% (2024/25/26), worst drawdown -5.8%. None risk-free; 2026 yields near cash. Positioning/order-flow research running (research/bn_fetch_flow.py, quant_flow.py; data in ~/research-data/bn_flow, not in the repo).
- 2026-12-19: **Positioning/order-flow research** (owner: "keep looking"): 344k coin-days of Binance open interest, long/short ratios, taker flow, basis (data in ~/research-data/bn_flow, not in the repo). Taker ratio, OI/volume and crowded-long (OI up + price up) predict ranks through 2026, but no short book or crowded-long event beat random shorts (median wins, squeezes decide the average). Details in research/RESULTS_CRYPTO.md.
- 2026-12-19: **Hyperliquid top accounts studied** (owner: "people who made 300 mil, determine what they are doing"): research/hl_whales.py (public leaderboard + info API, top 60 winners + 20 losers; cache in ~/research-data/hl_whales). Half the top-60 profit = spot holdings (HYPE airdrop); perp winners = a few huge leveraged bets (same profile as the biggest losers) or market makers on $70-310B volume; median 87% maker fills.
- 2026-12-19: **Stock perps tested** (owner: "maybe we can use the stock perps"): research/xyz_gap.py, 38 US stock perps May-Dec 2026. Off-hours perp moves don't overshoot (weekend rises continue into Monday), shorts after rises lose after the 0.24% round trip. research/xyz_data refreshed (older candles merged).
- 2026-12-19: **Data catalog for backtests** (owner: "figure out how to get the data to backtest certain strategies"): research/DATA.md (what's on this PC, free sources by strategy, paid options, checks). New research/bn_fetch_ticks.py: Binance aggTrades -> 1-second bars for limit-order fill tests (checked: equals the hourly candles). Hyperliquid's own L2/fill archive is AWS requester-pays (owner decision).
- 2026-12-19: **Pasted "automated yield" ideas tested** (research/paste_strats.py): HL spot+perp carry always-on HYPE ~+10%/yr on capital (BTC/ETH ~3.5%, near T-bills); the pasted funding-threshold entry rule was worse. Spot grid re-centered: BTC/ETH beat 50/50 hold with smaller drops, SOL far worse, 2026 negative. RSI(2) dip rule on SPY/QQQ/GLD: lower return than holding, much smaller drops.
- 2026-12-19: **"Which strategy makes money today"** (research/today.py, live snapshot in ~/research-data/today): BTC 25% below 50-day avg after -44% in 90 days. Carry on HL ~3.5-4.5% on capital (~T-bill), PURR carry higher but thin; grid has no regime signal; BTC trend rule = cash; after 20%+ stretches below the 50-day BTC bounced slightly more often (22 episodes).
- 2026-12-19: **Funding tab on the Crypto page** (owner: "add funding rates to the site", then "OK add it"). `cxFund`, `cxFundLoad`, `cxFund7`, `hlInfo` in the template: the visitor's browser asks Hyperliquid for spotMetaAndAssetCtxs + predictedFundings (cached 60 s) and, for the 12 perps with the most open interest, 7 days of fundingHistory (400 ms apart, localStorage "cc-fund7-v1", 30 min).
  Columns: funding 1h, yearly at this rate, 7-day avg, Binance/Bybit predicted (per hour x 8760), open interest, volume, Hyperliquid spot pair (same token only: spot price within 20% of Hyperliquid's own perp mark, NOT CX.perp's p, which can be another coin's live quote with the same ticker). Filters: all / spot on Hyperliquid / negative.
  "How long funding lasted" table = research/today.py persistence buckets (15 coins 2023-2026). Information, not a signal; no "best carry" picks or yield promises (thin markets like PURR).
- 2026-12-19: **Empty boxes fixed** (owner: "Crypto headlines: No new crypto headlines ... check other pages"). (1) Crypto headlines only listed stories new in THAT run (runs are 5 min apart): `news.fetch` now keeps a 3-day log for every feed key (`crypto_news_log`), like the stock headlines. CoinDesk's feed answers 429 at times; Cointelegraph + Decrypt carry it.
  (2) Calendar (earnings, ex-dividends, economy) was EMPTY for every day: api.nasdaq.com now hangs on requests without an Accept-Language header (every call timed out, adding minutes to each data run). Added to calendar_data.HDR and filings.HDR (IPO calendar). Page sweep of 35 addresses on the live site found no other empty data boxes.
- 2026-12-19: **SEO task list (owner pasted GSC notes: 4.35K impressions, 9 clicks, avg position 15.6).** Done: every title <= 60 chars and description <= 155 (`seo.fit()` adds " | Capital Circuit" only where it fits; `seo.clip()`; `TITLES` = hand-written section titles; stock/fund/coin titles in functions/stock/[sym].js `fitT`, company suffixes like "Corporation" dropped from titles only). 343 pages: 0 too long, 0 duplicates.
  Institution pages: entity first ("Baupost Group LLC 13F Holdings (Q3 2026)"), dated description with top holdings + biggest buy, Organization JSON-LD (`org`), noindex + out of the sitemap when < 5 holdings (`noindex`, robots meta rewritten in _page.js). Sitemap lastmod for stock pages = the trading session. Stock pages of contractors link to /government-contractors (rank, dollars, share of sales).
  **13F thousands bug**: some filers still report values in thousands (`institutions._thousands`, median price / value-per-share ~1000); 9 pages were 1000x too small (T. Rowe Price $990M instead of ~$990B, Baupost, LSV, Cohen & Steers, Acadian...). `_scale()` fixes new builds; saved pages in thousands get acc=None and rebuild on the next runs.
  Already in place before: canonical on every page, BreadcrumbList + WebPage JSON-LD, FAQPage only with visible Q&A, robots.txt (only /api/ blocked) + sitemap reference, footer About/Privacy/Disclaimer, "Updated" stamps, sources on each page.
  Owner to do: GSC exports (not-indexed lists), saved query filter, weekly CTR tracking, submit sitemap, Rich Results Test, Core Web Vitals report. Owner decisions: contact address; author bylines (a real person + bio; never invented credentials); analytics (GA4 would need a new line in the About page Privacy list, which names every third party the browser contacts, and likely a cookie notice).
- 2026-12-20: **Screener: plain-English box + CSV** (owner pasted a "what makes a screener stand out" list + "fix for my site"; most of it already existed: Congress/insider fields, share links, saved screens without an account, presets, updated time, phone layout).
  docs/screener.js `ask()`: rules only (no AI: instant, free, predictable): size words, sectors (SECT aliases -> real sector names), WORDS phrases, "<metric> over/under N" (NAMES), "up/down N% today/this week/month/year", "under $N".
  Applies as you type (450 ms) or on Enter; the line under it says what was understood and which words were ignored. CSV = current results and columns, raw numbers. screener.js ?v=8.
  CSV note: prices come from Yahoo (no redistribution); the owner was told and decides whether CSV stays.
- 2026-12-20: **Coin pages "Available once the site is served by Cloudflare"** (owner saw it on USELESS). Cause: coinHist() only used exchange history of 366+ days, then fell back to Yahoo, which doesn't list newer coins (USELESS on Hyperliquid since 2026-09-08). Now: history of 20+ days is used when Yahoo has nothing (`short` flag; label "Range since <date> (N days of history)"); the wrong message is gone (fallback key stats from PERP/allCoins + "Try again"). #c/kPEPE opens PEPE (perps are stored without the k, price per coin).
- 2026-12-20: **Ready-made screen pages** (owner: "yes" to search-visible pages per screen). bot/seo.py SCREENS (15: Congress buying, cluster insider buys, insiders buying the dip, big funds adding, most shorted, short interest rising, high dividend, deep value, buybacks, near 52w high/low, momentum, low volatility, quality growth, unusual volume) -> docs/seo/scr-<slug>.json at /stock-screener/<slug> (functions/stock-screener/[[slug]].js, _routes "/stock-screener/*"). Filters use screener.js keys/units; "route" = the app's share-link format, so the page opens the same screen (counts checked equal in the app). Under 5 matches = noindex. Each page: count + date, top 50, "not a recommendation" note linking the scorecard, links to the other screens; hub links on /stock-screener; llms.txt lists them. Route numbers are written as plain integers (3e+08 would turn "+" into a space).
- 2026-12-20: **Crypto + stocks correlation research** (owner: "find correlation between cryptocurrencies maybe stocks and a mix ... backtest"): research/xasset.py, 6 parts (correlation map, QQQ -> crypto, BTC overnight -> COIN/MSTR/MARA, crypto stocks vs BTC residual, walk-forward coin pairs, correlation regime). Stock data ~/research-data/xasset.pkl (Yahoo, research only). Nothing passed in both halves; details in research/RESULTS_CRYPTO.md. Nothing changed on the site.
- 2026-12-20: **Lead-lag deep dive** (owner: "dive deep ... top 50 cryptos on what lags behind ... major stocks ... find an edge"): research/leadlag*.py (IC map, stocks<->crypto with exact timing, cost grid, robustness, rank long/short, 1-minute BTC->alts). Short-term reversal is real in ranks (IC t 3-11 all periods) but no version pays after costs; the short-only "short the 3 biggest 24h outperformers" passed in absolute terms only because alts fell in 2025-26 (vs shorting all top-50: t 1.1; worst coin -196%, drawdown -78%). leadlag.py Part B had a 1-hour timestamp shift (Binance close stamped at hour start); leadlag_b.py is the corrected version. Details in research/RESULTS_CRYPTO.md. Nothing changed on the site.
- 2026-12-21: **Ranked 8-K feed** (owner pasted an "AI Analyst / terminal" plan; asked which parts to build, picked ONLY the ranked 8-K feed. Not chosen: rules-only ask bar, AI ask bar, first-print economic data; public API and closed-site alerts stay dropped since 2026-12-14). All in the page, no bot change: `K8_TIER`/`k8Rank` in the template; order select `fe-o` (default "Each day, most important first", also "Most important, 30 days" and "Newest first"); score = watchlist 100 + tier x10 (4 serious: 1.03/4.02/1.05/3.01/5.01; 3 notable: 4.01/2.06/2.04/1.02/2.05; 2 other deals: 1.01/2.01/2.03/3.02/3.03; 1 routine) + S&P 500 3 + rarer item kind first; "Why here" column says which rule placed it. Never call a 30-day count "rare" (delisting notices are ~170 a month).
- 2026-12-21: **SoFi referral link removed** (owner: the personal referral page shows the owner's name; "remove it for now"). Home right-rail box and the Savings page link gone; /savings stays as a neutral HYSA guide + calculator (no bank named, no APYs), SOFI stock card removed; About text now names only the Hyperliquid referral. Replaces the 2026-12-10/12-11 SoFi entries. Possible replacement (owner to decide): a bank affiliate program via a network (CIT Bank or Ally on CJ Affiliate), which shows no personal name; keep "Sponsored · referral" + rel=sponsored if added.
- 2026-12-22: **Hyperliquid wallet tracker** `#wallet` = /hyperliquid-wallet-tracker (Crypto group; Invest menu, footer, link on the Crypto page, commands WALLET/HLT, pasting a 0x address in search). Owner asked for a tracker like CoinMarketMan's HyperTracker (its app is a JS shell; nothing was copied, our own design). The visitor's browser reads clearinghouseState, spotClearinghouseState, portfolio, userFills (aggregateByTime, Hyperliquid returns up to 2,000) and frontendOpenOrders; refresh every 30 s while open. Completed trades are rebuilt flat-to-flat in `hwTrades()` (positions opened before the oldest fill are left out); win rate is always shown next to average win/loss and the break-even win rate. Recent addresses: localStorage "cc-hlw-v1". Main-exchange perps only (HIP-3/xyz positions need a dex parameter; not shown).
  Leaderboard: `crypto.hl_leaders()` downloads stats-data.hyperliquid.xyz/Mainnet/leaderboard (~40 MB, every listed account) at most hourly and keeps the top 25 per window (payload "hlb", data/hl_leaders.json). Volume 0 = gain from token holdings, labeled so. SEO: seo.py key "hyperliquid-wallet-tracker" (tables + FAQ), functions/hyperliquid-wallet-tracker/[[addr]].js serves /hyperliquid-wallet-tracker/0x... with the main page's canonical (one indexed page; uppercase addresses 301 to lowercase). Never put the owner's own wallet address in the repo.
  Also: Savings menu subtitle no longer says SoFi.
- 2026-12-22: **Wallet tracker: PnL and % return** (owner: "allow for PnL and % profit like the other site"). Chart switch PnL / Return % / Account value. `hwRetS()` = time-weighted return: each history step's PnL change / account value at the step's start, compounded (deposits and withdrawals don't count; Hyperliquid's pnlHistory and accountValueHistory share timestamps). Stats show % next to each PnL window; positions "PnL % of margin" (returnOnEquity); trades "% of size" (net / entry notional); by coin "% of size traded". An account that started near $0 shows a huge all-time % (owner's: +355%): that's the math, not a bug.
- 2026-12-22: **Whale positions** (owner: "on each perp ... biggest positions, % on each side, recent whale positions"). Hyperliquid has no per-coin holder list, so `bot/whales.py` watches the 500 largest accounts by account value with $1M+ volume in 30 days (`crypto.hl_leaders` writes data/hl_whales_list.json with each leaderboard download), reading ~200 clearinghouseStates per run (4 threads, ~15 s, 45 s budget): every wallet about every 15 min. A move = $500K+ change in one wallet's position between two readings (open/add/cut/close/flip), kept 7 days.
  Files are docs/smart/whales.json (served) and docs/smart/_whales_state.json (THE BOT'S MEMORY, don't delete on `live`), in smart/ because that folder is already published: this PC's GitHub login can't push workflow changes (needs `gh auth refresh -s workflow`). Page: coin-page card "Largest Hyperliquid positions" (`pgWhale`: long/short bar, top 10, moves for that coin) and the tracker's "Whale positions" card (`hwWh`: all moves, long vs short by coin). Always say it covers large accounts only, not the whole market; no "smart money" wording, no buy/sell reading.
- 2026-12-23: **Wallet tracker: more detail** (owner: "give more info on the HL tracker"). `hwDays` (daily realized PnL after fees from fills, New York days, bar chart + green/red days, best/worst, streak), `hwExtra`/`hwPages` (userFunding 30 days and userNonFundingLedgerUpdates 90 days; both lists are OLDEST-first and capped at 500 / 2,000 per request, so they are read forward a few pages and labeled partial when the cap is hit; refreshed every 10 min, not every 30 s), `hwFlow` (deposits, withdrawals, transfers to/from other wallets, net added, funding received/paid, funding by coin, spot balances), longs vs shorts in the record, whale summary over all coins in `hwWh`, and a "What these numbers mean" glossary.
  Same day: "Position length" card (`hwHold`: average/median/shortest/longest, winners vs losers, longs vs shorts, table by hold bucket) and an "Open for" column on open positions (time since the opening fill, from `hwTrades().open`), at the owner's request ("average position length").
- 2026-12-22: **Nasdaq's API replaced by Yahoo** (owner: "check my site" then "fix for me"). api.nasdaq.com has timed out on every request from GitHub's servers since 2026-12-17: the Calendar was empty, the scanner's stock list and Nasdaq's IPO lists stood still, and the timeouts added minutes to every data run. The 2026-12-19 Accept-Language fix did NOT solve it. It rejects Cloudflare too (520), so there is no proxy; don't try to disguise the bot.
  Calendar (`calendar_data.py`): earnings + economy from `yf.Calendars`; ex-dividend dates and last year's EPS from the scanner's daily company stats (`scan.one_stats`: xd, pd, dr, ld/ldd, yq/ye; STATS_V 2). A part that fails keeps the last good rows (state["calendar"]). Yahoo gives no economist consensus and no per-payment dividend, so those columns hide when empty. `US_EVENTS` maps Yahoo's short names to readable ones with units: an unmapped US event is left out.
  Scanner list (`scan.universe`): Yahoo's screener, once a day; stocks already listed stay until below half the limits; new SPACs/funds left out. Checked from the home PC against Nasdaq: 21/27 ex-dividend dates, 17/19 earnings dates the same.
  Still Nasdaq only: "Recently priced" and "IPO pipeline" lists (stuck at 2026-12-17; one 8 s try every 6 h) and the price part of the data check. Expected IPOs come from SEC + NYSE and are fine.
- 2026-12-25: **Wallets up $1M+: last 24h** (owner: "can we add this to my site?"). Third tab in the wallet tracker's "Whale positions" card (`hwWin`). `bot/winners.py` vets leaderboard candidates (data/hl_winners_list.json from `crypto.hl_leaders`; head start in bot/hl_winners_seed.json), reads the vetted wallets' positions about every 3 h, compares with ~24 h earlier, logs coins with 3+ wallets moving $25K+ once per UTC day and scores them 24 h later. Files docs/smart/winners.json and docs/smart/_winners_state.json (THE BOT'S MEMORY incl. the live record: don't delete on `live`).
  Basis: research/RESULTS_CRYPTO.md "Following wallets up $1M+": a weak lead (63% vs 54%, 46 cases), not proven. Keep the "could be luck" line visible next to the record; no advice wording. Review the live record after ~50 "mostly selling" cases.
- 2026-12-25: **Long-term traders** tab (owner: "add this to my site please, check the history of the shorting"). Fourth tab in "Whale positions" (`hwLong`). `bot/longterm.py` reads ten fixed wallets on every data run -> docs/smart/longterm.json (last file stays if under 8 answer). List and short history: `bot/hl_longterm.json`; `python3 research/hl_longterm.py` refreshes the history (about 1 min, by hand). The wallets were picked by looking back: keep the "partly built in" line next to the win rates; copying them is untested. Corrected 2026-12-26: Hyperliquid's fills leave out TWAP orders, so shorts with gaps are not counted.
- 2026-12-26: **Tracker navigation + Recent moves** (owner: "make it easier to navigate"). Sections have addresses: `#wallet/whales|coins|winners|long-term|top`, and `#wallet/long-term/traders|moves|coins|shorts` (`HW_SEC`, `HW_LT`, `hwGo`, routed in `hwShow`); shortcut cards `#hw-go`; Back link `#hw-back`. Moves come from positions, not fills (`longterm.moves`), because fills leave out TWAP orders. docs/smart/_longterm_state.json = THE BOT'S MEMORY (don't delete on `live`).
- 2026-12-26: **Savings page removed** at the owner's request (nav, view, calculator, SEO page; /savings redirects home, so it stays in _routes.json). Don't bring it back. **Crypto is a dropdown** in the top bar with every tracker section (owner: "navigation under the crypto tab, or on top"); the tracker's own tab row was dropped because the shortcut cards do the same job.
- 2026-12-26: **Fair test of long-term winners: FAILED**, so nothing was added to the site (research/RESULTS_CRYPTO.md).
- 2026-12-26: **Site check** (owner: "polish it up and fix"): every view at 1280 and 390 px, every non-stock sitemap address plus 25 stock pages: no script errors, overflow or dead pages. Fixed: Yahoo resets an index's change to 0 overnight (open 0), which overwrote the VIX's real change: `api/quote.js` now sends null for that and the bot's figure stays; HEAD requests to section pages returned 404 (`onRequestHead` added); docs/favicon.ico added; changes that round to zero have no sign (`flat`); IPO lists show "not updated since" when Nasdaq has not answered for 2+ days; Crypto column in the footer; the $1M+ wallets tab quotes the full test (55% vs 51%, 495 wallets).
- 2026-12-26: **New positions + real values** (owner: "real signals of new positions by long term holders", and a wallet shown down ~$10B): 0xa822… is a token vault (never traded; Hyperliquid's PnL = its tokens' price), so `hl_leaders` ranks only accounts with volume >= 3x PnL (`"v":2`), wallet pages say "Not a trader" and drop PnL when all-time volume is 0, "Perp PnL all time" added, and the time-weighted % is not shown when a step loses more than its starting balance. `#wallet/long-term` now opens on New positions: 32 holders ("w" + "x" in bot/hl_longterm.json), opened from flat within 45 days, still held, $100K+ (`openings` in bot/longterm.py, seeded by research/hl_openings.py). Copying openings failed the test (519 cases: 50% vs 51% at 7 days, 50% vs 52% at 30): keep that line on the page, no buy/sell wording.
- 2026-12-26: **Sharp whales** (owner: "add these to my site"): `#wallet/sharp` = $500K+ moves in 24 h, netted per wallet and coin, by watched accounts up $1M+ all-time and up over 30 days (`sharp` in bot/whales.py, flag from `hl_leaders` `"v":3`, 4th field of hl_whales_list.json). Information only: tests of following profitable wallets found no proven edge.
- 2026-12-26: Sharp whales shows **what prices did 24 h to 30 days after past trades like these** next to any day (owner asked for "expected return"): measured averages only (bot/hl_sharp_test.json, research/hl_sharp_after.py), never a per-trade forecast, because the test found no edge.
- 2026-12-29: **Hyperliquid outcome markets** `#outcomes` = /hyperliquid-outcomes (Crypto menu, footer, commands OUTCOMES/ODDS; owner: "add HL OUTCOMES sort current odds and how it compares to others polymarket etc"). `bot/outcomes.py` (every data run, 2 requests) -> docs/smart/outcomes.json: games (2-way and soccer 3-way), season winners, the Fed decision, crypto above/touch questions. Price = markPx: midPx is 0.5 whenever a book is empty or very wide; "thin" = no usable book (`_thin`, same rule in the page's `ocTh`). The page (`ocShow`/`ocDraw`) refreshes marks from spotMetaAndAssetCtxs every 30 s; Crypto tab lists one market per question (busiest), none thin or under $100/24h. Fed row compared with fed funds futures (data/expect.json `step`).
  **Polymarket/Kalshi NOT shown**: asked again, the owner chose "HL only + Fed" (their terms bar sharing the data; the 2026-12-13 rule stands). Sportsbooks (owner asked next): The Odds API's terms allow showing its odds on a website incl. commercial (no resale as a data feed); code is ready in outcomes.py (`_odds`, `_match`: median no-vig chance over U.S. books, teams paired by words, cache docs/smart/_odds_cache.json, ODDS_EVERY_MIN default 720, only leagues with a game in the next 3 days) and the page shows "Sportsbooks" + "Hyperliquid minus books" columns when a game has `bk`. Needs: owner's free key as secret ODDS_API_KEY AND the env line `ODDS_API_KEY: ${{ secrets.ODDS_API_KEY }}` in heartbeat.yml (this PC's login can't push workflow files until `gh auth refresh -s workflow`). Free plan = 500 credits/month: 1 credit per league per read, so the default 720 (twice a day, ~360 a month for 6 leagues) fits the free plan; the $30 plan (20K) allows ~every 15 min.
- 2026-12-26: **Hyperliquid strategy tests** (owner's pasted research plan): research/hlbt/ (Hyperliquid data only; RULES.md and RULES_WHALES.md were written before the results; engine.py + test_engine.py, run.py, fetch.py). `bot/paper.py` paper-trades four of them on every data run from Dec 26 2026 (docs/smart/_paper_state.json = its memory, never delete it on `live`; docs/smart/paper.json = output). It never sends orders. Don't change its rules mid-record: start a new book instead.
