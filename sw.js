// Guarda la app en el celular para que abra aunque no haya señal.
// La pantalla (index.html) se pide primero a internet, así cada versión nueva aparece enseguida;
// si no hay señal o tarda más de 3 segundos, se muestra la copia guardada.
var CACHE = 'honorarios-v3';
var ARCHIVOS = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png', './apple-touch-icon.png'];

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) { return c.addAll(ARCHIVOS); }));
  self.skipWaiting();
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (e) {
  var u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return; // lo de Google va directo
  var pagina = e.request.mode === 'navigate' || /\/(index\.html)?$/.test(u.pathname);
  e.respondWith(caches.open(CACHE).then(function (c) {
    var red = fetch(e.request, pagina ? { cache: 'no-store' } : undefined).then(function (r) { if (r.ok) c.put(e.request, r.clone()); return r; });
    if (pagina) {
      var espera = new Promise(function (res) { setTimeout(res, 3000); });
      return Promise.race([red, espera.then(function () { return c.match(e.request, { ignoreSearch: true }); })])
        .then(function (r) { return r || red; })
        .catch(function () { return c.match(e.request, { ignoreSearch: true }); });
    }
    return c.match(e.request, { ignoreSearch: true }).then(function (g) { return g || red; });
  }));
});
