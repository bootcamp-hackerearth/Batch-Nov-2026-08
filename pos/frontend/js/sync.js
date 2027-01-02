
"use strict";

/* ==========================================
   RETAILGRID - OFFLINE SYNCHRONIZATION
   Dynamically loaded by app.js
========================================== */

(function () {

    // ======================================
    // CONFIGURATION
    // ======================================

    const DB_NAME = "RetailGridPOS";
    const DB_VERSION = 1;
    const STORE_NAME = "offlineTransactions";
    const BATCH_SIZE = 500;

    let database = null;
    let transactions = [];
    let isSynchronizing = false;


    // ======================================
    // 1. GET PAGE ELEMENTS
    // ======================================

    const syncMessage = document.getElementById("syncMessage");
    const transactionsBody = document.getElementById("syncTransactionsBody");

    const pendingCount = document.getElementById("pendingCount");
    const syncedCount = document.getElementById("syncedCount");
    const failedCount = document.getElementById("failedCount");

    const syncAllBtn = document.getElementById("syncAllBtn");
    const retryFailedBtn = document.getElementById("retryFailedBtn");
    const refreshSyncBtn = document.getElementById("refreshSyncBtn");

    const statusFilter = document.getElementById("syncStatusFilter");

    const emptyMessage = document.getElementById("syncEmptyMessage");

    const detailsSection = document.getElementById("syncDetailsSection");
    const detailsContent = document.getElementById("syncDetailsContent");
    const closeDetailsBtn = document.getElementById("closeSyncDetailsBtn");

    const syncResults = document.getElementById("syncResults");

    const resultSyncedCount = document.getElementById("resultSyncedCount");
    const resultDuplicateCount = document.getElementById("resultDuplicateCount");
    const resultRejectedCount = document.getElementById("resultRejectedCount");
    const rejectedList = document.getElementById("rejectedList");


    // Stop if this script is loaded without the Sync page.
    if (!transactionsBody || !syncMessage) {
        console.warn("RetailGrid Sync page elements were not found.");
        return;
    }


    // ======================================
    // 2. DISPLAY MESSAGE
    // ======================================

    function showMessage(message, type = "success") {

        syncMessage.textContent = message;
        syncMessage.className = `alert alert-${type}`;
        syncMessage.classList.remove("d-none");

    }


    function hideMessage() {

        syncMessage.textContent = "";
        syncMessage.className = "alert d-none";

    }


    // ======================================
    // 3. OPEN INDEXEDDB
    // ======================================

    function openDatabase() {

        return new Promise((resolve, reject) => {

            if (!window.indexedDB) {
                reject(new Error("IndexedDB is not supported by this browser."));
                return;
            }

            const request = indexedDB.open(DB_NAME, DB_VERSION);

            request.onupgradeneeded = event => {

                const db = event.target.result;

                if (!db.objectStoreNames.contains(STORE_NAME)) {

                    db.createObjectStore(STORE_NAME, {
                        keyPath: "txn_id"
                    });

                }

            };

            request.onsuccess = () => {

                resolve(request.result);

            };

            request.onerror = () => {

                reject(request.error || new Error("Unable to open IndexedDB."));

            };

            request.onblocked = () => {

                reject(new Error(
                    "Offline database is blocked. Close other RetailGrid tabs and try again."
                ));

            };

        });

    }


    // ======================================
    // 4. READ ALL TRANSACTIONS
    // ======================================

    function getAllTransactions() {

        return new Promise((resolve, reject) => {

            const transaction = database.transaction(
                STORE_NAME,
                "readonly"
            );

            const store = transaction.objectStore(STORE_NAME);
            const request = store.getAll();

            request.onsuccess = () => {

                resolve(request.result || []);

            };

            request.onerror = () => {

                reject(request.error);

            };

        });

    }


    // ======================================
    // 5. UPDATE TRANSACTION
    // ======================================

    function updateTransaction(record) {

        return new Promise((resolve, reject) => {

            const transaction = database.transaction(
                STORE_NAME,
                "readwrite"
            );

            transaction.objectStore(STORE_NAME).put(record);

            transaction.oncomplete = () => resolve();

            transaction.onerror = () => {
                reject(transaction.error);
            };

            transaction.onabort = () => {
                reject(transaction.error);
            };

        });

    }


    // ======================================
    // 6. FORMAT CURRENCY
    // ======================================

    function formatCurrency(value) {

        return Number(value || 0).toLocaleString("en-IN", {
            style: "currency",
            currency: "INR"
        });

    }


    // ======================================
    // 7. UPDATE SUMMARY COUNTS
    // ======================================

    function updateSummary() {

        const pending = transactions.filter(
            item => !item.sync_status || item.sync_status === "pending"
        ).length;

        const synced = transactions.filter(
            item => item.sync_status === "synced"
        ).length;

        const failed = transactions.filter(
            item => item.sync_status === "failed"
        ).length;

        pendingCount.textContent = pending;
        syncedCount.textContent = synced;
        failedCount.textContent = failed;

    }


    // ======================================
    // 8. DISPLAY TRANSACTIONS
    // ======================================

    function renderTransactions() {

        transactionsBody.replaceChildren();

        const filter = statusFilter.value;

        const filtered = transactions.filter(item => {

            const status = item.sync_status || "pending";

            return filter === "all" || status === filter;

        });

        emptyMessage.classList.toggle(
            "d-none",
            filtered.length > 0
        );

        if (filtered.length === 0) {

            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 7;
            cell.className = "text-center text-secondary";
            cell.textContent = "No transactions found.";

            row.appendChild(cell);
            transactionsBody.appendChild(row);

            updateSummary();
            return;

        }


        filtered.forEach(item => {

            const row = document.createElement("tr");

            // Transaction ID
            const idCell = document.createElement("td");
            idCell.textContent = item.txn_id || "-";

            // Business Date
            const dateCell = document.createElement("td");
            dateCell.textContent = item.business_date || "-";

            // Cashier
            const cashierCell = document.createElement("td");
            cashierCell.textContent = item.cashier_id || "-";

            // Amount
            const amountCell = document.createElement("td");

            amountCell.textContent = formatCurrency(
                item.grand_total
            );

            // Status
            const statusCell = document.createElement("td");
            const badge = document.createElement("span");

            const status = item.sync_status || "pending";

            if (status === "synced") {

                badge.className = "badge bg-success";

            } else if (status === "failed") {

                badge.className = "badge bg-danger";

            } else {

                badge.className = "badge bg-warning text-dark";

            }

            badge.textContent = status;

            statusCell.appendChild(badge);

            // Message
            const messageCell = document.createElement("td");

            messageCell.textContent = item.sync_error || "-";

            // Actions
            const actionsCell = document.createElement("td");

            const viewButton = document.createElement("button");

            viewButton.type = "button";
            viewButton.className = "btn btn-sm btn-outline-primary me-1";
            viewButton.textContent = "View Details";

            viewButton.addEventListener("click", () => {

                showDetails(item);

            });

            actionsCell.appendChild(viewButton);


            // Individual Sync Button
            if (status === "pending" || status === "failed") {

                const syncButton = document.createElement("button");

                syncButton.type = "button";
                syncButton.className = "btn btn-sm btn-primary mt-1";
                syncButton.textContent = "Sync";
                syncButton.disabled = isSynchronizing;

                syncButton.addEventListener("click", async () => {

                    await synchronizeBatch([item]);

                });

                actionsCell.appendChild(syncButton);

            }

            row.append(
                idCell,
                dateCell,
                cashierCell,
                amountCell,
                statusCell,
                messageCell,
                actionsCell
            );

            transactionsBody.appendChild(row);

        });

        updateSummary();

    }


    // ======================================
    // 9. VIEW TRANSACTION DETAILS
    // ======================================

    function showDetails(item) {

        detailsContent.textContent = JSON.stringify(
            item,
            null,
            2
        );

        detailsSection.hidden = false;

        detailsSection.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    }


    // ======================================
    // 10. LOAD TRANSACTIONS
    // ======================================

    async function loadTransactions() {

        try {

            transactions = await getAllTransactions();

            renderTransactions();

        } catch (error) {

            console.error("IndexedDB loading error:", error);

            showMessage(
                "Unable to load offline transactions: " + error.message,
                "danger"
            );

        }

    }


    // ======================================
    // 11. UPDATE BUTTON STATES
    // ======================================

    function updateButtonStates() {

        syncAllBtn.disabled = isSynchronizing;
        retryFailedBtn.disabled = isSynchronizing;
        refreshSyncBtn.disabled = isSynchronizing;

        if (isSynchronizing) {
            syncAllBtn.textContent = "Synchronizing...";
        } else {
            syncAllBtn.textContent = "Sync All Pending";
        }

    }


    // ======================================
    // 12. SHOW SYNC RESULTS
    // ======================================

    function displaySyncResults(result) {

        const synced = result.synced || [];
        const duplicates = result.duplicates || [];
        const rejected = result.rejected || [];

        resultSyncedCount.textContent = synced.length;

        resultDuplicateCount.textContent = duplicates.length;

        resultRejectedCount.textContent = rejected.length;

        rejectedList.replaceChildren();

        rejected.forEach(item => {

            const listItem = document.createElement("li");

            listItem.textContent =
                `${item.txn_id || "Unknown ID"}: ${item.reason || "Rejected"}`;

            rejectedList.appendChild(listItem);

        });

        syncResults.hidden = false;

    }


    // ======================================
    // 13. SYNCHRONIZE A BATCH
    // ======================================

    async function synchronizeBatch(batch) {

        if (isSynchronizing) {
            return;
        }

        if (!batch.length) {

            showMessage(
                "There are no transactions to synchronize.",
                "warning"
            );

            return;

        }

        if (batch.length > BATCH_SIZE) {

            showMessage(
                "A maximum of 500 transactions can be synchronized at once.",
                "warning"
            );

            return;

        }

        if (typeof window.apiFetch !== "function") {

            showMessage(
                "API helper is unavailable. Check your script loading order.",
                "danger"
            );

            return;

        }

        isSynchronizing = true;
        updateButtonStates();
        hideMessage();

        try {

            const payload = {

                transactions: batch.map(item => {

                    const {
                        sync_status,
                        sync_error,
                        created_at,
                        updated_at,
                        synced_at,
                        ...transaction
                    } = item;

                    return transaction;

                })

            };


            // Send transactions to Flask backend
            const response = await window.apiFetch(
                `${window.API_BASE_URL}/sync`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify(payload)
                }
            );


            let result;

            try {

                result = await response.json();

            } catch (error) {

                throw new Error(
                    "The server returned an invalid response."
                );

            }


            if (!response.ok) {

                throw new Error(
                    result.error || "Synchronization request failed."
                );

            }


            const syncedIds = new Set(result.synced || []);

            const duplicateIds = new Set(result.duplicates || []);

            const rejectedMap = new Map(
                (result.rejected || []).map(item => [
                    item.txn_id,
                    item.reason || "Transaction rejected."
                ])
            );


            // Update each local transaction
            for (const item of batch) {

                if (syncedIds.has(item.txn_id)) {

                    item.sync_status = "synced";
                    item.sync_error = null;
                    item.synced_at = new Date().toISOString();

                } else if (duplicateIds.has(item.txn_id)) {

                    item.sync_status = "synced";

                    item.sync_error =
                        "Already exists in central database.";

                    item.synced_at = new Date().toISOString();

                } else if (rejectedMap.has(item.txn_id)) {

                    item.sync_status = "failed";

                    item.sync_error = rejectedMap.get(item.txn_id);

                } else {

                    item.sync_status = "failed";

                    item.sync_error =
                        "No result returned by the server.";

                }

                await updateTransaction(item);

            }


            displaySyncResults(result);

            await loadTransactions();


            if ((result.rejected || []).length > 0) {

                showMessage(
                    "Synchronization completed with rejected transactions. Review the failure reasons.",
                    "warning"
                );

            } else {

                showMessage(
                    "Synchronization request completed successfully.",
                    "success"
                );

            }

        } catch (error) {

            console.error("Synchronization error:", error);

            // Keep the transaction locally for retry.
            for (const item of batch) {

                item.sync_status = "failed";

                item.sync_error =
                    error.message || "Network error";

                try {

                    await updateTransaction(item);

                } catch (storageError) {

                    console.error(
                        "Unable to update local transaction:",
                        storageError
                    );

                }

            }

            await loadTransactions();

            showMessage(
                error.message || "Unable to synchronize transactions.",
                "danger"
            );

        } finally {

            isSynchronizing = false;
            updateButtonStates();

            renderTransactions();

        }

    }


    // ======================================
    // 14. SYNC ALL PENDING
    // ======================================

    async function syncAllPending() {

        const pending = transactions.filter(
            item => !item.sync_status || item.sync_status === "pending"
        );

        if (!pending.length) {

            showMessage(
                "No pending transactions are available.",
                "warning"
            );

            return;

        }

        for (
            let index = 0;
            index < pending.length;
            index += BATCH_SIZE
        ) {

            const batch = pending.slice(
                index,
                index + BATCH_SIZE
            );

            await synchronizeBatch(batch);

        }

    }


    // ======================================
    // 15. RETRY FAILED TRANSACTIONS
    // ======================================

    async function retryFailedTransactions() {

        const failed = transactions.filter(
            item => item.sync_status === "failed"
        );

        if (!failed.length) {

            showMessage(
                "No failed transactions are available.",
                "warning"
            );

            return;

        }

        for (
            let index = 0;
            index < failed.length;
            index += BATCH_SIZE
        ) {

            const batch = failed.slice(
                index,
                index + BATCH_SIZE
            );

            await synchronizeBatch(batch);

        }

    }


    // ======================================
    // 16. EVENT LISTENERS
    // ======================================

    closeDetailsBtn.addEventListener("click", () => {

        detailsSection.hidden = true;

    });


    syncAllBtn.addEventListener("click", async () => {

        await syncAllPending();

    });


    retryFailedBtn.addEventListener("click", async () => {

        await retryFailedTransactions();

    });


    refreshSyncBtn.addEventListener("click", async () => {

        hideMessage();

        await loadTransactions();

        showMessage(
            "Offline transactions refreshed.",
            "success"
        );

    });


    statusFilter.addEventListener("change", () => {

        renderTransactions();

    });


    // ======================================
    // 17. INITIALIZE SYNC PAGE
    // ======================================

    async function initializeSyncPage() {

        try {

            database = await openDatabase();

            await loadTransactions();

        } catch (error) {

            console.error(
                "Sync initialization error:",
                error
            );

            showMessage(
                "Unable to open offline storage: " + error.message,
                "danger"
            );

        }

    }


    // Run immediately because app.js loads this
    // script after the page fragment is inserted.
    initializeSyncPage();


})();
