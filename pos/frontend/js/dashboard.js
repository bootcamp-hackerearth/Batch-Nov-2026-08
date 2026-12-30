
"use strict";

/* ==========================================
   RETAILGRID - DASHBOARD JS
========================================== */

const DASHBOARD_API_URL = `${window.API_BASE_URL}/dashboard/summary`;


/* ==========================================
   UPDATE DASHBOARD API STATUS
========================================== */

async function updateDashboardAPIStatus() {
    const apiStatus = document.getElementById("apiStatus");

    if (!apiStatus) {
        return;
    }

    try {
        const response = await fetch(`${window.API_BASE_URL}/health`);

        if (!response.ok) {
            throw new Error("Backend is unavailable.");
        }

        apiStatus.textContent = "API is running";

        // Green success message
        apiStatus.className = "alert alert-success";

    } catch (error) {
        console.error("Dashboard API status error:", error);

        apiStatus.textContent = "API is not responding";

        // Red error message
        apiStatus.className = "alert alert-danger";
    }
}


/* ==========================================
   LOAD DASHBOARD SUMMARY
========================================== */

async function loadDashboardSummary() {
    const token = sessionStorage.getItem("posAccessToken");

    if (!token) {
        return;
    }

    try {
        const response = await fetch(DASHBOARD_API_URL, {
            method: "GET",
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });

        if (response.status === 401) {
            sessionStorage.removeItem("posAccessToken");
            sessionStorage.removeItem("posUser");

            window.location.href = "pages/login.html";
            return;
        }

        if (!response.ok) {
            throw new Error("Unable to load dashboard summary.");
        }

        const result = await response.json();

        // Supports APIs that return either the summary directly
        // or inside a "data" property.
        const summary = result.data || result;

        updateDashboardCard(
            "totalTransactions",
            summary.total_transactions
        );

        updateDashboardCard(
            "totalTransactionLines",
            summary.total_transaction_lines
        );

        updateDashboardCard(
            "totalTenders",
            summary.total_tenders
        );

        updateDashboardCard(
            "totalApprovals",
            summary.total_approvals
        );

    } catch (error) {
        console.error("Dashboard summary error:", error);

        updateDashboardCard("totalTransactions", "—");
        updateDashboardCard("totalTransactionLines", "—");
        updateDashboardCard("totalTenders", "—");
        updateDashboardCard("totalApprovals", "—");
    }
}


/* ==========================================
   UPDATE DASHBOARD CARD
========================================== */

function updateDashboardCard(elementId, value) {
    const element = document.getElementById(elementId);

    if (!element) {
        return;
    }

    element.textContent =
        value !== undefined && value !== null ? value : 0;
}


/* ==========================================
   INITIALIZE DASHBOARD
========================================== */

async function initializeDashboard() {
    const dashboardContent =
        document.getElementById("totalTransactions");

    // Avoid running dashboard functions on other pages.
    if (!dashboardContent) {
        return;
    }

    await Promise.all([
        updateDashboardAPIStatus(),
        loadDashboardSummary()
    ]);
}


// app.js loads this file after dashboard.html is inserted.
initializeDashboard();
