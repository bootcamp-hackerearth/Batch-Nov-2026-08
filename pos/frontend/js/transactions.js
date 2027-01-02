
/* ==========================================
   POS CENTRAL - TRANSACTIONS
   SPRINT 3 - PRODUCT CATALOGUE, CART
   TRANSACTION HISTORY AND VOID
========================================== */


const form = document.getElementById("transactionForm");

const apiMessage = document.getElementById("apiMessage");
const approvalWarning = document.getElementById("approvalWarning");

const paymentMethod = document.getElementById("paymentMethod");
const paymentAmount = document.getElementById("paymentAmount");
const paymentReference = document.getElementById("paymentReference");

const submitButton = document.getElementById("submitTransaction");

const productCatalogue = document.getElementById("productCatalogue");
const cartBody = document.getElementById("cartBody");
const refreshProductsBtn = document.getElementById("refreshProductsBtn");
const productLoading = document.getElementById("productLoading");

let products = [];
let cart = [];

let transactionTotals = {
    subtotal: 0,
    discount: 0,
    tax: 0,
    grandTotal: 0,
    requiresApproval: false
};

// ==========================================
// OFFLINE TRANSACTION STORAGE
// Shared with sync.js
// ==========================================

const OFFLINE_DB_NAME = "RetailGridPOS";
const OFFLINE_DB_VERSION = 1;
const OFFLINE_STORE_NAME = "offlineTransactions";

function openOfflineDatabase() {

    return new Promise((resolve, reject) => {

        const request = indexedDB.open(
            OFFLINE_DB_NAME,
            OFFLINE_DB_VERSION
        );

        request.onupgradeneeded = event => {

            const db = event.target.result;

            if (!db.objectStoreNames.contains(OFFLINE_STORE_NAME)) {

                db.createObjectStore(OFFLINE_STORE_NAME, {
                    keyPath: "txn_id"
                });

            }

        };

        request.onsuccess = () => resolve(request.result);
        request.onerror = () => reject(request.error);

    });

}

async function saveOfflineTransaction(payload) {

    const database = await openOfflineDatabase();

    return new Promise((resolve, reject) => {

        const transaction = database.transaction(
            OFFLINE_STORE_NAME,
            "readwrite"
        );

        const record = {
            ...payload,

            sync_status: "pending",

            sync_error: null,

            created_at: new Date().toISOString()
        };

        transaction.objectStore(OFFLINE_STORE_NAME).add(record);

        transaction.oncomplete = () => {
            database.close();
            resolve(record);
        };

        transaction.onerror = () => {
            database.close();
            reject(transaction.error);
        };

        transaction.onabort = () => {
            database.close();
            reject(transaction.error);
        };

    });

}


// ==========================================
// 1. INITIAL BUSINESS DATE
// ==========================================

document.getElementById("businessDate").value =
    new Date().toISOString().slice(0, 10);


// ==========================================
// 2. MONEY FORMATTING
// ==========================================

function money(value) {
    return Number(value).toFixed(2);
}

function roundMoney(value) {
    return Math.round((value + Number.EPSILON) * 100) / 100;
}


// ==========================================
// 3. API MESSAGE
// ==========================================

function showMessage(message, type) {

    apiMessage.textContent = message;
    apiMessage.className = `alert alert-${type}`;

}

function clearMessage() {

    apiMessage.textContent = "";
    apiMessage.className = "alert d-none";

}


// ==========================================
// 4. LOAD PRODUCTS FROM BACKEND
// ==========================================

async function loadProducts() {

    productLoading.textContent = "Loading products...";
    productCatalogue.innerHTML = "";

    refreshProductsBtn.disabled = true;

    try {

        const response = await fetch(
            `${API_BASE_URL}/products`
        );

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.message ||
                data.error ||
                "Unable to load products."
            );

        }

        // Backend returns an array of active products.
        if (!Array.isArray(data)) {

            throw new Error(
                "Unexpected product catalogue response."
            );

        }

        products = data.filter(
            product => product.is_active
        );

        renderProductCatalogue();

        productLoading.textContent = products.length
            ? `${products.length} products available`
            : "No active products available.";

    } catch (error) {

        console.error("Product loading error:", error);

        productLoading.textContent =
            "Unable to load products. Please try again.";

        productCatalogue.innerHTML = `
            <div class="alert alert-danger">
                ${error.message}
            </div>
        `;

    } finally {

        refreshProductsBtn.disabled = false;

    }

}


// ==========================================
// 5. DISPLAY PRODUCT CATALOGUE
// ==========================================

function renderProductCatalogue() {

    productCatalogue.innerHTML = "";

    if (products.length === 0) {

        productCatalogue.innerHTML = `
            <p class="text-secondary">
                No products found in the catalogue.
            </p>
        `;

        return;

    }

    products.forEach(product => {

        const card = document.createElement("div");

        card.className = "product-card";

        const name = document.createElement("h6");
        name.textContent = product.product_name;

        const sku = document.createElement("p");
        sku.className = "product-sku";
        sku.textContent = `SKU: ${product.sku_id}`;

        const price = document.createElement("p");
        price.className = "product-price";
        price.textContent = `₹${money(product.unit_price)}`;

        const tax = document.createElement("p");
        tax.className = "text-secondary small";
        tax.textContent = `Tax rate: ${product.tax_rate}%`;

        const addButton = document.createElement("button");

        addButton.type = "button";
        addButton.className = "btn btn-primary btn-sm";
        addButton.textContent = "Add to Cart";

        addButton.addEventListener("click", () => {

            addToCart(product.sku_id);

        });

        card.append(name, sku, price, tax, addButton);

        productCatalogue.appendChild(card);

    });

}


// ==========================================
// 6. ADD PRODUCT TO CART
// ==========================================

function addToCart(skuId) {

    const product = products.find(
        item => item.sku_id === skuId
    );

    if (!product) {

        showMessage(
            "Product not found in catalogue.",
            "danger"
        );

        return;

    }

    const existingItem = cart.find(
        item => item.sku_id === skuId
    );

    if (existingItem) {

        existingItem.qty += 1;

    } else {

        cart.push({

            sku_id: product.sku_id,

            product_name: product.product_name,

            unit_price: Number(product.unit_price),

            tax_rate: Number(product.tax_rate),

            qty: 1,

            line_discount_pct: 0

        });

    }

    renderCart();

    calculateTotals();

    showMessage(
        `${product.product_name} added to cart.`,
        "success"
    );

}


// ==========================================
// 7. DISPLAY SHOPPING CART
// ==========================================

function renderCart() {

    cartBody.innerHTML = "";

    if (cart.length === 0) {

        cartBody.innerHTML = `
            <tr>
                <td colspan="8"
                    class="cart-empty-message">

                    Your cart is empty.
                    Add products from the catalogue.

                </td>
            </tr>
        `;

        return;

    }

    cart.forEach((item, index) => {

        const row = document.createElement("tr");

        row.innerHTML = `
            <td class="cart-product-name"></td>

            <td></td>

            <td>₹${money(item.unit_price)}</td>

            <td>
                <input
                    type="number"
                    class="form-control cart-qty"
                    min="1"
                    step="1"
                    value="${item.qty}"
                    data-index="${index}">
            </td>

            <td>
                <input
                    type="number"
                    class="form-control cart-discount"
                    min="0"
                    max="100"
                    step="0.01"
                    value="${item.line_discount_pct}"
                    data-index="${index}">
            </td>

            <td>${item.tax_rate}%</td>

            <td class="cart-line-total">
                ₹0.00
            </td>

            <td>
                <button
                    type="button"
                    class="btn btn-sm btn-outline-danger remove-cart-item"
                    data-index="${index}">

                    Remove

                </button>
            </td>
        `;

        row.cells[0].textContent = item.product_name;
        row.cells[1].textContent = item.sku_id;

        cartBody.appendChild(row);

    });

    updateCartLineTotals();

}


// ==========================================
// 8. UPDATE CART LINE TOTALS
// ==========================================

function updateCartLineTotals() {

    const rows = cartBody.querySelectorAll("tr");

    rows.forEach((row, index) => {

        const item = cart[index];

        if (!item) return;

        const gross = roundMoney(
            item.unit_price * item.qty
        );

        const discount = roundMoney(
            gross * item.line_discount_pct / 100
        );

        const discountedAmount = roundMoney(
            gross - discount
        );

        const tax = roundMoney(
            discountedAmount * item.tax_rate / 100
        );

        const lineTotal = roundMoney(
            discountedAmount + tax
        );

        const totalCell = row.querySelector(
            ".cart-line-total"
        );

        if (totalCell) {

            totalCell.textContent =
                `₹${money(lineTotal)}`;

        }

    });

}


// ==========================================
// 9. CART INPUT AND REMOVE EVENTS
// ==========================================

cartBody.addEventListener("input", function (event) {

    const index = Number(event.target.dataset.index);

    if (!Number.isInteger(index) || !cart[index]) {
        return;
    }

    if (event.target.classList.contains("cart-qty")) {

        cart[index].qty = Number(event.target.value);

    }

    if (event.target.classList.contains("cart-discount")) {

        cart[index].line_discount_pct =
            Number(event.target.value);

    }

    calculateTotals();

});


cartBody.addEventListener("click", function (event) {

    const button = event.target.closest(
        ".remove-cart-item"
    );

    if (!button) return;

    const index = Number(button.dataset.index);

    if (!Number.isInteger(index) || !cart[index]) {
        return;
    }

    cart.splice(index, 1);

    renderCart();

    calculateTotals();

});


// ==========================================
// 10. CALCULATE TRANSACTION TOTALS
// ==========================================

function calculateTotals() {

    let subtotal = 0;
    let discount = 0;
    let tax = 0;

    let requiresApproval = false;
    let hasInvalidValues = false;

    cart.forEach(item => {

        const qty = Number(item.qty);
        const price = Number(item.unit_price);
        const discountPct = Number(item.line_discount_pct);
        const taxRate = Number(item.tax_rate);

        if (
            !Number.isInteger(qty) ||
            qty < 1 ||
            !Number.isFinite(price) ||
            price <= 0 ||
            !Number.isFinite(discountPct) ||
            discountPct < 0 ||
            discountPct > 100 ||
            !Number.isFinite(taxRate) ||
            taxRate < 0
        ) {

            hasInvalidValues = true;

            return;

        }

        const gross = roundMoney(
            price * qty
        );

        const discountAmount = roundMoney(
            gross * discountPct / 100
        );

        const discountedAmount = roundMoney(
            gross - discountAmount
        );

        const taxAmount = roundMoney(
            discountedAmount * taxRate / 100
        );

        subtotal += gross;
        discount += discountAmount;
        tax += taxAmount;

        if (discountPct > 10) {

            requiresApproval = true;

        }

    });

    subtotal = roundMoney(subtotal);

    discount = roundMoney(discount);

    tax = roundMoney(tax);

    const grandTotal = roundMoney(
        subtotal - discount + tax
    );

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

    if (paymentAmount) {

        paymentAmount.value = money(grandTotal);

    }

    updateCartLineTotals();

    return !hasInvalidValues;

}


// ==========================================
// 11. REFRESH PRODUCT CATALOGUE
// ==========================================

refreshProductsBtn.addEventListener(
    "click",
    loadProducts
);


// ==========================================
// 12. PAYMENT REFERENCE VALIDATION
// ==========================================

paymentMethod.addEventListener("change", function () {

    const referenceRequired = [
        "card",
        "upi",
        "gift_card"
    ].includes(paymentMethod.value);

    paymentReference.required = referenceRequired;

    paymentReference.placeholder = referenceRequired
        ? "Reference is required"
        : "Optional for cash";

});


// ==========================================
// 13. COLLECT PRODUCT LINES
// ==========================================

function collectProductLines() {

    return cart.map((item, index) => ({

        line_no: index + 1,

        sku_id: item.sku_id,

        qty: Number(item.qty),

        // Backend catalogue is the source of truth.
        unit_price: money(item.unit_price),

        line_discount_pct: money(
            item.line_discount_pct
        ),

        tax_rate: Number(item.tax_rate)

    }));

}


// ==========================================
// 14. COLLECT TENDER DETAILS
// ==========================================

function collectTenders() {

    if (
        document.getElementById("transactionStatus").value === "open"
    ) {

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


// ==========================================
// 15. BUILD TRANSACTION PAYLOAD
// ==========================================

function buildPayload() {

    const payload = {

        store_id:
            document.getElementById("storeId").value.trim(),

        till_id:
            document.getElementById("tillId").value.trim(),

        cashier_id:
            document.getElementById("cashierId").value.trim(),

        business_date:
            document.getElementById("businessDate").value,

        status:
            document.getElementById("transactionStatus").value,

        offline:
            document.getElementById("offline").checked,

        lines: collectProductLines(),

        tenders: collectTenders()

    };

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


// ==========================================
// 16. VALIDATE MANAGER APPROVAL
// ==========================================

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


// ==========================================
// 17. SUBMIT TRANSACTION
// ==========================================


// ==========================================
// 17. SUBMIT TRANSACTION
// ONLINE OR SAVE OFFLINE
// ==========================================

form.addEventListener("submit", async function (event) {

    event.preventDefault();

    clearMessage();

    if (!form.checkValidity()) {

        form.classList.add("was-validated");
        form.reportValidity();
        return;

    }

    if (cart.length === 0) {

        showMessage(
            "Please add at least one product to the cart.",
            "warning"
        );

        return;

    }

    if (!calculateTotals()) {

        showMessage(
            "Please enter valid product quantities and discounts.",
            "warning"
        );

        return;

    }

    if (!validateManagerApproval()) {
        return;
    }

    const status =
        document.getElementById("transactionStatus").value;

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

    // Generate the transaction ID only once.
    // The same ID must be reused during retries.
    payload.txn_id = crypto.randomUUID();

    const isOffline =
        document.getElementById("offline").checked;

    payload.offline = isOffline;

    submitButton.disabled = true;
    submitButton.textContent = isOffline
        ? "Saving Offline..."
        : "Submitting...";

    try {

        if (isOffline) {

            await saveOfflineTransaction({
                ...payload,
                grand_total: transactionTotals.grandTotal
            });

            showMessage(
                `Offline transaction saved successfully. ID: ${payload.txn_id}. Open the Sync page to synchronize it.`,
                "success"
            );

        } else {

            const response = await window.apiFetch(
                `${window.API_BASE_URL}/transactions`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json",
                        "Idempotency-Key": payload.txn_id
                    },

                    body: JSON.stringify(payload)
                }
            );

            const data = await response.json();

            if (!response.ok) {

                throw new Error(
                    data.message ||
                    data.error ||
                    "Unable to create transaction."
                );

            }

            showMessage(
                data.message ||
                `Transaction submitted successfully. ID: ${data.txn_id || payload.txn_id}`,
                "success"
            );

            await loadTransactionHistory(1);

        }

        form.reset();

        form.classList.remove("was-validated");

        cart = [];

        renderCart();

        document.getElementById("businessDate").value =
            new Date().toISOString().slice(0, 10);

        paymentReference.required = false;

        calculateTotals();

    } catch (error) {

        console.error("Transaction submission error:", error);

        showMessage(
            `Transaction failed: ${error.message}`,
            "danger"
        );

    } finally {

        submitButton.disabled = false;
        submitButton.textContent = "Submit Transaction";

    }

});



// ==========================================
// 18. RESET FORM HANDLING
// ==========================================

form.addEventListener("reset", function () {

    setTimeout(() => {

        form.classList.remove("was-validated");

        paymentReference.required = false;

        paymentReference.placeholder =
            "Required for card, UPI and gift card";

        cart = [];

        renderCart();

        clearMessage();

        calculateTotals();

    }, 0);

});


// ==========================================
// 19. VOID TRANSACTION
// ==========================================

const voidForm = document.getElementById("voidForm");

const voidMessage = document.getElementById("voidMessage");

const voidButton = document.getElementById("voidTransactionBtn");


function showVoidMessage(message, type) {

    voidMessage.textContent = message;

    voidMessage.className = `alert alert-${type} mt-3`;

}


voidForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    voidMessage.className = "alert d-none mt-3";

    if (!voidForm.checkValidity()) {

        voidForm.reportValidity();

        return;

    }

    const txnId =
        document.getElementById("voidTxnId").value.trim();

    const managerId =
        document.getElementById("voidManagerId").value.trim();

    const managerPin =
        document.getElementById("voidManagerPin").value;

    const reasonCode =
        document.getElementById("voidReasonCode").value;

    const confirmed = window.confirm(
        "Are you sure you want to void this transaction? This action cannot be undone."
    );

    if (!confirmed) {

        showVoidMessage(
            "Void operation cancelled.",
            "secondary"
        );

        return;

    }

    const payload = {

        manager_id: managerId,

        manager_pin: managerPin,

        reason_code: reasonCode

    };

    voidButton.disabled = true;

    voidButton.textContent = "Processing...";

    try {

        const response = await fetch(
            `${API_BASE_URL}/transactions/${encodeURIComponent(txnId)}/void`,
            {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(payload)

            }
        );

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.error ||
                data.message ||
                JSON.stringify(data)
            );

        }

        showVoidMessage(
            data.message ||
            "Transaction voided successfully.",
            "success"
        );

        console.log(
            "Void transaction response:",
            data
        );

        // Refresh history after successful void.
        await loadTransactionHistory(1);

        voidForm.reset();

    } catch (error) {

        console.error(
            "Void transaction error:",
            error
        );

        showVoidMessage(
            "Void failed: " + error.message,
            "danger"
        );

    } finally {

        voidButton.disabled = false;

        voidButton.textContent = "Void Transaction";

    }

});


// ==========================================
// 20. TRANSACTION HISTORY ELEMENTS
// ==========================================

const historyBody = document.getElementById(
    "transactionHistoryBody"
);

const historyMessage = document.getElementById(
    "historyMessage"
);

const refreshHistoryBtn = document.getElementById(
    "refreshHistoryBtn"
);

const previousHistoryBtn = document.getElementById(
    "previousHistoryBtn"
);

const nextHistoryBtn = document.getElementById(
    "nextHistoryBtn"
);

const historyPageInfo = document.getElementById(
    "historyPageInfo"
);

const transactionDetails = document.getElementById(
    "transactionDetails"
);

const transactionDetailsContent = document.getElementById(
    "transactionDetailsContent"
);

const closeTransactionDetails = document.getElementById(
    "closeTransactionDetails"
);

let historyPage = 1;

let historyTotalPages = 1;

const HISTORY_PAGE_SIZE = 20;


// ==========================================
// 21. DISPLAY HISTORY MESSAGE
// ==========================================

function showHistoryMessage(message, type = "info") {

    historyMessage.textContent = message;

    historyMessage.className = `alert alert-${type}`;

}


// ==========================================
// 22. LOAD PREVIOUS TRANSACTIONS
// ==========================================

async function loadTransactionHistory(page = 1) {

    historyPage = page;

    historyBody.innerHTML = `
        <tr>
            <td colspan="6" class="text-center">
                Loading transactions...
            </td>
        </tr>
    `;

    showHistoryMessage(
        "Loading transaction history...",
        "info"
    );

    refreshHistoryBtn.disabled = true;

    try {

        const response = await window.apiFetch(
             `${window.API_BASE_URL}/transactions?page=${page}&per_page=${HISTORY_PAGE_SIZE}`);

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.error ||
                "Unable to load transaction history."
            );

        }

        if (
            !data ||
            !Array.isArray(data.transactions) ||
            !data.pagination
        ) {

            throw new Error(
                data.message ||
                data.error ||
                `Unable to load transaction history. Status: ${response.status}`);

        }

        historyTotalPages = data.pagination.total_pages;

        renderTransactionHistory(data.transactions);

        historyPageInfo.textContent =
            `Page ${data.pagination.page} of ${historyTotalPages} | Total transactions: ${data.pagination.total}`;

        previousHistoryBtn.disabled =
            page <= 1;

        nextHistoryBtn.disabled =
            page >= historyTotalPages;

        if (data.transactions.length === 0) {

            showHistoryMessage(
                "No previous transactions found.",
                "info"
            );

        } else {

            showHistoryMessage(
                `${data.pagination.total} transaction(s) found.`,
                "success"
            );

        }

    } catch (error) {

        console.error(
            "Transaction history error:",
            error
        );

        historyBody.innerHTML = `
            <tr>
                <td colspan="6"
                    class="text-center text-danger">

                    Unable to load transaction history.

                </td>
            </tr>
        `;

        showHistoryMessage(
            error.message,
            "danger"
        );

    } finally {

        refreshHistoryBtn.disabled = false;

    }

}


// ==========================================
// 23. DISPLAY TRANSACTION HISTORY TABLE
// ==========================================

function renderTransactionHistory(transactions) {

    historyBody.innerHTML = "";

    if (!Array.isArray(transactions) || transactions.length === 0) {

        historyBody.innerHTML = `
            <tr>
                <td colspan="7" class="text-center text-secondary">
                    No previous transaction history available.
                </td>
            </tr>
        `;

        return;
    }

    transactions.forEach(transaction => {

        const row = document.createElement("tr");

        const isReturn =
            transaction.type === "no_receipt_return" ||
            (!transaction.txn_id && Boolean(transaction.return_id));

        // ------------------------------------------
        // ID
        // ------------------------------------------

        const idCell = document.createElement("td");

        idCell.textContent = isReturn
            ? (transaction.return_id || "—")
            : (transaction.txn_id || "—");

        // ------------------------------------------
        // Date
        // ------------------------------------------

        const dateCell = document.createElement("td");

        dateCell.textContent =
            transaction.business_date || "—";

        // ------------------------------------------
        // Employee
        // ------------------------------------------

        const employeeCell = document.createElement("td");

        employeeCell.textContent =
            transaction.employee_name ||
            transaction.cashier_id ||
            transaction.processed_by ||
            "—";

        // ------------------------------------------
        // Type
        // ------------------------------------------

        const typeCell = document.createElement("td");

        const typeBadge = document.createElement("span");

        typeBadge.className = isReturn
            ? "badge bg-warning text-dark"
            : "badge bg-primary";

        typeBadge.textContent = isReturn
            ? "No-receipt Return"
            : "Sale";

        typeCell.appendChild(typeBadge);

        // ------------------------------------------
        // Amount
        // ------------------------------------------

        const amountCell = document.createElement("td");

        const amount = isReturn
            ? (
                transaction.refund_amount ??
                transaction.amount ??
                0
            )
            : (
                transaction.grand_total ??
                transaction.amount ??
                0
            );

        amountCell.textContent = `₹${money(amount)}`;

        if (isReturn) {
            amountCell.classList.add("text-danger");
        }

        // ------------------------------------------
        // Status
        // ------------------------------------------

        const statusCell = document.createElement("td");

        statusCell.textContent =
            transaction.status ||
            (isReturn ? "Returned" : "—");

      

      

        // ------------------------------------------
        // Actions
        // ------------------------------------------

        const actionCell = document.createElement("td");

        const viewButton = document.createElement("button");

        viewButton.type = "button";

        viewButton.className =
            "btn btn-sm btn-outline-primary";

        viewButton.textContent = "View Details";

        viewButton.addEventListener("click", () => {

            if (isReturn) {

                viewTransactionDetails(
                    transaction.return_id,
                    true
                );

            } else {

                viewTransactionDetails(
                    transaction.txn_id,
                    false
                );

            }

        });

        actionCell.appendChild(viewButton);


        // ------------------------------------------
        // Append all columns
        // ------------------------------------------

        row.append(
            idCell,
            dateCell,
            employeeCell,
            typeCell,
            amountCell,
            statusCell,
            actionCell
        );

        historyBody.appendChild(row);

    });

}


// ==========================================
// 24. VIEW INDIVIDUAL TRANSACTION DETAILS
// ==========================================

async function viewTransactionDetails(id, isReturn = false) {

    transactionDetails.classList.remove("d-none");

    transactionDetailsContent.textContent =
        isReturn
            ? "Loading no-receipt return details..."
            : "Loading transaction details...";

    try {

        // Select API endpoint based on record type
        const endpoint = isReturn
            ? `${window.API_BASE_URL}/returns/no-receipt/${encodeURIComponent(id)}`
            : `${window.API_BASE_URL}/transactions/${encodeURIComponent(id)}`;

        const response = await window.apiFetch(endpoint);

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.error ||
                "Unable to load details."
            );

        }

        // Display details in the existing Transaction Details section
        transactionDetailsContent.textContent =
            JSON.stringify(data, null, 2);

        transactionDetails.scrollIntoView({

            behavior: "smooth",

            block: "start"

        });

    } catch (error) {

        console.error(
            "Transaction details error:",
            error
        );

        transactionDetailsContent.textContent =
            error.message;

    }

}


// ==========================================
// 25. TRANSACTION HISTORY BUTTON EVENTS
// ==========================================

refreshHistoryBtn.addEventListener("click", () => {

    loadTransactionHistory(1);

});


previousHistoryBtn.addEventListener("click", () => {

    if (historyPage > 1) {

        loadTransactionHistory(historyPage - 1);

    }

});


nextHistoryBtn.addEventListener("click", () => {

    if (historyPage < historyTotalPages) {

        loadTransactionHistory(historyPage + 1);

    }

});


closeTransactionDetails.addEventListener("click", () => {

    transactionDetails.classList.add("d-none");

    transactionDetailsContent.textContent = "";

});


// ==========================================
// 26. INITIAL SETUP
// ==========================================

paymentReference.required = false;

renderCart();

calculateTotals();

loadProducts();

loadTransactionHistory(1);

// ==========================================
// VIEW NO-RECEIPT RETURN DETAILS
// ==========================================

async function viewNoReceiptReturnDetails(returnId) {

    try {

        const token = sessionStorage.getItem("posAccessToken");

        if (!token) {
            alert("Please login again.");
            return;
        }

        const response = await fetch(
            `${NO_RECEIPT_API_BASE_URL}/returns/no-receipt/${encodeURIComponent(returnId)}`,
            {
                method: "GET",
                headers: {
                    "Authorization": `Bearer ${token}`,
                    "Content-Type": "application/json"
                }
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error || "Unable to load return details."
            );
        }

        const details = data.return || data;

        const lines = Array.isArray(details.lines)
            ? details.lines
            : [];

        const itemDetails = lines.length
            ? lines.map(item =>
                `SKU: ${item.sku_id}\n` +
                `Quantity: ${item.qty_returned}\n` +
                `Refund: ₹${money(item.refund_amount)}`
            ).join("\n\n")
            : "No item details available.";

        alert(
            `NO-RECEIPT RETURN DETAILS\n\n` +
            `Return ID: ${details.return_id || returnId}\n` +
            `Employee: ${details.employee_name || "—"}\n` +
            `Mobile: ${details.mobile || "—"}\n` +
            `Store: ${details.store_id || "—"}\n` +
            `Till: ${details.till_id || "—"}\n` +
            `Business Date: ${details.business_date || "—"}\n` +
            `Total Quantity: ${details.total_quantity ?? "—"}\n` +
            `Refund Amount: ₹${money(details.refund_amount || 0)}\n` +
            `Status: ${details.status || "Returned"}\n\n` +
            `ITEM DETAILS\n\n${itemDetails}`
        );

    } catch (error) {

        console.error(
            "No-receipt return details error:",
            error
        );

        alert(error.message);

    }

}
