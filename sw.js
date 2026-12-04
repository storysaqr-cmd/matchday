const C = 'md-v7';
const SHELL = ['./', './index.html', './app.js', './manifest.json', './icon-192.png', './icon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(C).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if(req.method !== 'GET') return;
  const u = new URL(req.url);
  const netFirst = u.pathname.endsWith('/') || u.pathname.endsWith('.html') ||
                   u.pathname.endsWith('.js') || u.pathname.endsWith('data.json');
  if(netFirst){
    e.respondWith(
      fetch(req).then(r => {
        const cp = r.clone();
        caches.open(C).then(c => c.put(req, cp)).catch(()=>{});
        return r;
      }).catch(() => caches.match(req))
    );
    return;
  }
  e.respondWith(caches.match(req).then(r => r || fetch(req)));
});
