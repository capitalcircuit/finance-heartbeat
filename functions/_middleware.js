// Serves the bot's latest output from the `live` branch (see _live.js); everything else passes through untouched.
import { liveFile, livePath } from "./_live.js";

export async function onRequest(ctx) {
  const { request, next } = ctx;
  const p = request.method === "GET" || request.method === "HEAD" ? livePath(new URL(request.url).pathname) : null;
  if (!p) return next();
  try {
    const r = await liveFile(...p);
    if (r) return r;
  } catch (e) {
    console.log("live branch unavailable, serving docs/ copy:", String(e));
  }
  return next();
}
