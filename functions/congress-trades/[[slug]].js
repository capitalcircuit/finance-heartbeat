import { servePage } from "../_page.js";
export const onRequestGet = (ctx) => { const s = ctx.params.slug || []; return s.length > 1 ? ctx.next() : servePage(ctx, s.length ? `congress-${s[0]}` : "congress-trades", !s.length); };
export const onRequestHead = onRequestGet;   // link checkers and previews ask with HEAD
