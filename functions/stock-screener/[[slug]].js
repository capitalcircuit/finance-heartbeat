// /stock-screener and its ready-made screens (/stock-screener/most-shorted-stocks, ...), written by bot/seo.py screens() as docs/seo/scr-<slug>.json.
import { servePage } from "../_page.js";
export const onRequestGet = (ctx) => { const s = ctx.params.slug || []; return s.length > 1 ? ctx.next() : servePage(ctx, s.length ? `scr-${s[0]}` : "stock-screener", !s.length); };
export const onRequestHead = onRequestGet;   // link checkers and previews ask with HEAD
