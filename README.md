# 📈 Finance Heartbeat

A free, always-on market bot. It runs on GitHub Actions and publishes a dashboard to GitHub Pages.

**What it tracks**
- **Daily screener** (S&P 500 + watchlist): top gainers and losers, week winners, 1-month momentum, stocks near their 52-week high, unusual volume, sector heatmap, market breadth
- **Huge insider buys:** open-market purchases from SEC Form 4 filings over the last 30 days, with top-executive, cluster and 10b5-1 badges
- **Cluster buys:** 2 or more insiders buying the same stock within 14 days. Also flags big insider sells.
- **Congress trades:** official U.S. House disclosures (PTRs), with Latest, Biggest and Most Bought views
- **Market heartbeat:** indices, VIX, yields, dollar, gold, oil, bitcoin, and headlines
- **AI brief:** written by a free, abliterated **Qwen3 14B** model that runs inside the GitHub runner, with no API key and no limits

**Schedule:** hourly during US market hours, plus a daily wrap at about 6:15pm ET (weekends too). Each run updates
`docs/index.html` (the dashboard), `reports/latest.md` and `reports/YYYY/MM/DD/*.md`.

## Setup (one time)
1. The repo must be **public**. Public repos get unlimited free Actions minutes and free GitHub Pages.
2. **Settings → Pages:** Source *Deploy from a branch* → `main` / `/docs` → Save.
   The dashboard goes live at `https://<username>.github.io/finance-heartbeat/`
3. **Actions tab:** enable workflows, then click *Finance Heartbeat* → *Run workflow* to run it now.
4. To get email alerts, watch the repo. The bot comments on a "📈 Finance Heartbeat alerts" issue when something big happens.

## Optional settings (Settings → Secrets and variables → Actions)
| Name | Type | What it does |
|---|---|---|
| `DISCORD_WEBHOOK_URL` | secret | Sends alerts to a Discord channel |
| `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID` | secrets | Sends alerts to Telegram |
| `VENICE_API_KEY` | secret | Uses Venice AI instead of the free local model (Venice may charge API credits) |
| `OLLAMA_MODEL` | variable | Changes the free model, e.g. `huihui_ai/qwen3-abliterated:8b` (faster) |
| `SEC_USER_AGENT` | variable | SEC asks bots to identify themselves, e.g. `MyBot contact@example.com` |

Edit `config.json` to change the watchlist, alert thresholds, news feeds or minimum buy size.

## Notes
- Congress trades can legally be disclosed up to 45 days late. Senate data isn't included, because the Senate
  site requires accepting its terms of use before searching.
- Prices come from Yahoo Finance and may be delayed. This is research tooling, **not financial advice**.

Run locally: `pip install -r requirements.txt && python -m bot --no-llm`
