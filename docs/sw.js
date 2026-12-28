/* Работа без интернета. Файл создаёт build.mjs, вручную не правь: список и версия перезапишутся. */
const PREFIX = 'app:' + self.registration.scope + ':', CACHE = PREFIX + '7a48387a91', FILES = ["./","./app.js","./art.js","./data.js","./exercises.js","./figure.js","./icons/apple-touch-icon.png","./icons/icon-192.png","./icons/icon-512.png","./index.html","./manifest.webmanifest","./pwa.js","./store.js","./style.css","./vendor/1194eac07d.woff2","./vendor/403e8fce33.woff2","./vendor/62038a0260.css","./vendor/654a10e163.woff2","./vendor/6ba2bf0888.woff2","./vendor/6ca9470f3a.woff2","./vendor/8cf4aa058f.woff2","./vendor/9704b845bb.woff2","./vendor/dc174835e0.woff2","./vendor/e0ea7bf0ba.woff2","./vendor/f9146728b0.woff2"];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' }))))));
/* удаляем только свои старые кеши: на одном домене могут жить другие приложения */
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(n => n.startsWith(PREFIX) && n !== CACHE).map(n => caches.delete(n)))).then(() => self.clients.claim())));
self.addEventListener('message', e => { if (e.data === 'update') self.skipWaiting(); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || !u.href.startsWith(self.registration.scope)) return;
  e.respondWith((async () => {
    const c = await caches.open(CACHE), hit = await c.match(e.request, { ignoreSearch: true });
    if (hit) return hit;
    try { return await fetch(e.request); }
    catch (err) { if (e.request.mode === 'navigate') { const home = await c.match('./'); if (home) return home; } throw err; }
  })());
});
