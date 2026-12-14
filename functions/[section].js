// Single-word addresses (/crypto, /insider-buying, ...). Anything not listed goes on to the static files.
import { servePage } from "./_page.js";
const PAGES = new Set(["insider-buying", "signal-scorecard", "earnings-calendar", "market-expectations", "crypto", "heatmap", "index-funds", "etf-screener", "stock-screener", "oversold-stocks", "government-contractors", "options-activity", "activist-stakes", "8-k-filings", "ipo-calendar", "strategy-tester", "signals-now", "failed-signals", "earnings-reactions", "public-flow", "moving-together", "data-check", "disclosure-delays", "savings", "portfolio", "watchlist", "sectors", "leaderboards", "world-markets", "about"]);
export const onRequestGet = (ctx) => (PAGES.has(ctx.params.section) ? servePage(ctx, ctx.params.section, true) : ctx.next());
