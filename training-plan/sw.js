// The app moved to /run-plan/. This replaces the old app's offline copy with the page that says so.
const VERSION = 'training-plan-v50';

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.add(new Request('index.html', {cache: 'reload'}))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith('training-plan-') && k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  if (e.request.mode !== 'navigate') return;
  e.respondWith(fetch(e.request).catch(async () => await caches.match('index.html') || Response.error()));
});
