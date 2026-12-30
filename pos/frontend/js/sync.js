
/* ==========================================
   POS CENTRAL
   SPRINT 3 - SYNCHRONIZATION JAVASCRIPT
========================================== */

document.addEventListener("DOMContentLoaded", () => {

    const API_URL = "http://127.0.0.1:5000/api/v1/sync";

    const syncForm = document.getElementById("syncForm");
    const productContainer = document.getElementById("productContainer");

    const addProductBtn = document.getElementById("addProductBtn");
    const syncButton = document.getElementById("syncButton");
    const paymentMethod = document.getElementById("paymentMethod");
    const paymentReference = document.getElementById("paymentReference");

    const syncMessage = document.getElementById("syncMessage");
    const syncResults = document.getElementById("syncResults");

    const approvalWarning = document.getElementById("approvalWarning");


    // ======================================
    // 1. SET DEFAULT BUSINESS DATE
    // ======================================

    const today = new Date();

    const localDate = [
        today.getFullYear(),
        String(today.getMonth() + 1).padStart(2, "0"),
        String(today.getDate()).padStart(2, "0")
    ].join("-");

    document.getElementById("businessDate").value = localDate;


    // ======================================
    // 2. DISPLAY MESSAGE
    // ======================================

    function showMessage(message, type = "success") {

        syncMessage.className = `alert alert-${type}`;
        syncMessage.textContent = message;

        syncMessage.scrollIntoView({
            behavior: "smooth",
            block: "nearest"
        });

    }


    function hideMessage() {

        syncMessage.className = "alert d-none";
        syncMessage.textContent = "";

    }


    // ======================================
    // 3. FORMAT CURRENCY
    // ======================================

    function formatCurrency(amount) {

        return Number(amount).toLocaleString("en-IN", {
            style: "currency",
            currency: "INR"
        });

    }


    // ======================================
    // 4. GET PRODUCT ROWS
    // ======================================

    function getProductRows() {

        return [...productContainer.querySelectorAll(".product-row")];

    }


    // ======================================
    // 5. UPDATE LINE NUMBERS
    // ======================================

    function updateLineNumbers() {

        const rows = getProductRows();

        rows.forEach((row, index) => {

            row.querySelector(".line-no").value = index + 1;

            row.querySelector(".remove-product").disabled =
                rows.length === 1;

        });

    }


    // ======================================
    // 6. CALCULATE TRANSACTION TOTALS
    // ======================================

    function calculateTotals() {

        let subtotal = 0;
        let discountTotal = 0;
        let taxTotal = 0;

        let requiresApproval = false;

        const rows = getProductRows();

        rows.forEach(row => {

            const qty = Number(row.querySelector(".qty").value) || 0;

            const unitPrice =
                Number(row.querySelector(".unit-price").value) || 0;

            const discount =
                Number(row.querySelector(".discount").value) || 0;

            const taxRate =
                Number(row.querySelector(".tax-rate").value) || 0;

            const lineSubtotal = qty * unitPrice;

            const lineDiscount = lineSubtotal * discount / 100;

            const taxableAmount = lineSubtotal - lineDiscount;

            const lineTax = taxableAmount * taxRate / 100;

            const lineTotal = taxableAmount + lineTax;

            subtotal += lineSubtotal;
            discountTotal += lineDiscount;
            taxTotal += lineTax;

            if (discount > 10) {
                requiresApproval = true;
            }

            row.querySelector(".line-total").textContent =
                `Line Total: ${formatCurrency(lineTotal)}`;

        });


        const grandTotal = subtotal - discountTotal + taxTotal;

        const discountPercentage = subtotal > 0
            ? (discountTotal / subtotal) * 100
            : 0;

        if (discountPercentage > 15) {
            requiresApproval = true;
        }


        document.getElementById("subtotal").textContent =
            formatCurrency(subtotal);

        document.getElementById("discountTotal").textContent =
            formatCurrency(discountTotal);

        document.getElementById("taxTotal").textContent =
            formatCurrency(taxTotal);

        document.getElementById("grandTotal").textContent =
            formatCurrency(grandTotal);

        document.getElementById("discountPercentage").textContent =
            `Total discount: ${discountPercentage.toFixed(2)}%`;


        document.getElementById("paymentAmount").value =
            grandTotal > 0 ? grandTotal.toFixed(2) : "";


        approvalWarning.classList.toggle(
            "d-none",
            !requiresApproval
        );


        return {
            subtotal,
            discountTotal,
            taxTotal,
            grandTotal,
            requiresApproval
        };

    }


    // ======================================
    // 7. ADD PRODUCT ROW
    // ======================================

    addProductBtn.addEventListener("click", () => {

        const firstRow = getProductRows()[0];

        const newRow = firstRow.cloneNode(true);

        newRow.querySelector(".line-no").value = "";

        newRow.querySelector(".sku-id").value = "";

        newRow.querySelector(".qty").value = "1";

        newRow.querySelector(".unit-price").value = "";

        newRow.querySelector(".discount").value = "0";

        newRow.querySelector(".tax-rate").value = "5";

        newRow.querySelector(".line-total").textContent =
            "Line Total: ₹0.00";

        newRow.querySelector(".remove-product").disabled = false;

        productContainer.appendChild(newRow);

        updateLineNumbers();

        calculateTotals();

    });


    // ======================================
    // 8. REMOVE PRODUCT ROW
    // ======================================

    productContainer.addEventListener("click", event => {

        if (event.target.classList.contains("remove-product")) {

            const rows = getProductRows();

            if (rows.length > 1) {

                event.target.closest(".product-row").remove();

                updateLineNumbers();

                calculateTotals();

            }

        }

    });


    // ======================================
    // 9. RECALCULATE WHEN INPUT CHANGES
    // ======================================

    productContainer.addEventListener("input", () => {

        calculateTotals();

    });

    productContainer.addEventListener("change", () => {

        calculateTotals();

    });


    // ======================================
    // 10. PAYMENT REFERENCE VALIDATION
    // ======================================

    function validatePaymentReference() {

        const method = paymentMethod.value;

        const needsReference = method !== "cash";

        paymentReference.required = needsReference;

        if (needsReference) {

            paymentReference.placeholder =
                "Enter payment reference";

        } else {

            paymentReference.placeholder =
                "Not required for cash";

        }

    }

    paymentMethod.addEventListener(
        "change",
        validatePaymentReference
    );


    // ======================================
    // 11. BUILD TRANSACTION LINES
    // ======================================

    function buildTransactionLines() {

        return getProductRows().map((row, index) => {

            return {

                line_no: index + 1,

                sku_id: row.querySelector(".sku-id")
                    .value.trim(),

                qty: Number(row.querySelector(".qty").value),

                unit_price: Number(
                    row.querySelector(".unit-price").value
                ).toFixed(2),

                line_discount_pct: Number(
                    row.querySelector(".discount").value
                ).toFixed(2),

                tax_rate: Number(
                    row.querySelector(".tax-rate").value
                )

            };

        });

    }


    // ======================================
    // 12. SUBMIT SYNCHRONIZATION
    // ======================================

    syncForm.addEventListener("submit", async event => {

        event.preventDefault();

        hideMessage();

        syncForm.classList.add("was-validated");

        // HTML5 validation
        if (!syncForm.checkValidity()) {

            showMessage(
                "Please complete all required fields correctly.",
                "danger"
            );

            syncForm.reportValidity();

            return;

        }


        // Check numeric product values
        const rows = getProductRows();

        for (const row of rows) {

            const qty = Number(row.querySelector(".qty").value);

            const price = Number(
                row.querySelector(".unit-price").value
            );

            const discount = Number(
                row.querySelector(".discount").value
            );

            if (
                !Number.isInteger(qty) ||
                qty < 1 ||
                !Number.isFinite(price) ||
                price <= 0 ||
                !Number.isFinite(discount) ||
                discount < 0 ||
                discount > 100
            ) {

                showMessage(
                    "Check product quantity, price and discount values.",
                    "danger"
                );

                return;

            }

        }


        // Calculate totals
        const totals = calculateTotals();


        // Sync endpoint rejects transactions requiring approval
        if (totals.requiresApproval) {

            showMessage(
                "Synchronization stopped: manager approval is required for this discount.",
                "warning"
            );

            return;

        }


        // Sync API validates tender totals.
        // Open transactions cannot be submitted with a payment tender.
        if (document.getElementById("transactionStatus").value !== "completed") {

            showMessage(
                "Please select Completed. This synchronization form sends completed transactions with payment details.",
                "warning"
            );

            return;

        }


        if (totals.grandTotal <= 0) {

            showMessage(
                "The transaction total must be greater than zero.",
                "danger"
            );

            return;

        }


        // Generate UUID
        const transactionId = crypto.randomUUID();


        // Build transaction object
        const transaction = {

            txn_id: transactionId,

            status: "completed",

            store_id: document.getElementById("storeId")
                .value.trim(),

            till_id: document.getElementById("tillId")
                .value.trim(),

            cashier_id: document.getElementById("cashierId")
                .value.trim(),

            business_date: document.getElementById("businessDate")
                .value,

            offline: true,

            lines: buildTransactionLines(),

            tenders: [

                {

                    seq: 1,

                    method: paymentMethod.value,

                    amount: totals.grandTotal.toFixed(2),

                    ...(paymentMethod.value !== "cash"
                        ? {
                            reference: paymentReference.value.trim()
                        }
                        : {})

                }

            ]

        };


        // Backend expects an object containing transactions array
        const requestBody = {

            transactions: [transaction]

        };


        // Disable button during request
        syncButton.disabled = true;

        syncButton.textContent = "Synchronizing...";


        try {

            const response = await fetch(API_URL, {

                method: "POST",

                headers: {

                    "Content-Type": "application/json"

                },

                body: JSON.stringify(requestBody)

            });


            const result = await response.json();


            if (!response.ok) {

                throw new Error(
                    result.error || "Synchronization failed."
                );

            }


            // Display actual backend summary
            const summary = result.summary || {};

            document.getElementById("syncedCount").textContent =
                summary.synced ?? 0;

            document.getElementById("duplicateCount").textContent =
                summary.duplicates ?? 0;

            document.getElementById("rejectedCount").textContent =
                summary.rejected ?? 0;


            // Display rejected transaction reasons
            const rejectedList =
                document.getElementById("rejectedList");

            rejectedList.replaceChildren();


            (result.rejected || []).forEach(item => {

                const listItem = document.createElement("li");

                listItem.textContent =
                    `${item.txn_id || "Unknown ID"}: ${item.reason}`;

                rejectedList.appendChild(listItem);

            });


            syncResults.hidden = false;


            // Display overall result
            if (summary.synced > 0) {

                showMessage(
                    `Successfully synchronized ${summary.synced} transaction(s).`,
                    "success"
                );

            } else if (summary.duplicates > 0) {

                showMessage(
                    "Transaction already exists in the central database.",
                    "warning"
                );

            } else {

                showMessage(
                    "No transactions were synchronized. Check the rejected details.",
                    "warning"
                );

            }

        } catch (error) {

            console.error("Synchronization error:", error);

            showMessage(
                error.message ||
                "Unable to connect to the POS backend.",
                "danger"
            );

        } finally {

            syncButton.disabled = false;

            syncButton.textContent =
                "Synchronize Transaction";

        }

    });


    // ======================================
    // 13. RESET FORM
    // ======================================

    syncForm.addEventListener("reset", () => {

        setTimeout(() => {

            syncForm.classList.remove("was-validated");

            hideMessage();

            syncResults.hidden = true;

            approvalWarning.classList.add("d-none");

            // Keep exactly one product row
            const rows = getProductRows();

            rows.slice(1).forEach(row => row.remove());

            updateLineNumbers();

            validatePaymentReference();

            calculateTotals();

        }, 0);

    });


    // ======================================
    // 14. INITIALIZE PAGE
    // ======================================

    updateLineNumbers();

    validatePaymentReference();

    calculateTotals();

});
