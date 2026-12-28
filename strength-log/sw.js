// Strength log offline support. Bump VERSION when you change the app files.
const VERSION = 'strength-log-v24';
const WAIT = 3000; // how long to wait for the site before opening the saved copy, in ms
const SHELL = ['./', 'index.html', 'manifest.webmanifest', 'exercises.json', 'icons/icon-192.png', 'icons/icon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL.map(u => new Request(u, {cache: 'reload'})))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith('strength-log-') && k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || req.cache === 'no-store') return; // no-store is the update check, which needs the live copy
  const url = new URL(req.url);

  // The app page: try the network first so updates show up. Use the saved copy offline, when the site
  // returns an error, or when it hasn't answered in a few seconds. Only a good page replaces the saved copy.
  if (req.mode === 'navigate') {
    const saved = () => caches.match('index.html');
    const net = fetch(req).then(async res => {
      if (!res.ok) return await saved() || res;
      if (!res.redirected) { const copy = res.clone(); await (await caches.open(VERSION)).put('index.html', copy); }
      return res;
    });
    e.waitUntil(net.catch(() => {}));
    const slow = new Promise(done => setTimeout(async () => done(await saved() || net), WAIT));
    e.respondWith(Promise.race([net, slow]).catch(async () => await saved() || Response.error()));
    return;
  }

  // Icons, manifest, the exercise list, and Google Fonts: serve from cache, refresh in the background.
  const sameScope = url.origin === location.origin && url.pathname.startsWith(new URL('./', location).pathname);
  const fonts = url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com';
  if (!sameScope && !fonts) return;
  e.respondWith(caches.open(VERSION).then(async c => {
    const hit = await c.match(req);
    const net = fetch(req).then(res => { if (res.ok || res.type === 'opaque') c.put(req, res.clone()); return res; }).catch(() => hit);
    return hit || net;
  }));
});
