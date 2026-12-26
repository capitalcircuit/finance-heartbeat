import { servePage } from "../_page.js";
export const onRequestGet = (ctx) => { const s = ctx.params.slug || []; return s.length > 1 ? ctx.next() : servePage(ctx, s.length ? `inst-${s[0]}` : "institutions", !s.length); };
export const onRequestHead = onRequestGet;   // link checkers and previews ask with HEAD
