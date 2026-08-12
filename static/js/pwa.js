"use strict";

if ("serviceWorker" in navigator) {

    window.addEventListener("load", () => {

        navigator.serviceWorker
            .register("/service-worker.js")
            .then((registration) => {

                console.info(
                    "Vital Food PWA ativa:",
                    registration.scope
                );
            })
            .catch((error) => {

                console.error(
                    "Falha ao registrar o Service Worker:",
                    error
                );
            });
    });
}
