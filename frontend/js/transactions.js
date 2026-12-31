
"use strict";

/* ==========================================
   RETAILGRID - TRANSACTIONS PAGE
========================================== */

(function () {

    function initializeTransactionsPage() {

        const transactionForm = document.getElementById("transactionForm");

        if (!transactionForm) return;

        const addItemButton = document.getElementById("addItemButton");
        const cartItems = document.getElementById("cartItems");
        const messageBox = document.getElementById("transactionMessage");
        const submitButton = document.getElementById("submitTransactionButton");

        const skuInput = document.getElementById("newSkuId");
        const priceInput = document.getElementById("newItemPrice");
        const qtyInput = document.getElementById("newItemQty");
        const discountInput = document.getElementById("newItemDiscount");
        const taxInput = document.getElementById("newItemTax");

        const paymentMethod = document.getElementById("paymentMethod");
        const paymentReference = document.getElementById("paymentReference");

        const voidSection = document.getElementById("voidTransactionSection");
        const voidButton = document.getElementById("voidTransactionButton");
        const voidMessage = document.getElementById("voidTransactionMessage");

        let lastTransactionId = null;

        let items = [];

        /* ==========================================
           DISPLAY MESSAGE
        ========================================== */

        function showMessage(message, type) {
            messageBox.textContent = message;
            messageBox.className = "alert mt-3 alert-" + type;
            messageBox.hidden = false;
        }

        /* ==========================================
           FORMAT CURRENCY
        ========================================== */

        function formatCurrency(amount) {
            return "₹" + amount.toFixed(2);
        }

        /* ==========================================
           CALCULATE CART TOTALS
        ========================================== */

        function calculateTotals() {

            let subtotal = 0;
            let discountTotal = 0;
            let taxTotal = 0;

            items.forEach(function (item) {

                const gross = item.qty * item.unit_price;

                const discount = gross * item.line_discount_pct / 100;

                const taxableAmount = gross - discount;

                const tax = taxableAmount * item.tax_rate / 100;

                subtotal += gross;
                discountTotal += discount;
                taxTotal += tax;

            });

            const grandTotal = subtotal - discountTotal + taxTotal;

            document.getElementById("summarySubtotal").textContent =
                formatCurrency(subtotal);

            document.getElementById("summaryDiscount").textContent =
                formatCurrency(discountTotal);

            document.getElementById("summaryTax").textContent =
                formatCurrency(taxTotal);

            document.getElementById("summaryGrandTotal").textContent =
                formatCurrency(grandTotal);

        }

        /* ==========================================
           RENDER SHOPPING CART
        ========================================== */

        function renderCart() {

            cartItems.innerHTML = "";

            if (items.length === 0) {

                const emptyRow = document.createElement("tr");
                const emptyCell = document.createElement("td");

                emptyCell.colSpan = 7;
                emptyCell.className = "text-center text-muted";
                emptyCell.textContent =
                    "Your cart is empty. Add items above.";

                emptyRow.appendChild(emptyCell);
                cartItems.appendChild(emptyRow);

                calculateTotals();

                return;
            }

            items.forEach(function (item, index) {

                const gross = item.qty * item.unit_price;

                const discount = gross * item.line_discount_pct / 100;

                const taxableAmount = gross - discount;

                const tax = taxableAmount * item.tax_rate / 100;

                const lineTotal = taxableAmount + tax;

                const row = document.createElement("tr");

                const values = [
                    item.sku_id,
                    formatCurrency(item.unit_price),
                    String(item.qty),
                    item.line_discount_pct + "%",
                    item.tax_rate + "%",
                    formatCurrency(lineTotal)
                ];

                values.forEach(function (value) {

                    const cell = document.createElement("td");
                    cell.textContent = value;
                    row.appendChild(cell);

                });

                const actionCell = document.createElement("td");

                const removeButton = document.createElement("button");

                removeButton.type = "button";
                removeButton.className =
                    "btn btn-outline-danger btn-sm remove-cart-item";

                removeButton.textContent = "Remove";
                removeButton.dataset.index = index;

                actionCell.appendChild(removeButton);
                row.appendChild(actionCell);

                cartItems.appendChild(row);

            });

            calculateTotals();

        }

        /* ==========================================
           ADD ITEM TO CART
        ========================================== */

        addItemButton.addEventListener("click", function () {

            const itemFields = [
                skuInput,
                priceInput,
                qtyInput,
                discountInput,
                taxInput
            ];

            for (const field of itemFields) {

                if (!field.checkValidity()) {
                    field.reportValidity();
                    return;
                }

            }

            const item = {

                sku_id: skuInput.value.trim(),

                unit_price: Number(priceInput.value),

                qty: Number(qtyInput.value),

                line_discount_pct: Number(discountInput.value || 0),

                tax_rate: Number(taxInput.value)

            };

            if (!item.sku_id || item.unit_price <= 0 || item.qty < 1) {
                showMessage("Please enter valid product details.", "warning");
                return;
            }

            if (item.line_discount_pct > 10) {
                showMessage(
                    "Line discount cannot exceed 10%.",
                    "warning"
                );
                return;
            }

            items.push(item);

            renderCart();

            skuInput.value = "";
            priceInput.value = "";
            qtyInput.value = "1";
            discountInput.value = "0";
            taxInput.value = "12";

            skuInput.focus();

            messageBox.hidden = true;

        });

        /* ==========================================
           REMOVE ITEM FROM CART
        ========================================== */

        cartItems.addEventListener("click", function (event) {

            const button = event.target.closest(".remove-cart-item");

            if (!button) return;

            const index = Number(button.dataset.index);

            items.splice(index, 1);

            renderCart();

        });

        /* ==========================================
           PAYMENT REFERENCE VALIDATION
        ========================================== */

        function updatePaymentReferenceValidation() {

            const requiresReference =
                ["card", "upi", "gift_card"].includes(paymentMethod.value);

            paymentReference.required = requiresReference;

            if (requiresReference) {
                paymentReference.placeholder =
                    "Enter payment reference (required)";
            } else {
                paymentReference.placeholder =
                    "Optional reference number";
            }

        }

        paymentMethod.addEventListener(
            "change",
            updatePaymentReferenceValidation
        );

        /* ==========================================
           BUSINESS DATE DISPLAY
        ========================================== */

        function setBusinessDate() {

            const today = new Date();

            const localDate = [
                today.getFullYear(),
                String(today.getMonth() + 1).padStart(2, "0"),
                String(today.getDate()).padStart(2, "0")
            ].join("-");

            document.getElementById("businessDate").value = localDate;

        }

        /* ==========================================
           RESET FORM
        ========================================== */

        transactionForm.addEventListener("reset", function () {

            setTimeout(function () {

                items = [];

                renderCart();

                messageBox.hidden = true;

                updatePaymentReferenceValidation();

                setBusinessDate();

            }, 0);

        });

        /* ==========================================
           BACK TO DASHBOARD
        ========================================== */

        document.getElementById("backToDashboardButton")
            .addEventListener("click", function () {

                window.location.hash = "dashboard";

            });

        /* ==========================================
           SUBMIT TRANSACTION
        ========================================== */

        transactionForm.addEventListener("submit", async function (event) {

            event.preventDefault();

            if (!transactionForm.checkValidity()) {
                transactionForm.reportValidity();
                return;
            }

            if (items.length === 0) {
                showMessage(
                    "Please add at least one product to the cart.",
                    "warning"
                );
                return;
            }

            const tenders = [
                {
                    method: paymentMethod.value,

                    amount: Number(
                        document.getElementById("paymentAmount").value
                    ),

                    reference: paymentReference.value.trim() || null
                }
            ];

            const transactionData = {

                cashier_id: document.getElementById("cashierId")
                    .value.trim(),

                lines: items.map(function (item) {

                    return {
                        sku_id: item.sku_id,
                        qty: item.qty,
                        unit_price: item.unit_price,
                        line_discount_pct: item.line_discount_pct,
                        tax_rate: item.tax_rate
                    };

                }),

                tenders: tenders

            };

            // Preserve the existing optional manager approval structure.
            const managerId =
                document.getElementById("managerId").value.trim();

            const approvalReason =
                document.getElementById("approvalReason").value;

            if (managerId || approvalReason) {

                if (!managerId || !approvalReason) {

                    showMessage(
                        "Please enter both Manager ID and Reason Code.",
                        "warning"
                    );

                    return;

                }

                transactionData.manager_approval = {
                    manager_id: managerId,
                    reason_code: approvalReason
                };

            }

            submitButton.disabled = true;
            submitButton.textContent = "Submitting...";

            messageBox.hidden = true;

            try {

                const response = await fetch(
                    `${window.API_BASE_URL}/transactions`,
                    {
                        method: "POST",

                        headers: {
                            "Content-Type": "application/json",
                            "Idempotency-Key": crypto.randomUUID()
                        },

                        body: JSON.stringify(transactionData)
                    }
                );

                const result = await response.json();

                if (!response.ok) {
                    throw new Error(
                        result.error || "Transaction failed."
                    );
                }

                // showMessage(
                //     "Transaction created successfully! Transaction ID: " +
                //     result.txn_id +
                //     " | Grand Total: ₹" +
                //     result.grand_total,
                //     "success"
                // );

                // transactionForm.reset();
            const successMessage =
            "Transaction created successfully! Transaction ID: " +
                result.txn_id +
                " | Grand Total: ₹" +
                result.grand_total;

            transactionForm.reset();

            setTimeout(function () {
                showMessage(successMessage, "success");
                lastTransactionId = result.txn_id;
voidSection.hidden = false;
voidMessage.hidden = true;
            }, 0);

            } catch (error) {

                console.error("Transaction error:", error);

                showMessage(
                    error.message ||
                    "Unable to connect to the backend.",
                    "danger"
                );

            } finally {

                submitButton.disabled = false;
                submitButton.textContent = "Submit Transaction";

            }

        });

        // Initial setup
        setBusinessDate();
        updatePaymentReferenceValidation();
        renderCart();

  

voidButton.addEventListener("click", async function () {
    console.log("Void button clicked!");

    if (!lastTransactionId) {
        showVoidMessage("No transaction available to void.", "warning");
        return;
    }

    const managerId = document
        .getElementById("voidManagerId").value.trim();

    const managerPin = document
        .getElementById("voidManagerPin").value;

    const reasonCode = document
        .getElementById("voidReasonCode").value.trim();

    if (!managerId || !managerPin || !reasonCode) {
        showVoidMessage(
            "Please enter Manager ID, PIN and Reason Code.",
            "warning"
        );
        return;
    }

    const confirmed = window.confirm(
        "Are you sure you want to void transaction " +
        lastTransactionId + "?"
    );

    if (!confirmed) {
        showVoidMessage("Void operation cancelled.", "secondary");
        return;
    }

    try {

        voidButton.disabled = true;
        voidButton.textContent = "Processing...";

        const response = await fetch(
            `${window.API_BASE_URL}/transactions/${encodeURIComponent(lastTransactionId)}/void`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    manager_id: managerId,
                    manager_pin: managerPin,
                    reason_code: reasonCode
                })
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.error || "Unable to void transaction."
            );
        }

        if (result.status !== "voided") {
            throw new Error("The server did not confirm the void.");
        }

        showVoidMessage(
            "Transaction successfully voided! ID: " + lastTransactionId,
            "success"
        );

        voidButton.disabled = true;
        voidButton.textContent = "Transaction Voided";

        document.getElementById("voidManagerPin").value = "";

    } catch (error) {

        console.error("Void error:", error);

        showVoidMessage(error.message, "danger");

    } finally {

        if (!voidButton.disabled ||
            voidButton.textContent === "Processing...") {
            voidButton.disabled = false;
            voidButton.textContent = "Void Transaction";
        }

    }

});

function showVoidMessage(message, type) {
    voidMessage.textContent = message;
    voidMessage.className = "alert mt-3 alert-" + type;
    voidMessage.hidden = false;
}
    }

    initializeTransactionsPage();


})();
