// Offline support: app shell is pre-cached; question/answer images are cached as they are viewed.
const V = 'hb-v31';
const SHELL = ['./', 'index.html', 'style.css', 'app.js', 'data/catalog.json', 'manifest.webmanifest',
  'img/teacher.jpg', 'img/logo.jpg', 'img/logo.png', 'img/logo-circle.png', 'img/icon-180.png', 'img/icon-192.png', 'img/icon-512.png',
  'fonts/Zain-Regular.woff2', 'fonts/Zain-Bold.woff2', 'fonts/lalezar.woff2', 'fonts/changa-800.woff2', 'fonts/el-messiri-arabic-700-normal.woff'];
self.addEventListener('install', e => { e.waitUntil(caches.open(V).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || u.pathname.startsWith('/api/')) return;
  const isData = u.pathname.includes('/data/') && !u.pathname.endsWith('.json');
  if (isData || u.pathname.includes('/fonts/') || u.pathname.includes('/img/')) {
    // cache-first for images and fonts
    e.respondWith(caches.match(e.request).then(r => r || fetch(e.request).then(res => {
      if (res.ok) { const cp = res.clone(); caches.open(V).then(c => c.put(e.request, cp)); } return res; })));
  } else {
    // network-first for the shell so updates arrive, cache fallback offline
    e.respondWith(fetch(e.request).then(res => {
      if (res.ok) { const cp = res.clone(); caches.open(V).then(c => c.put(e.request, cp)); } return res;
    }).catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || caches.match('index.html'))));
  }
});
