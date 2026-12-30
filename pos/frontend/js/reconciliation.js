/* ==========================================
   POS CENTRAL
   SPRINT 3 - RECONCILIATION JAVASCRIPT
========================================== */

document.addEventListener("DOMContentLoaded", () => {

    // ======================================
    // 1. API CONFIGURATION
    // ======================================

    const API_URL =
        "http://127.0.0.1:5000/api/v1/reconciliation";


    // ======================================
    // 2. GET HTML ELEMENTS
    // ======================================

    const reconciliationForm =
        document.getElementById("reconciliationForm");

    const message =
        document.getElementById("reconciliationMessage");

    const results =
        document.getElementById("reconciliationResults");

    const loadButton =
        document.getElementById("loadReconciliationBtn");

    const searchInput =
        document.getElementById("reconciliationSearch");

    const tableBody =
        document.getElementById("reconciliationTableBody");

    const noSearchResults =
        document.getElementById("noSearchResults");


    // Stores the latest API response for client-side searching.
    let reconciliationData = null;

    // Stores the debounce timer.
    let searchTimer = null;


    // ======================================
    // 3. DISPLAY API MESSAGE
    // ======================================

    function showMessage(text, type = "danger") {

        message.className = `alert alert-${type}`;

        message.textContent = text;

    }


    function hideMessage() {

        message.className = "alert d-none";

        message.textContent = "";

    }


    // ======================================
    // 4. FORMAT CURRENCY
    // ======================================

    function formatCurrency(amount) {

        return Number(amount).toLocaleString("en-IN", {

            style: "currency",

            currency: "INR",

            minimumFractionDigits: 2,

            maximumFractionDigits: 2

        });

    }


    // ======================================
    // 5. CREATE TABLE ROW
    // ======================================

    function createTableRow(label, value, isTotal = false) {

        const row = document.createElement("tr");

        if (isTotal) {
            row.classList.add("total-row");
        }

        const heading = document.createElement("th");

        heading.scope = "row";

        heading.textContent = label;


        const amountCell = document.createElement("td");

        amountCell.classList.add("amount-cell");

        amountCell.textContent = formatCurrency(value);


        row.appendChild(heading);

        row.appendChild(amountCell);

        return row;

    }


    // ======================================
    // 6. DISPLAY RECONCILIATION TABLE
    // ======================================

    function displayReconciliation(data) {

        tableBody.replaceChildren();


        const rows = [

            {
                label: "Sales Total",
                value: data.sales_total
            },

            {
                label: "Receipt Refund Total",
                value: data.receipt_refund_total
            },

            {
                label: "No-Receipt Refund Total",
                value: data.no_receipt_refund_total
            },

            {
                label: "Total Refund",
                value: data.refund_total
            },

            {
                label: "Tender Total",
                value: data.tender_total
            },

            {
                label: "Change Given",
                value: data.change_given
            },

            {
                label: "Net Sales",
                value: data.net_sales,
                total: true
            },

            {
                label: "Net Tenders",
                value: data.net_tenders,
                total: true
            },

            {
                label: "Difference",
                value: data.difference,
                total: true
            }

        ];


        rows.forEach(item => {

            const row = createTableRow(
                item.label,
                item.value,
                item.total
            );

            tableBody.appendChild(row);

        });


        // Update store and till information.
        document.getElementById("resultStoreId").textContent =
            data.store_id;

        document.getElementById("resultTillId").textContent =
            data.till_id;

        document.getElementById("resultBusinessDate").textContent =
            data.business_date;

        document.getElementById("transactionCount").textContent =
            data.transaction_count;


        // Display balance status.
        const balanceStatus =
            document.getElementById("balanceStatus");


        if (data.balanced === true) {

            balanceStatus.textContent = "Balanced";

            balanceStatus.className = "badge bg-success";

        } else {

            balanceStatus.textContent = "Not Balanced";

            balanceStatus.className = "badge bg-danger";

        }


        // Show result section.
        results.hidden = false;

        // Clear previous search.
        searchInput.value = "";

        noSearchResults.classList.add("d-none");

    }


    // ======================================
    // 7. FETCH RECONCILIATION DATA
    // ======================================

    reconciliationForm.addEventListener(
        "submit",
        async event => {

            event.preventDefault();

            hideMessage();

            reconciliationForm.classList.add("was-validated");


            // HTML5 validation.
            if (!reconciliationForm.checkValidity()) {

                showMessage(
                    "Please enter the store ID, till ID and business date.",
                    "danger"
                );

                reconciliationForm.reportValidity();

                return;

            }


            const storeId =
                document.getElementById("storeId").value.trim();

            const tillId =
                document.getElementById("tillId").value.trim();

            const businessDate =
                document.getElementById("businessDate").value;


            // Build query parameters.
            const params = new URLSearchParams({

                store_id: storeId,

                till_id: tillId,

                date: businessDate

            });


            const requestUrl = `${API_URL}?${params.toString()}`;


            loadButton.disabled = true;

            loadButton.textContent = "Loading...";


            try {

                const response = await fetch(requestUrl, {

                    method: "GET",

                    headers: {

                        "Accept": "application/json"

                    }

                });


                const data = await response.json();


                if (!response.ok) {

                    throw new Error(
                        data.error || "Unable to load reconciliation data."
                    );

                }


                reconciliationData = data;

                displayReconciliation(data);

                showMessage(
                    "Reconciliation data loaded successfully.",
                    "success"
                );

            } catch (error) {

                console.error(
                    "Reconciliation API error:",
                    error
                );

                reconciliationData = null;

                results.hidden = true;

                showMessage(
                    error.message ||
                    "Unable to connect to the POS backend.",
                    "danger"
                );

            } finally {

                loadButton.disabled = false;

                loadButton.textContent =
                    "Load Reconciliation";

            }

        }
    );


    // ======================================
    // 8. SEARCH / FILTER TABLE
    // ======================================

    function filterReconciliationTable() {

        if (!reconciliationData) {
            return;
        }

        const searchText =
            searchInput.value.trim().toLowerCase();


        const rows = [
            ...tableBody.querySelectorAll("tr")
        ];


        let visibleCount = 0;


        rows.forEach(row => {

            const rowText =
                row.textContent.toLowerCase();

            const matches =
                rowText.includes(searchText);

            row.hidden = !matches;

            if (matches) {
                visibleCount++;
            }

        });


        noSearchResults.classList.toggle(
            "d-none",
            visibleCount !== 0
        );

    }


    // ======================================
    // 9. DEBOUNCE SEARCH - 300 MS
    // ======================================

    searchInput.addEventListener("input", () => {

        clearTimeout(searchTimer);

        searchTimer = setTimeout(() => {

            filterReconciliationTable();

        }, 300);

    });


});