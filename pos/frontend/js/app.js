
"use strict";

/* ==========================================
   RETAILGRID - COMMON APPLICATION JS
========================================== */


/* ==========================================
   APPLICATION SETTINGS
========================================== */

// Demo login enabled for Sprint 3 frontend testing.
// No database or backend authentication required.

const DEMO_LOGIN_MODE = true;

window.API_BASE_URL = "http://127.0.0.1:5000/api/v1";


/* ==========================================
   PAGE CONFIGURATION
========================================== */

const pageConfiguration = {

    dashboard: {
        html: "pages/dashboard.html",
        css: "css/dashboard.css",
        js: "js/dashboard.js",
        title: "RetailGrid | Dashboard"
    },

    transactions: {
        html: "pages/transactions.html",
        css: "css/transactions.css",
        js: "js/transactions.js",
        title: "RetailGrid | Transactions"
    },

    returns: {
        html: "pages/returns.html",
        css: "css/returns.css",
        js: "js/returns.js",
        title: "RetailGrid | Returns"
    },

    no_receipt_returns: {
        html: "pages/no_receipt_returns.html",
        css: "css/no_receipt_returns.css",
        js: "js/no_receipt_returns.js",
        title: "RetailGrid | No-Receipt Returns"
    },

    sync: {
        html: "pages/sync.html",
        css: "css/sync.css",
        js: "js/sync.js",
        title: "RetailGrid | Synchronization"
    },

    reconciliation: {
        html: "pages/reconciliation.html",
        css: "css/reconciliation.css",
        js: "js/reconciliation.js",
        title: "RetailGrid | Reconciliation"
    }

};


/* ==========================================
   AUTHENTICATION FUNCTIONS
========================================== */

function getAccessToken() {
    return sessionStorage.getItem("posAccessToken");
}


function getStoredUser() {

    const storedUser = sessionStorage.getItem("posUser");

    if (!storedUser) {
        return null;
    }

    try {
        return JSON.parse(storedUser);
    } catch (error) {
        console.error("Unable to read stored user:", error);
        return null;
    }

}


function redirectToLogin() {
    window.location.href = "pages/login.html";
}


async function checkAuthentication() {

    // Temporary demo login validation.
    if (DEMO_LOGIN_MODE) {

        const user = getStoredUser();

        if (
            user &&
            user.username === "demo"
        ) {

            displayLoggedInUser();

            return true;
        }

        redirectToLogin();

        return false;
    }

    // Real backend authentication.
    const token = getAccessToken();

    if (!token) {

        redirectToLogin();

        return false;
    }

    try {

        const response = await fetch(
            `${window.API_BASE_URL}/auth/me`,
            {
                method: "GET",
                headers: {
                    "Authorization": `Bearer ${token}`,
                    "Content-Type": "application/json"
                }
            }
        );

        if (!response.ok) {

            sessionStorage.removeItem("posAccessToken");
            sessionStorage.removeItem("posUser");

            redirectToLogin();

            return false;
        }

        const result = await response.json();

        const user = result.user || result.data || result;

        if (user && typeof user === "object") {
            sessionStorage.setItem("posUser", JSON.stringify(user));
        }

        displayLoggedInUser();

        return true;

    } catch (error) {

        console.error("Authentication error:", error);

        redirectToLogin();

        return false;
    }

}


/* ==========================================
   DISPLAY USER
========================================== */

function displayLoggedInUser() {

    const user = getStoredUser();

    const userName = document.getElementById("userName");
    const userRole = document.getElementById("userRole");

    if (userName) {

        userName.textContent =
            user?.name ||
            user?.username ||
            "Demo Employee";

    }

    if (userRole) {

        userRole.textContent =
            user?.role ||
            "Employee";

    }

}


/* ==========================================
   LOGOUT
========================================== */

function setupLogout() {

    const logoutButton = document.getElementById("logoutButton");

    if (!logoutButton) {
        return;
    }

    logoutButton.hidden = false;

    logoutButton.addEventListener("click", async function () {

        const token = getAccessToken();

        // Call backend logout only for real authentication.
        if (token && !DEMO_LOGIN_MODE) {

            try {

                await fetch(`${window.API_BASE_URL}/auth/logout`, {
                    method: "POST",
                    headers: {
                        "Authorization": `Bearer ${token}`,
                        "Content-Type": "application/json"
                    }
                });

            } catch (error) {

                console.error("Logout API error:", error);

            }

        }

        sessionStorage.removeItem("posAccessToken");
        sessionStorage.removeItem("posUser");

        if (DEMO_LOGIN_MODE) {
            redirectToLogin();
        } else {
            redirectToLogin();
        }

    });

}


/* ==========================================
   BACKEND CONNECTION STATUS
========================================== */

async function checkBackendConnection() {

    const connectionBadge =
        document.getElementById("connectionBadge");

    if (!connectionBadge) {
        return;
    }

    try {

        const response = await fetch(
            `${window.API_BASE_URL}/health`
        );

        if (!response.ok) {
            throw new Error("Backend unavailable");
        }

        connectionBadge.textContent = "Connected";

        connectionBadge.className =
            "badge rounded-pill bg-success";

    } catch (error) {

        console.error("Backend connection error:", error);

        connectionBadge.textContent = "Disconnected";

        connectionBadge.className =
            "badge rounded-pill bg-danger";

    }

}


/* ==========================================
   LOAD PAGE JAVASCRIPT
========================================== */

let currentPageScript = null;


function loadPageScript(scriptPath) {

    return new Promise(function (resolve) {

        if (currentPageScript) {
            currentPageScript.remove();
            currentPageScript = null;
        }

        if (!scriptPath) {
            resolve();
            return;
        }

        const script = document.createElement("script");

        script.src = scriptPath;

        script.onload = function () {

            currentPageScript = script;
            resolve();

        };

        script.onerror = function () {

            console.error("Unable to load page script:", scriptPath);

            resolve();

        };

        document.body.appendChild(script);

    });

}


/* ==========================================
   LOAD PAGE CONTENT
========================================== */

async function loadPage(pageName) {

    const page = pageConfiguration[pageName];

    const mainContent = document.getElementById("mainContent");

    const pageStylesheet =
        document.getElementById("pageStylesheet");

    if (!page || !mainContent || !pageStylesheet) {

        console.error("Invalid page configuration:", pageName);

        return;
    }

    try {

        const response = await fetch(page.html);

        if (!response.ok) {
            throw new Error(`Unable to load ${page.html}`);
        }

        const html = await response.text();

        mainContent.innerHTML = html;

        pageStylesheet.href = page.css;

        document.title = page.title;

        updateActiveNavigation(pageName);

        await loadPageScript(page.js);

        mainContent.focus();

        document.dispatchEvent(
            new CustomEvent("pageLoaded", {
                detail: {
                    page: pageName
                }
            })
        );

    } catch (error) {

        console.error("Page loading error:", error);

        mainContent.innerHTML = `
            <section class="page-heading">
                <h1 class="page-title">Unable to Load Page</h1>
                <p class="text-secondary">
                    Please check the page HTML, CSS and JavaScript files.
                </p>
            </section>
        `;

    }

}


/* ==========================================
   UPDATE ACTIVE NAVIGATION
========================================== */

function updateActiveNavigation(pageName) {

    const navigationLinks =
        document.querySelectorAll("[data-page]");

    navigationLinks.forEach(function (link) {

        const isActive = link.dataset.page === pageName;

        link.classList.toggle("active", isActive);

        if (isActive && link.classList.contains("sidebar-link")) {

            link.setAttribute("aria-current", "page");

        } else if (link.classList.contains("sidebar-link")) {

            link.removeAttribute("aria-current");

        }

    });

}


/* ==========================================
   GET PAGE FROM URL HASH
========================================== */

function getPageFromHash() {

    const pageName = window.location.hash.replace("#", "");

    return pageConfiguration[pageName]
        ? pageName
        : "dashboard";

}


/* ==========================================
   NAVIGATION
========================================== */

function navigateToPage(pageName) {

    if (!pageConfiguration[pageName]) {
        return;
    }

    if (window.location.hash !== `#${pageName}`) {

        window.location.hash = pageName;

    } else {

        loadPage(pageName);

    }

}


function setupPageNavigation() {

    document.addEventListener("click", function (event) {

        const link = event.target.closest("[data-page]");

        if (!link) {
            return;
        }

        event.preventDefault();

        const pageName = link.dataset.page;

        navigateToPage(pageName);

    });


    window.addEventListener("hashchange", function () {

        const pageName = getPageFromHash();

        loadPage(pageName);

    });

}


/* ==========================================
   HELP MODAL
========================================== */

function setupHelpModal() {

    const helpModal = document.getElementById("helpModal");

    const openButton = document.getElementById("openHelpModal");

    const closeButton = document.getElementById("closeHelpModal");

    const okButton = document.getElementById("modalOkButton");

    if (!helpModal || !openButton) {
        return;
    }

    const modalContent =
        helpModal.querySelector(".modal-content-box");


    function openModal() {

        helpModal.hidden = false;

        if (modalContent) {
            modalContent.focus();
        }

    }


    function closeModal() {

        helpModal.hidden = true;

        openButton.focus();

    }


    openButton.addEventListener("click", openModal);


    if (closeButton) {
        closeButton.addEventListener("click", closeModal);
    }


    if (okButton) {
        okButton.addEventListener("click", closeModal);
    }


    helpModal.addEventListener("click", function (event) {

        if (event.target === helpModal) {
            closeModal();
        }

    });


    document.addEventListener("keydown", function (event) {

        if (event.key === "Escape" && !helpModal.hidden) {
            closeModal();
        }

    });

}


/* ==========================================
   APPLICATION INITIALIZATION
========================================== */

async function initializeApplication() {

    const authenticated = await checkAuthentication();

    if (!authenticated) {
        return;
    }

    setupLogout();

    setupPageNavigation();

    setupHelpModal();

    checkBackendConnection();

    const initialPage = getPageFromHash();

    await loadPage(initialPage);

}


/* ==========================================
   START APPLICATION
========================================== */

document.addEventListener(
    "DOMContentLoaded",
    initializeApplication
);
