// /hyperliquid-wallet-tracker and /hyperliquid-wallet-tracker/0x<40 hex>: the same page (text + top traders from docs/seo/hyperliquid-wallet-tracker.json);
// the app reads the address from the path and loads that wallet live from Hyperliquid. Wallet addresses share the main page's canonical, so search engines index one page.
import { servePage } from "../_page.js";
export const onRequestGet = (ctx) => {
  const a = ctx.params.addr || [];
  if (a.length > 1 || (a.length && !/^0x[0-9a-fA-F]{40}$/.test(a[0]))) return ctx.next();
  if (a.length && a[0] !== a[0].toLowerCase()) return Response.redirect(new URL("/hyperliquid-wallet-tracker/" + a[0].toLowerCase(), ctx.request.url).href, 301);
  return servePage(ctx, "hyperliquid-wallet-tracker", true);
};
export const onRequestHead = onRequestGet;   // link checkers and previews ask with HEAD
