# 📈 Finance Heartbeat

A free, always-on market bot. It runs on GitHub Actions and publishes a dashboard to **[capitalcircuit.org](https://capitalcircuit.org)** (Cloudflare Pages).

**What it tracks**
- **Daily screener** (S&P 500 + watchlist): top gainers and losers, week winners, 1-month momentum, stocks near their 52-week high, unusual volume, sector heatmap, market breadth
- **Huge insider buys:** open-market purchases from SEC Form 4 filings over the last 30 days, with top-executive, cluster and 10b5-1 badges
- **Cluster buys:** 2 or more insiders buying the same stock within 14 days. Also flags big insider sells.
- **Congress trades:** official U.S. House disclosures (PTRs), with Latest, Biggest and Most Bought views
- **Market heartbeat:** indices, VIX, yields, dollar, gold, oil, bitcoin, and headlines
- **Crypto tab:** top 100 coins, 24h/7d/30d movers, trending coins, total market cap, BTC dominance, Fear & Greed, crypto headlines
- **Key signals:** computed by code (market regime, insider signal scores 0-12, why each mover moved, Congress multi-member buys)
- **AI brief:** a free abliterated **gpt-oss-20b** model running inside the GitHub runner. It writes from the computed signals, then a second pass fact-checks the draft. No API key and no limits.

**Schedule:** data every 10 minutes during US market hours and hourly otherwise (weekends too), plus a daily wrap at about
6:15pm ET (`heartbeat.yml`). The AI brief is a separate workflow (`heartbeat-ai.yml`, every 30 minutes in market hours) that
writes `docs/ai.json`, and the open page picks up new briefs and new data by itself.

## Setup (one time)
1. The repo must be **public**. Public repos get unlimited free Actions minutes.
2. **Cloudflare Pages:** create a Pages project from this repo (branch `main`, no build command, output directory `docs`,
   build watch paths `docs/*` and `functions/*`), then add your custom domain. `functions/api/chart.js` serves the
   live price charts (`/api/chart?s=AAPL&r=1y`), so charts only work on Cloudflare, not on GitHub Pages.
   Set `site_url` in `config.json` to your domain.
3. **Actions tab:** enable workflows, then click *Finance Heartbeat* → *Run workflow* to run it now.
4. To get email alerts, watch the repo. The bot comments on a "📈 Finance Heartbeat alerts" issue when something big happens.

## Optional settings (Settings → Secrets and variables → Actions)
| Name | Type | What it does |
|---|---|---|
| `DISCORD_WEBHOOK_URL` | secret | Sends alerts to a Discord channel |
| `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID` | secrets | Sends alerts to Telegram |
| `VENICE_API_KEY` | secret | Uses Venice AI instead of the free local model (Venice may charge API credits) |
| `OLLAMA_MODEL` | variable | Changes the free model (default `huihui_ai/gpt-oss-abliterated:20b`) |
| `OLLAMA_FALLBACK` | variable | Used if the main model fails (default `huihui_ai/qwen3-abliterated:14b`) |
| `SEC_USER_AGENT` | variable | SEC asks bots to identify themselves, e.g. `MyBot contact@example.com` |

Edit `config.json` to change the watchlist, alert thresholds, news feeds or minimum buy size.

## Notes
- Congress trades can legally be disclosed up to 45 days late. Senate data isn't included, because the Senate
  site requires accepting its terms of use before searching.
- Prices come from Yahoo Finance and may be delayed. This is research tooling, **not financial advice**.

Run locally: `pip install -r requirements.txt && python -m bot --no-llm`
