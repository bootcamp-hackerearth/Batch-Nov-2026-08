
const form = document.getElementById("transactionForm");

const product = document.getElementById("productId");
const quantity = document.getElementById("quantity");
const unitPrice = document.getElementById("unitPrice");
const taxRate = document.getElementById("taxRate");

const paymentMethod = document.getElementById("paymentMethod");
const paymentReference = document.getElementById("paymentReference");
const referenceGroup = document.getElementById("referenceGroup");

const totalAmount = document.getElementById("totalAmount");
const message = document.getElementById("transactionMessage");

function calculateTotal() {
    const price = Number(unitPrice.value);
    const qty = Number(quantity.value);
    const total = price * qty;

    totalAmount.textContent = total.toFixed(2);

    return total.toFixed(2);
}

product.addEventListener("change", function () {
    const selectedOption = product.options[product.selectedIndex];

    unitPrice.value = selectedOption.dataset.price || "";

    calculateTotal();
});

quantity.addEventListener("input", calculateTotal);
taxRate.addEventListener("change", calculateTotal);

paymentMethod.addEventListener("change", function () {
    const needsReference = paymentMethod.value !== "cash";

    referenceGroup.hidden = !needsReference;
    paymentReference.required = needsReference;

    if (!needsReference) {
        paymentReference.value = "";
    }
});

form.addEventListener("submit", async function (event) {
    event.preventDefault();

    message.textContent = "";
    message.className = "mt-3";

    const price = Number(unitPrice.value);
    const qty = Number(quantity.value);
    const gst = Number(taxRate.value);

    const total = calculateTotal();
    const transactionId = crypto.randomUUID();

    const transactionData = {
        cashier_id: document.getElementById("cashierId").value.trim(),

        lines: [{
            sku_id: product.value,
            qty: qty,
            unit_price: price.toFixed(2),
            tax_rate: gst
        }],

        tenders: [{
            method: paymentMethod.value,
            amount: total,
            ...(paymentMethod.value !== "cash"
                ? { reference: paymentReference.value.trim() }
                : {})
        }]
    };

    try {
        const response = await fetch("/api/v1/transactions", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Idempotency-Key": transactionId
            },
            body: JSON.stringify(transactionData)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Transaction failed");
        }

        message.className = "alert alert-success mt-3";
        message.textContent =
            "Transaction successful! Transaction ID: " +
            result.txn_id +
            " | Total: ₹" +
            result.grand_total;

        form.reset();
        unitPrice.value = "";
        totalAmount.textContent = "0.00";
        referenceGroup.hidden = true;
        paymentReference.required = false;

    } catch (error) {
        message.className = "alert alert-danger mt-3";
        message.textContent = "Error: " + error.message;
    }
});
