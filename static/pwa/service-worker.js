const CACHE_NAME = "vitalfood-shell-v3";

const OFFLINE_URL = "/offline/";

const CORE_ASSETS = [
    OFFLINE_URL,
    "/manifest.webmanifest",
    "/static/pwa/icons/vitalfood-192.png?v=3",
    "/static/pwa/icons/vitalfood-512.png?v=3",
    "/static/pwa/icons/vitalfood-maskable-512.png?v=3",
    "/static/js/pwa-detection.js?v=3",
    "/static/js/pwa.js?v=3",
    "/static/css/pwa-install.css?v=3"
];

self.addEventListener("install", (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then(async (cache) => {
            await Promise.all(CORE_ASSETS.map(async (asset) => {
                const response = await fetch(asset, { cache: "reload" });
                if (!response.ok) throw new Error(`Unable to cache ${asset}: ${response.status}`);
                await cache.put(asset, response);
            }));
        })
    );

    self.skipWaiting();
});

self.addEventListener("activate", (event) => {
    event.waitUntil(
        caches.keys().then((keys) =>
            Promise.all(
                keys
                    .filter((key) => key !== CACHE_NAME)
                    .map((key) => caches.delete(key))
            )
        )
    );

    self.clients.claim();
});

self.addEventListener("fetch", (event) => {

    if (event.request.method !== "GET") {
        return;
    }

    const url = new URL(event.request.url);
    if (url.origin !== self.location.origin || event.request.cache === "only-if-cached") {
        return;
    }

    if (event.request.mode === "navigate") {
        event.respondWith(fetch(event.request).catch(() => caches.match(OFFLINE_URL)));
        return;
    }

    if (!url.pathname.startsWith("/static/")) return;

    event.respondWith(
        fetch(event.request, { cache: "no-cache" })
            .then((response) => {

                if (response.ok && response.type === "basic") {
                    const copy = response.clone();
                    caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
                }

                return response;
            })
            .catch(() => caches.match(event.request).then((cached) =>
                cached || Response.error()
            ))
    );
});
