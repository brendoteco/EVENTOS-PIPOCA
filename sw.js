/* Eventos Pipoca — offline sem travar versao velha.
   Rede primeiro (pagina e eventos.json sempre frescos);
   cache so entra quando nao tem internet. */
const CACHE = 'eventos-pipoca-v2';
const ESSENCIAIS = ['./', 'index.html', 'eventos.json', 'manifest.webmanifest', 'icone-192.png', 'icone-512.png', 'qr-eventos.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ESSENCIAIS)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(chaves => Promise.all(chaves.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== self.location.origin) return;
  e.respondWith(
    fetch(e.request)
      .then(resposta => {
        if (resposta && resposta.ok) {
          const copia = resposta.clone();
          caches.open(CACHE).then(c => c.put(e.request, copia)).catch(() => {});
        }
        return resposta;
      })
      .catch(() => caches.match(e.request, { ignoreSearch: true })
        .then(cache => cache || caches.match('index.html')))
  );
});
