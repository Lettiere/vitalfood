(function () {
    "use strict";

    const api = window.VitalFoodPWA;
    if (!api) return;

    const DISMISSED_KEY = "vitalfood_pwa_install_dismissed_at_v3";
    const INSTALLED_KEY = "vitalfood_pwa_installed_v3";
    const DISMISS_FOR = 7 * 24 * 60 * 60 * 1000;
    const STATE = Object.freeze({
        UNKNOWN: "UNKNOWN", NOT_INSTALLABLE: "NOT_INSTALLABLE", INSTALLABLE: "INSTALLABLE",
        IOS_INSTALLABLE: "IOS_INSTALLABLE", INSTALLING: "INSTALLING", INSTALLED: "INSTALLED",
        STANDALONE: "STANDALONE", DISMISSED: "DISMISSED"
    });

    let state = STATE.UNKNOWN;
    let deferredPrompt = null;
    let modal = null;
    let primary = null;
    let lastFocus = null;
    const media = window.matchMedia("(display-mode: standalone)");

    function isRunningStandalone() {
        return media.matches || window.navigator.standalone === true;
    }

    function profile() {
        return api.detect({
            userAgent: navigator.userAgent, platform: navigator.platform,
            maxTouchPoints: navigator.maxTouchPoints,
            displayStandalone: media.matches, navigatorStandalone: navigator.standalone === true
        });
    }

    function debug(message, detail) {
        if (modal?.dataset.pwaDebug === "true") console.info(`[PWA] ${message}`, detail || "");
    }

    function storageGet(key) { try { return localStorage.getItem(key); } catch { return null; } }
    function storageSet(key, value) { try { localStorage.setItem(key, value); } catch { /* unavailable */ } }
    function storageRemove(key) { try { localStorage.removeItem(key); } catch { /* unavailable */ } }
    function wasDismissed() { const value = Number(storageGet(DISMISSED_KEY) || 0); return Boolean(value && Date.now() - value < DISMISS_FOR); }

    function emit(event) {
        window.dataLayer = window.dataLayer || [];
        window.dataLayer.push({ event, browser: profile().browser, platform: profile().platform });
    }

    function focusable() {
        return [...modal.querySelectorAll('button:not([disabled]), [href], [tabindex]:not([tabindex="-1"])')]
            .filter((element) => !element.hidden);
    }

    function close(rememberDismissal) {
        if (!modal || modal.hidden) return;
        modal.hidden = true;
        modal.setAttribute("aria-hidden", "true");
        document.body.classList.remove("pwa-modal-open");
        if (rememberDismissal) { state = STATE.DISMISSED; storageSet(DISMISSED_KEY, String(Date.now())); }
        lastFocus?.focus();
    }

    function show() {
        const current = profile();
        const copy = api.content(current, Boolean(deferredPrompt));
        if (!copy || isRunningStandalone() || wasDismissed() || !modal) return;
        state = copy.action === "prompt" ? STATE.INSTALLABLE : STATE.IOS_INSTALLABLE;
        lastFocus = document.activeElement;
        modal.querySelector("[data-pwa-title]").textContent = copy.title;
        modal.querySelector("[data-pwa-description]").textContent = copy.description;
        const list = modal.querySelector("[data-pwa-steps]");
        list.replaceChildren(...copy.steps.map((step) => { const li = document.createElement("li"); li.textContent = step; return li; }));
        list.hidden = !copy.steps.length;
        modal.querySelector("[data-pwa-icon]").textContent = copy.icon === "share" ? "⇧" : "↓";
        modal.querySelector("[data-pwa-status]").textContent = "";
        primary.textContent = copy.primary;
        primary.dataset.action = copy.action;
        primary.disabled = false;
        modal.hidden = false;
        modal.setAttribute("aria-hidden", "false");
        document.body.classList.add("pwa-modal-open");
        primary.focus();
        emit("pwa_install_prompt");
    }

    async function install() {
        if (primary.dataset.action !== "prompt" || !deferredPrompt) { close(true); return; }
        state = STATE.INSTALLING;
        primary.disabled = true;
        modal.querySelector("[data-pwa-status]").textContent = "Abrindo a instalação do dispositivo…";
        const prompt = deferredPrompt;
        deferredPrompt = null;
        await prompt.prompt();
        const choice = await prompt.userChoice;
        debug(`installation choice: ${choice.outcome}`);
        if (choice.outcome !== "accepted") { state = STATE.DISMISSED; storageSet(DISMISSED_KEY, String(Date.now())); }
        close(false);
    }

    document.addEventListener("DOMContentLoaded", () => {
        modal = document.getElementById("pwa-install-modal");
        if (!modal) return;
        primary = modal.querySelector("[data-pwa-primary]");
        primary.addEventListener("click", install);
        modal.querySelectorAll("[data-pwa-dismiss]").forEach((button) => button.addEventListener("click", () => close(true)));
        modal.addEventListener("keydown", (event) => {
            if (event.key === "Escape") { close(true); return; }
            if (event.key !== "Tab") return;
            const items = focusable();
            if (!items.length) return;
            const first = items[0], last = items[items.length - 1];
            if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
            else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
        });

        if (isRunningStandalone()) { state = STATE.STANDALONE; storageSet(INSTALLED_KEY, "true"); debug("running standalone"); return; }
        storageRemove(INSTALLED_KEY);
        const current = profile();
        if (current.mode === "ios-instructions") { state = STATE.IOS_INSTALLABLE; debug("iOS Safari detected"); setTimeout(show, 700); }
        else state = STATE.NOT_INSTALLABLE;
    });

    window.addEventListener("beforeinstallprompt", (event) => {
        event.preventDefault();
        if (isRunningStandalone()) return;
        deferredPrompt = event;
        state = STATE.INSTALLABLE;
        debug("beforeinstallprompt received");
        if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", () => setTimeout(show, 400), { once: true });
        else setTimeout(show, 400);
    });

    window.addEventListener("appinstalled", () => {
        deferredPrompt = null;
        state = STATE.INSTALLED;
        storageSet(INSTALLED_KEY, "true");
        storageRemove(DISMISSED_KEY);
        close(false);
        debug("app installed");
        emit("pwa_installed");
    });

    media.addEventListener?.("change", (event) => {
        if (event.matches) { state = STATE.STANDALONE; storageSet(INSTALLED_KEY, "true"); close(false); debug("running standalone"); }
    });

    if ("serviceWorker" in navigator) window.addEventListener("load", async () => {
        try {
            const registration = await navigator.serviceWorker.register("/service-worker.js", { scope: "/", updateViaCache: "none" });
            await navigator.serviceWorker.ready;
            registration.update().catch(() => {});
            debug("service worker registered");
        } catch (error) { debug("service worker registration failed", error); }
    });

    window.VitalFoodPWAInstaller = { isRunningStandalone, states: STATE, getState: () => state };
}());
