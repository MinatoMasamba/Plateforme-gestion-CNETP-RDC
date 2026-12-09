const CACHE_NAME = 'cnetp-portail-v9';

const PRECACHE_URLS = [
    '/',
    '/static/manifest.json',
    '/static/img/logo-cnetp.png',
    '/static/img/logo-cnetp-192.png',
    '/static/img/logo-cnetp-512.png',
    '/static/img/apple-touch-icon.png',
    '/static/img/favicon-32x32.png',
    '/static/img/favicon-16x16.png',
];

self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then((cache) => {
            return Promise.all(
                PRECACHE_URLS.map((url) => cache.add(url).catch(() => null))
            );
        })
    );
    self.skipWaiting();
});

self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((keys) =>
            Promise.all(keys.filter((key) => key.startsWith('cnetp-portail-') && key !== CACHE_NAME).map((key) => caches.delete(key)))
        )
    );
    self.clients.claim();
});

// Navigation (pages HTML) : réseau d'abord, repli sur le cache si la connexion est mauvaise/absente.
// Assets statiques (CSS/JS/images same-origin) : cache d'abord, réseau en secours + mise à jour silencieuse.
self.addEventListener('fetch', (event) => {
    const { request } = event;
    if (request.method !== 'GET') return;

    const url = new URL(request.url);
    if (url.origin !== self.location.origin) return;

    // Données dynamiques (API REST + fragments AJAX des modules) : toujours réseau,
    // jamais de cache — sinon le navigateur ressert indéfiniment une réponse périmée.
    if (['/api/', '/conferences/', '/meeting/', '/app/salle/', '/wgs/', '/group-documents/'].some(prefix => url.pathname.startsWith(prefix))) {
        event.respondWith(fetch(request, { cache: 'no-store' }));
        return;
    }

    if (request.mode === 'navigate') {
        event.respondWith(
            fetch(request, { cache: 'no-cache' })
                .then((response) => {
                    if (response.ok) {
                        const copy = response.clone();
                        caches.open(CACHE_NAME).then((cache) => cache.put(request, copy));
                    }
                    return response;
                })
                .catch(() => caches.match(request).then((cached) => cached || caches.match('/')))
        );
        return;
    }

    event.respondWith(
        caches.match(request).then((cached) => {
            if (cached) return cached;
            return fetch(request).then((response) => {
                if (response.ok) {
                    const copy = response.clone();
                    caches.open(CACHE_NAME).then((cache) => cache.put(request, copy));
                }
                return response;
            });
        })
    );
});
