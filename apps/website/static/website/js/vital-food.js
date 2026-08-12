"use strict";

const navigation = document.querySelector(".nav");
const burger = navigation?.querySelector(".burger");

if (navigation && burger) {
    const desktopMedia = window.matchMedia("(min-width: 681px)");

    const setMenuOpen = (isOpen) => {
        navigation.classList.toggle("nav-open", isOpen);
        burger.setAttribute("aria-expanded", String(isOpen));
        burger.setAttribute("aria-label", isOpen ? "Fechar menu" : "Abrir menu");
    };

    burger.addEventListener("click", () => {
        setMenuOpen(!navigation.classList.contains("nav-open"));
    });

    navigation.querySelectorAll(".navlinks a, .nav-actions a").forEach((link) => {
        link.addEventListener("click", () => setMenuOpen(false));
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && navigation.classList.contains("nav-open")) {
            setMenuOpen(false);
            burger.focus();
        }
    });

    const closeOnDesktop = (event) => {
        if (event.matches) {
            setMenuOpen(false);
        }
    };

    desktopMedia.addEventListener?.("change", closeOnDesktop);
    desktopMedia.addListener?.(closeOnDesktop);
}

document.querySelectorAll(".faq-item").forEach((item) => {
    const button = item.querySelector(".faq-q");

    if (!button) {
        return;
    }

    button.addEventListener("click", () => {
        const isOpen = item.classList.contains("open");

        document.querySelectorAll(".faq-item").forEach((other) => {
            other.classList.remove("open");
        });

        if (!isOpen) {
            item.classList.add("open");
        }
    });
});
