// Network first, so the dashboard is always fresh; falls back to the last copy when offline.
// Only pages and static files are kept (never API answers or the bot's polled JSON), so the cache stays small.
const CACHE = "capital-circuit-v3";
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(
  caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())
));
self.addEventListener("fetch", (e) => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== location.origin) return;
  const keep = req.mode === "navigate" || /\.(png|svg|ico|webmanifest|css|js)$/.test(url.pathname);
  if (!keep) return;                       // APIs and polled JSON go straight to the network
  const key = req.mode === "navigate" ? url.origin + url.pathname : url.search ? url.origin + url.pathname : req;   // one copy per file, whatever its ?v=
  e.respondWith(
    fetch(req)
      .then((res) => {
        if (res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(key, copy)); }
        return res;
      })
      .catch(() => caches.match(key).then((r) => r || caches.match("/")))
  );
});
// watchlist alerts: a click opens the stock in a tab that is already open, or a new one
self.addEventListener("notificationclick", (e) => { e.notification.close(); const to = new URL(e.notification.data?.go || "/", location.origin).href;
  e.waitUntil(clients.matchAll({ type: "window" }).then((L) => { const c = L.find((x) => x.url.startsWith(location.origin)); return c ? c.focus().then(() => c.navigate(to)) : clients.openWindow(to); })); });
