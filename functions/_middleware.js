// Serves the bot's latest output from the `live` branch (see _live.js); everything else passes through untouched.
import { liveFile, livePath } from "./_live.js";

export async function onRequest(ctx) {
  const { request, next } = ctx;
  const url = new URL(request.url);
  const p = request.method === "GET" || request.method === "HEAD" ? livePath(url.pathname) : null;
  if (!p) return next();
  // app.js/app.css/data.js asked for with ?v=<content hash>: that address never changes content, so browsers may keep it a year
  if (p[1] === 86400 && url.searchParams.has("v")) p[1] = 31536000;
  try {
    const r = await liveFile(...p);
    if (r) return r;
  } catch (e) {
    console.log("live branch unavailable, serving docs/ copy:", String(e));
  }
  return next();
}
