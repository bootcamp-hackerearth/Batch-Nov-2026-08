
// ========================================
// POS CENTRAL - NO-RECEIPT RETURN
// ========================================

const API_BASE_URL = "/api/v1";

const returnForm = document.getElementById(
    "noReceiptReturnForm"
);

const returnMessage = document.getElementById(
    "noReceiptReturnMessage"
);

// Set today's date as the default business date.
const today = new Date();
const localDate = new Date(
    today.getTime() - today.getTimezoneOffset() * 60000
).toISOString().split("T")[0];

document.getElementById("businessDate").value = localDate;


// Listen for form submission
returnForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    returnMessage.innerHTML = "";

    // Get form values
    const mobile = document.getElementById("mobile").value.trim();
    const storeId = document.getElementById("storeId").value.trim();
    const tillId = document.getElementById("tillId").value.trim();
    const businessDate = document.getElementById("businessDate").value;

    const skuId = document.getElementById("skuId").value.trim();
    const quantity = Number(document.getElementById("quantity").value);
    const unitPrice = Number(document.getElementById("unitPrice").value);

    const managerId = document.getElementById("managerId").value.trim();
    const managerPin = document.getElementById("managerPin").value;

    // Basic validation
    if (!/^[6-9][0-9]{9}$/.test(mobile)) {
        showMessage(
            "Enter a valid 10-digit Indian mobile number.",
            "danger"
        );
        return;
    }

    if (!storeId || !tillId || !businessDate || !skuId) {
        showMessage(
            "Please fill in all required fields.",
            "danger"
        );
        return;
    }

    if (!Number.isInteger(quantity) || quantity < 1) {
        showMessage(
            "Quantity must be a positive whole number.",
            "danger"
        );
        return;
    }

    if (!Number.isFinite(unitPrice) || unitPrice <= 0) {
        showMessage(
            "Unit price must be greater than zero.",
            "danger"
        );
        return;
    }

    // Calculate estimated amount for approval guidance.
    const estimatedRefund = Math.round(
        (unitPrice * quantity + Number.EPSILON) * 100
    ) / 100;

    if (estimatedRefund > 1000 && (!managerId || !managerPin)) {
        showMessage(
            "Manager ID and PIN are required for returns above ₹1,000.",
            "danger"
        );
        return;
    }

    if ((managerId && !managerPin) || (!managerId && managerPin)) {
        showMessage(
            "Enter both Manager ID and Manager PIN.",
            "danger"
        );
        return;
    }

    const confirmed = confirm(
        `Process no-receipt return of ₹${estimatedRefund.toFixed(2)}?`
    );

    if (!confirmed) {
        return;
    }

    // Prepare API request
    const requestBody = {
        mobile: mobile,
        store_id: storeId,
        till_id: tillId,
        business_date: businessDate,

        lines: [
            {
                sku_id: skuId,
                qty: quantity,
                unit_price: unitPrice.toFixed(2)
            }
        ]
    };

    // Include manager details only when supplied.
    if (managerId && managerPin) {
        requestBody.manager_id = managerId;
        requestBody.manager_pin = managerPin;
    }

    const submitButton = returnForm.querySelector(
        'button[type="submit"]'
    );

    try {

        submitButton.disabled = true;
        submitButton.textContent = "Processing...";

        const response = await fetch(
            `${API_BASE_URL}/returns/no-receipt`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(requestBody)
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error || data.message || JSON.stringify(data)
            );
        }

        showMessage(
            `No-receipt return successful! Refund: ₹${data.refund_amount}. Return ID: ${data.return_id}. Mobile: ${data.mobile}`,
            "success"
        );

        returnForm.reset();

        // Restore today's date after resetting the form.
        document.getElementById("businessDate").value = localDate;

    } catch (error) {

        showMessage(
            `Return failed: ${error.message}`,
            "danger"
        );

        console.error("No-receipt return error:", error);

    } finally {

        submitButton.disabled = false;
        submitButton.textContent = "Process No-Receipt Return";

    }

});


// ========================================
// DISPLAY SUCCESS / ERROR MESSAGE
// ========================================

function showMessage(message, type) {

    returnMessage.innerHTML = "";

    const alert = document.createElement("div");

    alert.className = `alert alert-${type}`;
    alert.textContent = message;

    returnMessage.appendChild(alert);
}
