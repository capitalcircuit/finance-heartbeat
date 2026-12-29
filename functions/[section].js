// Single-word addresses (/crypto, /insider-buying, ...). Anything not listed goes on to the static files.
import { servePage } from "./_page.js";
const PAGES = new Set(["insider-buying", "signal-scorecard", "earnings-calendar", "market-expectations", "crypto", "hyperliquid-outcomes", "heatmap", "index-funds", "etf-screener", "stock-screener", "oversold-stocks", "government-contractors", "options-activity", "activist-stakes", "8-k-filings", "ipo-calendar", "strategy-tester", "signals-now", "earnings-reactions", "public-flow", "moving-together", "data-check", "disclosure-delays", "portfolio", "watchlist", "sectors", "leaderboards", "world-markets", "about"]);
// Removed pages and where they went (permanent, so search engines move their links too)
const MOVED = { "failed-signals": "/signal-scorecard", savings: "/" };
export const onRequestGet = (ctx) => MOVED[ctx.params.section] ? Response.redirect(new URL(MOVED[ctx.params.section], ctx.request.url).href, 301)
  : PAGES.has(ctx.params.section) ? servePage(ctx, ctx.params.section, true) : ctx.next();
export const onRequestHead = onRequestGet;   // link checkers and previews ask with HEAD
