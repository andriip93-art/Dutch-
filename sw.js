// Praat Mee: offline shell. Network first for every same-origin GET (so updates arrive at once), cache as the fallback.
// Cross-origin calls (Google Apps Script sync, Gemini API, anything on googleapis.com) are never intercepted or cached.
// After changing index.html, bump VERSION so phones drop the old cache.
const VERSION = 'praat-mee-v7';
const SHELL = ['./', 'index.html', 'words.json', 'grammar.json', 'stories.json', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'apple-touch-icon.png'];
const NEVER = /(^|\.)script\.google\.com$|(^|\.)script\.googleusercontent\.com$|(^|\.)googleapis\.com$/;

self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).catch(() => {}));
});

self.addEventListener('activate', e => e.waitUntil(
  caches.keys()
    .then(ks => Promise.all(ks.filter(k => k.startsWith('praat-mee-') && k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim())
));

self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  if (NEVER.test(u.hostname) || u.origin !== location.origin) return;
  e.respondWith(
    fetch(r).then(res => {
      if (res.ok) { const cp = res.clone(); caches.open(VERSION).then(c => c.put(r, cp)); }
      return res;
    }).catch(() => caches.match(r, { ignoreSearch: true })
      .then(hit => hit || (r.mode === 'navigate' ? caches.match('./') : Response.error())))
  );
});
