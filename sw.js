/* The page is fetched fresh when online, so updates appear on the next open. The saved copy is for offline use.
   This domain is shared with other apps: only ever touch caches that start with "parla-". */
const CACHE = "parla-2";
const FILES = ["./", "manifest.webmanifest", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "fonts/bricolage.woff2", "fonts/atkinson-400.woff2", "fonts/atkinson-700.woff2", "fonts/atkinson-ext-400.woff2", "fonts/atkinson-ext-700.woff2"];
self.addEventListener("install", e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, { cache: "reload" })))).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith("parla-") && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  const r = e.request; if (r.method !== "GET" || new URL(r.url).origin !== location.origin) return;
  if (r.mode !== "navigate") { e.respondWith(caches.open(CACHE).then(c => c.match(r)).then(hit => hit || fetch(r))); return; }
  const net = fetch(r.url, { cache: "no-cache" }).then(async res => { if (res.ok) await (await caches.open(CACHE)).put("./", res.clone()); return res; });
  e.waitUntil(net.catch(() => {}));
  e.respondWith((async () => {
    const saved = await (await caches.open(CACHE)).match("./"); if (!saved) return net;
    const slow = new Promise(ok => setTimeout(() => ok(saved), 3000));
    return Promise.race([net.then(res => res.ok ? res : saved, () => saved), slow]);
  })());
});
