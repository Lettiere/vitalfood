"use strict";

document.querySelectorAll(".faq-item").forEach((item) => {

    const button = item.querySelector(".faq-q");

    if (!button) {
        return;
    }

    button.addEventListener("click", () => {

        const isOpen = item.classList.contains("open");

        document
            .querySelectorAll(".faq-item")
            .forEach((other) => {
                other.classList.remove("open");
            });

        if (!isOpen) {
            item.classList.add("open");
        }

    });

});
