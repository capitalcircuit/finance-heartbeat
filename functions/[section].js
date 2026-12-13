// Single-word addresses (/crypto, /insider-buying, ...). Anything not listed goes on to the static files.
import { servePage } from "./_page.js";
const PAGES = new Set(["insider-buying", "signal-scorecard", "earnings-calendar", "crypto", "heatmap", "index-funds", "etf-screener", "stock-screener", "oversold-stocks", "government-contractors", "about"]);
export const onRequestGet = (ctx) => (PAGES.has(ctx.params.section) ? servePage(ctx, ctx.params.section) : ctx.next());
