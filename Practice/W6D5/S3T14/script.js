
"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const themeToggle = document.getElementById("themeToggle");
    const root = document.documentElement;

    themeToggle.addEventListener("click", () => {

        const currentTheme = root.getAttribute("data-theme");

        if (currentTheme === "dark") {
            root.setAttribute("data-theme", "light");
            themeToggle.textContent = "Switch to Dark Theme";
        } else {
            root.setAttribute("data-theme", "dark");
            themeToggle.textContent = "Switch to Light Theme";
        }

    });

});
