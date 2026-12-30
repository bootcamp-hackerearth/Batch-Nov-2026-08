
"use strict";

document.addEventListener("DOMContentLoaded", () => {

    // Check logged-in employee
    const storedUser = sessionStorage.getItem("posUser");

    if (!storedUser) {
        window.location.replace("/login");
        return;
    }

    let user;

    try {
        user = JSON.parse(storedUser);
    } catch (error) {
        sessionStorage.removeItem("posUser");
        window.location.replace("/login");
        return;
    }

    const header = document.querySelector(".app-header");

    if (!header) {
        console.error("Application header not found.");
        return;
    }

    const employeeName = user.name || user.username || "Employee";
    const employeeRole = user.role || "Employee";
    const initial = employeeName.charAt(0).toUpperCase();

    // Build common employee header
    header.innerHTML = `
        <div class="header-brand">
            <div class="brand-icon">
                <span>RG</span>
            </div>
            <span class="header-brand-name">RetailGrid</span>
        </div>

        <div class="header-actions">

            <span class="header-status">
                POS System Active
            </span>

            <div class="header-user">
                <div class="header-user-avatar">
                    ${initial}
                </div>

                <div class="header-user-details">
                    <span class="header-user-name"></span>
                    <span class="header-user-role"></span>
                </div>
            </div>

            <button type="button" class="header-logout">
                Logout
            </button>

        </div>
    `;

    header.querySelector(".header-user-name").textContent = employeeName;
    header.querySelector(".header-user-role").textContent = employeeRole;

    // Logout functionality
    header.querySelector(".header-logout").addEventListener("click", () => {

        sessionStorage.removeItem("posUser");

        window.location.replace("/login");

    });

});
