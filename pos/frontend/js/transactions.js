
/* ==========================================
   POS CENTRAL - TRANSACTIONS
========================================== */

const API_BASE_URL = "http://127.0.0.1:5000/api/v1";

const form = document.getElementById("transactionForm");
const productContainer = document.getElementById("productContainer");

const apiMessage = document.getElementById("apiMessage");
const approvalWarning = document.getElementById("approvalWarning");

const paymentMethod = document.getElementById("paymentMethod");
const paymentAmount = document.getElementById("paymentAmount");
const paymentReference = document.getElementById("paymentReference");

const submitButton = document.getElementById("submitTransaction");

let transactionTotals = {
    subtotal: 0,
    discount: 0,
    tax: 0,
    grandTotal: 0,
    requiresApproval: false
};


// Set today's date as the default business date.
document.getElementById("businessDate").value =
    new Date().toISOString().slice(0, 10);


// Money formatting
function money(value) {
    return Number(value).toFixed(2);
}


// Round to two decimal places.
function roundMoney(value) {
    return Math.round((value + Number.EPSILON) * 100) / 100;
}


// Display message
function showMessage(message, type) {

    apiMessage.textContent = message;

    apiMessage.className = `alert alert-${type}`;

}


// Clear message
function clearMessage() {

    apiMessage.textContent = "";

    apiMessage.className = "alert d-none";

}


// Add product row
function addProductRow() {

    const row = document.createElement("div");

    row.className = "product-row border rounded p-3 mb-3";

    row.innerHTML = `
        <div class="row g-3 align-items-end">

            <div class="col-12 col-md-2">
                <label class="form-label">Line Number</label>
                <input type="number"
                    class="form-control line-no"
                    readonly>
            </div>

            <div class="col-12 col-md-2">
                <label class="form-label">SKU ID</label>
                <input type="text"
                    class="form-control sku-id"
                    required
                    maxlength="50"
                    placeholder="SKU002">
            </div>

            <div class="col-6 col-md-2">
                <label class="form-label">Quantity</label>
                <input type="number"
                    class="form-control qty"
                    min="1"
                    step="1"
                    value="1"
                    required>
            </div>

            <div class="col-6 col-md-2">
                <label class="form-label">Unit Price (₹)</label>
                <input type="number"
                    class="form-control unit-price"
                    min="0.01"
                    step="0.01"
                    required>
            </div>

            <div class="col-6 col-md-2">
                <label class="form-label">Discount %</label>
                <input type="number"
                    class="form-control discount"
                    min="0"
                    max="100"
                    step="0.01"
                    value="0"
                    required>
            </div>

            <div class="col-6 col-md-2">
                <label class="form-label">Tax Rate</label>
                <select class="form-select tax-rate" required>
                    <option value="5">5%</option>
                    <option value="12">12%</option>
                    <option value="18" selected>18%</option>
                    <option value="28">28%</option>
                </select>
            </div>

            <div class="col-12">
                <div class="d-flex justify-content-between align-items-center">

                    <small class="text-secondary line-total">
                        Line Total: ₹0.00
                    </small>

                    <button type="button"
                        class="btn btn-sm btn-outline-danger remove-product">
                        Remove
                    </button>

                </div>
            </div>

        </div>
    `;

    productContainer.appendChild(row);

    updateLineNumbers();

    calculateTotals();

}


// Update line numbers and remove button states
function updateLineNumbers() {

    const rows = document.querySelectorAll(".product-row");

    rows.forEach((row, index) => {

        row.querySelector(".line-no").value = index + 1;

        row.querySelector(".remove-product").disabled =
            rows.length === 1;

    });

}


// Calculate subtotal, discount, tax and grand total
function calculateTotals() {

    const rows = document.querySelectorAll(".product-row");

    let subtotal = 0;
    let discount = 0;
    let tax = 0;

    let requiresApproval = false;

    rows.forEach((row) => {

        const qty = Number(row.querySelector(".qty").value);

        const price = Number(row.querySelector(".unit-price").value);

        const discountPct =
            Number(row.querySelector(".discount").value);

        const taxRate = Number(row.querySelector(".tax-rate").value);

        if (
            !Number.isInteger(qty) ||
            qty < 1 ||
            !Number.isFinite(price) ||
            price <= 0 ||
            !Number.isFinite(discountPct) ||
            discountPct < 0 ||
            discountPct > 100
        ) {

            row.querySelector(".line-total").textContent =
                "Line Total: Invalid values";

            return;

        }

        // Gross amount before discount
        const grossAmount = roundMoney(price * qty);

        // Discount amount
        const discountAmount =
            roundMoney(grossAmount * discountPct / 100);

        // Amount after discount
        const discountedAmount =
            roundMoney(grossAmount - discountAmount);

        // Tax is calculated after discount
        const taxAmount =
            roundMoney(discountedAmount * taxRate / 100);

        // Final line amount
        const finalLineTotal =
            roundMoney(discountedAmount + taxAmount);

        subtotal += grossAmount;
        discount += discountAmount;
        tax += taxAmount;

        row.querySelector(".line-total").textContent =
            `Line Total: ₹${money(finalLineTotal)}`;

        // R-01
        if (discountPct > 10) {
            requiresApproval = true;
        }

    });

    subtotal = roundMoney(subtotal);
    discount = roundMoney(discount);
    tax = roundMoney(tax);

    const grandTotal = roundMoney(subtotal - discount + tax);

    // R-02
    const totalDiscountPercentage = subtotal > 0
        ? (discount / subtotal) * 100
        : 0;

    if (totalDiscountPercentage > 15) {
        requiresApproval = true;
    }

    transactionTotals = {
        subtotal,
        discount,
        tax,
        grandTotal,
        requiresApproval
    };

    document.getElementById("subtotal").textContent =
        `₹${money(subtotal)}`;

    document.getElementById("discountTotal").textContent =
        `₹${money(discount)}`;

    document.getElementById("taxTotal").textContent =
        `₹${money(tax)}`;

    document.getElementById("grandTotal").textContent =
        `₹${money(grandTotal)}`;

    document.getElementById("discountPercentage").textContent =
        `Total discount: ${totalDiscountPercentage.toFixed(2)}%`;

    approvalWarning.classList.toggle(
        "d-none",
        !requiresApproval
    );

    // Automatically update payment amount
    if (paymentAmount) {
        paymentAmount.value = money(grandTotal);
    }

}


// Add product button
document.getElementById("addProductBtn").addEventListener(
    "click",
    addProductRow
);


// Remove product button
productContainer.addEventListener("click", function (event) {

    if (event.target.classList.contains("remove-product")) {

        event.target.closest(".product-row").remove();

        updateLineNumbers();

        calculateTotals();

    }

});


// Recalculate when product values change
productContainer.addEventListener("input", function () {

    calculateTotals();

});

productContainer.addEventListener("change", function () {

    calculateTotals();

});


// Show or hide payment reference requirement
paymentMethod.addEventListener("change", function () {

    const referenceRequired =
        ["card", "upi", "gift_card"].includes(paymentMethod.value);

    paymentReference.required = referenceRequired;

    paymentReference.placeholder = referenceRequired
        ? "Reference is required"
        : "Optional for cash";

});


// Collect product lines
function collectProductLines() {

    const rows = document.querySelectorAll(".product-row");

    const lines = [];

    rows.forEach((row, index) => {

        lines.push({

            line_no: index + 1,

            sku_id: row.querySelector(".sku-id").value.trim(),

            qty: Number(row.querySelector(".qty").value),

            unit_price: money(
                row.querySelector(".unit-price").value
            ),

            line_discount_pct: money(
                row.querySelector(".discount").value
            ),

            tax_rate: Number(
                row.querySelector(".tax-rate").value
            )

        });

    });

    return lines;

}


// Collect tender details
function collectTenders() {

    if (document.getElementById("transactionStatus").value === "open") {
        return [];
    }

    const method = paymentMethod.value;

    const tender = {

        seq: 1,

        method: method,

        amount: money(paymentAmount.value)

    };

    if (method !== "cash") {

        tender.reference = paymentReference.value.trim();

    }

    return [tender];

}


// Build request payload
function buildPayload() {

    const payload = {

        store_id: document.getElementById("storeId").value.trim(),

        till_id: document.getElementById("tillId").value.trim(),

        cashier_id: document.getElementById("cashierId").value.trim(),

        business_date: document.getElementById("businessDate").value,

        status: document.getElementById("transactionStatus").value,

        offline: document.getElementById("offline").checked,

        lines: collectProductLines(),

        tenders: collectTenders()

    };

    // Manager approval information
    if (transactionTotals.requiresApproval) {

        payload.manager_approval = {

            manager_id:
                document.getElementById("managerId").value.trim(),

            manager_pin:
                document.getElementById("managerPin").value,

            reason_code:
                document.getElementById("reasonCode").value

        };

    }

    return payload;

}


// Check manager approval inputs
function validateManagerApproval() {

    if (!transactionTotals.requiresApproval) {
        return true;
    }

    const managerId =
        document.getElementById("managerId").value.trim();

    const managerPin =
        document.getElementById("managerPin").value;

    const reasonCode =
        document.getElementById("reasonCode").value;

    if (!managerId || !managerPin || !reasonCode) {

        showMessage(
            "Manager ID, PIN and reason code are required for discount approval.",
            "warning"
        );

        return false;

    }

    return true;

}


// Submit transaction
form.addEventListener("submit", async function (event) {

    event.preventDefault();

    clearMessage();

    // HTML5 validation
    if (!form.checkValidity()) {

        form.classList.add("was-validated");

        form.reportValidity();

        return;

    }

    // Business validation
    if (!validateManagerApproval()) {
        return;
    }

    const status =
        document.getElementById("transactionStatus").value;

    // Open transactions cannot contain tenders
    if (status === "open" && transactionTotals.grandTotal <= 0) {

        showMessage(
            "Enter valid product details before saving.",
            "warning"
        );

        return;

    }

    if (status === "completed") {

        if (
            !Number.isFinite(Number(paymentAmount.value)) ||
            roundMoney(Number(paymentAmount.value)) !==
                transactionTotals.grandTotal
        ) {

            showMessage(
                "Payment amount must match the grand total.",
                "warning"
            );

            return;

        }

    }

    const payload = buildPayload();

    submitButton.disabled = true;

    submitButton.textContent = "Submitting...";

    try {

        const response = await fetch(
            `${API_BASE_URL}/transactions`,
            {

                method: "POST",

                headers: {

                    "Content-Type": "application/json",

                    "Idempotency-Key": crypto.randomUUID()

                },

                body: JSON.stringify(payload)

            }
        );

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.message ||
                data.error ||
                JSON.stringify(data)
            );

        }

        showMessage(
            data.message ||
            `Transaction submitted successfully. Transaction ID: ${data.txn_id || "Created"}`,
            "success"
        );

        console.log("Transaction response:", data);

        form.reset();

        form.classList.remove("was-validated");

        // Restore one empty product row
        productContainer.innerHTML = "";

        addProductRow();

        document.getElementById("businessDate").value =
            new Date().toISOString().slice(0, 10);

        paymentReference.required = false;

        calculateTotals();

    }

    catch (error) {

        console.error("Transaction API error:", error);

        showMessage(
            "Transaction failed: " + error.message,
            "danger"
        );

    }

    finally {

        submitButton.disabled = false;

        submitButton.textContent = "Submit Transaction";

    }

});


// Reset form handling
form.addEventListener("reset", function () {

    setTimeout(() => {

        form.classList.remove("was-validated");

        paymentReference.required = false;

        clearMessage();

        updateLineNumbers();

        calculateTotals();

    }, 0);

});


// Initial setup
paymentReference.required = false;

updateLineNumbers();

calculateTotals();
