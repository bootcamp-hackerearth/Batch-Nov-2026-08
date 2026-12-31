"use strict";

/* ==========================================
   RETAILGRID - COMMON APPLICATION JS
========================================== */

window.API_BASE_URL = "http://127.0.0.1:5000/api/v1";
window.apiFetch = function (url, options = {}) {
    const token = sessionStorage.getItem("posAccessToken");

    const headers = new Headers(options.headers || {});

    if (token) {
        headers.set("Authorization", `Bearer ${token}`);
    }

    return fetch(url, {
        ...options,
        headers
    });
};

const API_BASE_URL = window.API_BASE_URL;

const pageConfiguration = {
    dashboard: {
        title: "Dashboard",
        html: "pages/dashboard.html",
        css: "css/dashboard.css",
        js: "js/dashboard.js"
    },
    transactions: {
        title: "Transactions",
        html: "pages/transactions.html",
        css: "css/transactions.css",
        js: "js/transactions.js"
    },
    returns: {
        title: "Returns",
        html: "pages/returns.html",
        css: "css/returns.css",
        js: "js/returns.js"
    },
    no_receipt_returns: {
        title: "No-Receipt Returns",
        html: "pages/no_receipt_returns.html",
        css: "css/no_receipt_returns.css",
        js: "js/no_receipt_returns.js"
    },
    sync: {
        title: "Offline Sync",
        html: "pages/sync.html",
        css: "css/sync.css",
        js: "js/sync.js"
    },
    reconciliation: {
        title: "Reconciliation",
        html: "pages/reconciliation.html",
        css: "css/reconciliation.css",
        js: "js/reconciliation.js"
    }
};

let currentPage = "";
let pageLoadRequest = 0;
let currentPageScript = null;


/* ==========================================
   AUTHENTICATION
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
    sessionStorage.removeItem("posAccessToken");
    sessionStorage.removeItem("posUser");

    window.location.href = "pages/login.html";
}


async function checkAuthentication() {
    const token = getAccessToken();

    if (!token) {
        redirectToLogin();
        return false;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/auth/me`, {
            method: "GET",
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (!response.ok) {
            redirectToLogin();
            return false;
        }

        const data = await response.json();

        const user = data.user || data;

        sessionStorage.setItem("posUser", JSON.stringify(user));

        displayLoggedInUser();

        return true;

    } catch (error) {
        console.error("Authentication verification failed:", error);

        // Keep the current session if the backend is temporarily unavailable.
        if (getStoredUser()) {
            displayLoggedInUser();
            return true;
        }

        redirectToLogin();
        return false;
    }
}


/* ==========================================
   DISPLAY LOGGED-IN USER
========================================== */

function displayLoggedInUser() {
    const user = getStoredUser();

    if (!user) {
        return;
    }

    const userNameElement = document.getElementById("userName");
    const userRoleElement = document.getElementById("userRole");

    if (userNameElement) {
        userNameElement.textContent =
            user.username || user.name || "User";
    }

    if (userRoleElement) {
        userRoleElement.textContent =
            user.role || "Employee";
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

    logoutButton.addEventListener("click", async function (event) {
        event.preventDefault();

        const token = getAccessToken();

        try {
            if (token) {
                await fetch(`${API_BASE_URL}/auth/logout`, {
                    method: "POST",
                    headers: {
                        "Authorization": `Bearer ${token}`
                    }
                });
            }
        } catch (error) {
            console.error("Logout request failed:", error);
        } finally {
            sessionStorage.removeItem("posAccessToken");
            sessionStorage.removeItem("posUser");

            window.location.href = "pages/login.html";
        }
    });
}


/* ==========================================
   BACKEND CONNECTION STATUS
========================================== */

async function checkBackendConnection() {
    const connectionBadge = document.getElementById("connectionBadge");

    try {
        const response = await fetch(`${API_BASE_URL}/health`);

        if (!response.ok) {
            throw new Error("Backend is unavailable.");
        }

        if (connectionBadge) {
            connectionBadge.textContent = "Connected";
            connectionBadge.classList.remove("disconnected");
            connectionBadge.classList.add("connected");
        }

        return true;

    } catch (error) {
        console.error("Backend connection failed:", error);

        if (connectionBadge) {
            connectionBadge.textContent = "Disconnected";
            connectionBadge.classList.remove("connected");
            connectionBadge.classList.add("disconnected");
        }

        return false;
    }
}


/* ==========================================
   SIDEBAR ACTIVE NAVIGATION
========================================== */

function updateActiveNavigation(pageName) {
    const navigationLinks = document.querySelectorAll("[data-page]");

    navigationLinks.forEach(function (link) {
        const isActive = link.dataset.page === pageName;

        link.classList.toggle("active", isActive);

        if (isActive) {
            link.setAttribute("aria-current", "page");
        } else {
            link.removeAttribute("aria-current");
        }
    });
}


/* ==========================================
   LOAD PAGE JAVASCRIPT
========================================== */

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
        script.async = false;

        script.onload = function () {
            currentPageScript = script;
            resolve();
        };

        script.onerror = function () {
            console.error(`Unable to load page script: ${scriptPath}`);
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

    if (!page) {
        console.error("Invalid page:", pageName);
        return;
    }

    const mainContent = document.getElementById("mainContent");
    const pageStylesheet = document.getElementById("pageStylesheet");

    if (!mainContent || !pageStylesheet) {
        console.error("Main content or page stylesheet element is missing.");
        return;
    }

    const requestNumber = ++pageLoadRequest;

    mainContent.innerHTML = `
        <section class="page-heading">
            <h1 class="page-title">Loading ${page.title}...</h1>
        </section>
    `;

    try {
        const response = await fetch(page.html);

        if (!response.ok) {
            throw new Error(`Unable to load ${page.html}`);
        }

        const html = await response.text();

        // Ignore an older request if another page was selected.
        if (requestNumber !== pageLoadRequest) {
            return;
        }

        mainContent.innerHTML = html;

        pageStylesheet.href = page.css;

        document.title = `RetailGrid | ${page.title}`;

        currentPage = pageName;

        updateActiveNavigation(pageName);

        await loadPageScript(page.js);

        if (requestNumber !== pageLoadRequest) {
            return;
        }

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

        if (requestNumber !== pageLoadRequest) {
            return;
        }

        mainContent.innerHTML = `
            <section class="page-heading">
                <h1 class="page-title">Unable to Load Page</h1>
                <p>Please check whether the page HTML file exists.</p>
            </section>
        `;
    }
}


/* ==========================================
   PAGE NAVIGATION
========================================== */

function getPageFromHash() {
    const pageName = window.location.hash.replace("#", "");

    return pageConfiguration[pageName] ? pageName : "dashboard";
}


function navigateToPage(pageName) {
    if (!pageConfiguration[pageName]) {
        return;
    }

    if (window.location.hash !== `#${pageName}`) {
        window.location.hash = pageName;
        return;
    }

    if (currentPage !== pageName) {
        loadPage(pageName);
    }
}


function setupPageNavigation() {
    document.addEventListener("click", function (event) {
        const navigationLink = event.target.closest("[data-page]");

        if (!navigationLink) {
            return;
        }

        event.preventDefault();

        const pageName = navigationLink.dataset.page;

        navigateToPage(pageName);
    });

    window.addEventListener("hashchange", function () {
        const pageName = getPageFromHash();

        if (currentPage !== pageName) {
            loadPage(pageName);
        }
    });
}


/* ==========================================
   HELP MODAL
========================================== */

function setupHelpModal() {
    const openButton = document.getElementById("openHelpModal");
    const helpModal = document.getElementById("helpModal");
    const closeButton = document.getElementById("closeHelpModal");
    const okButton = document.getElementById("modalOkButton");

    if (!helpModal) {
        return;
    }

    function openModal() {
        helpModal.classList.add("show");
        helpModal.style.display = "flex";
        helpModal.setAttribute("aria-hidden", "false");
    }

    function closeModal() {
        helpModal.classList.remove("show");
        helpModal.style.display = "none";
        helpModal.setAttribute("aria-hidden", "true");
    }

    if (openButton) {
        openButton.addEventListener("click", openModal);
    }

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
        if (event.key === "Escape") {
            closeModal();
        }
    });
}


/* ==========================================
   APPLICATION STARTUP
========================================== */

document.addEventListener("DOMContentLoaded", async function () {
    const authenticated = await checkAuthentication();

    if (!authenticated) {
        return;
    }

    displayLoggedInUser();

    setupLogout();
    setupPageNavigation();
    setupHelpModal();

    await checkBackendConnection();

    const initialPage = getPageFromHash();

    await loadPage(initialPage);
});