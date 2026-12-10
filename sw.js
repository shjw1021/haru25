/* 하루 25분 오프라인 캐시: 페이지는 네트워크 우선(새 콘텐츠를 바로 반영), 끊기면 캐시로 연다. */
const CACHE = 'haru25-2026-12-10';
const CORE = ['./', 'index.html', 'manifest.webmanifest', 'version.json',
  'theme.css', 'apps/memory.html', 'apps/words.html', 'apps/hanmun.html', 'apps/quiz.html', 'apps/dungeon.html',
  'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const sameOrigin = url.origin === self.location.origin;
  const isFont = /fonts\.(googleapis|gstatic)\.com$/.test(url.hostname);
  if (!sameOrigin && !isFont) return;
  if (isFont) {
    /* 글꼴은 캐시 우선 */
    e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => {
      const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); return res;
    })));
    return;
  }
  /* 앱 파일은 네트워크 우선, 실패하면 캐시 */
  e.respondWith(fetch(req).then(res => {
    if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
    return res;
  }).catch(() => caches.match(req, {ignoreSearch: true}).then(hit => hit || caches.match('index.html'))));
});
