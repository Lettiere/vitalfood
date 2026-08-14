const CACHE_NAME = "vital-food-v2";

const OFFLINE_URL = "/offline/";

const CORE_ASSETS = [
    "/",
    OFFLINE_URL,
    "/manifest.webmanifest",
    "/static/pwa/icon.svg",
    "/static/js/pwa-detection.js",
    "/static/js/pwa.js",
    "/static/css/pwa-install.css"
];

self.addEventListener("install", (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then((cache) => cache.addAll(CORE_ASSETS))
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
    const privatePath = ["/dashboard/", "/conta/", "/admin/", "/plataforma/"].some(
        (prefix) => url.pathname.startsWith(prefix)
    );

    if (url.origin !== self.location.origin || privatePath) {
        return;
    }

    event.respondWith(
        fetch(event.request)
            .then((response) => {

                if (response.ok) {
                    const copy = response.clone();
                    caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
                }

                return response;
            })
            .catch(() => caches.match(event.request).then((cached) =>
                cached || (event.request.mode === "navigate" ? caches.match(OFFLINE_URL) : Response.error())
            ))
    );
});
