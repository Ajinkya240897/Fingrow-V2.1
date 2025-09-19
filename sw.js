const CACHE_NAME = 'fingrow-pro-v2';
const ASSETS_TO_CACHE = ['/', '/index.html', '/src/main.jsx', '/src/styles.css', '/icons/icon-192.png', '/icons/icon-512.png'];
self.addEventListener('install', (event) => { event.waitUntil(caches.open(CACHE_NAME).then(cache => cache.addAll(ASSETS_TO_CACHE).catch(()=>{}))); self.skipWaiting(); });
self.addEventListener('activate', (event) => { event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k=>k!==CACHE_NAME).map(k=>caches.delete(k))))); self.clients.claim(); });
self.addEventListener('fetch', (event) => { if (event.request.method !== 'GET') return; event.respondWith(caches.match(event.request).then(cached => cached || fetch(event.request).then(resp=>{ try{ if(resp && resp.status===200 && resp.type==='basic'){ const rc = resp.clone(); caches.open(CACHE_NAME).then(c=>c.put(event.request, rc)); } }catch(e){} return resp; }).catch(()=>{ if(event.request.mode==='navigate') return caches.match('/index.html'); }))); });
