// Service worker for the admin app: installable + order notifications.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  if (e.request.mode !== 'navigate') return;
  e.respondWith(fetch(e.request).catch(() => new Response('<meta charset="utf-8"><body style="font-family:sans-serif;text-align:center;padding:40px" dir="rtl"><h2>ما فماش connexion</h2><p>ثبّت في الإنترنت و عاود.</p></body>', { headers: { 'content-type': 'text/html; charset=utf-8' } })));
});
self.addEventListener('push', e => {
  let d = {}; try { d = e.data ? e.data.json() : {}; } catch (x) { d = { body: e.data && e.data.text() }; }
  e.waitUntil((async () => {
    await self.registration.showNotification(d.title || 'طلبية جديدة', { body: d.body || '', tag: d.tag || 'order', renotify: true, icon: '/admin-192.png', badge: '/admin-192.png', vibrate: [200, 100, 200], data: { url: d.url || '/admin' } });
    const cs = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    cs.forEach(c => c.postMessage({ type: 'order' }));
  })());
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const url = (e.notification.data && e.notification.data.url) || '/admin';
  e.waitUntil((async () => {
    const cs = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    for (const c of cs) if (new URL(c.url).pathname.startsWith('/admin')) { await c.focus(); c.postMessage({ type: 'order' }); return; }
    await self.clients.openWindow(url);
  })());
});
