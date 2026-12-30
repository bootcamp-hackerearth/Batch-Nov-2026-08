"use strict";

const form = document.getElementById("noReceiptReturnForm");

form.addEventListener("submit", async function (event) {

    event.preventDefault();

    const mobile = document.getElementById("customerMobile").value.trim();
    const skuId = document.getElementById("productSku").value.trim();
    const qty = Number(document.getElementById("returnQuantity").value);
    const unitPrice = Number(document.getElementById("returnUnitPrice").value);

    const managerId = document.getElementById("managerId").value.trim();
    const managerPin = document.getElementById("managerPin").value.trim();

    const message = document.getElementById("returnMessage");
    const submitButton = document.getElementById("submitReturn");

    message.className = "mt-3";
    message.textContent = "";

    // Validate customer mobile number
    if (!/^[0-9]{10}$/.test(mobile)) {
        message.className = "alert alert-danger mt-3";
        message.textContent = "Enter a valid 10-digit mobile number.";
        return;
    }

    // Validate product and return details
    if (!skuId || !Number.isInteger(qty) || qty <= 0 ||
        !Number.isFinite(unitPrice) || unitPrice <= 0) {

        message.className = "alert alert-danger mt-3";
        message.textContent = "Please enter valid product and return details.";
        return;
    }

    // Manager ID and PIN must be entered together
    if ((managerId && !managerPin) || (!managerId && managerPin)) {

        message.className = "alert alert-danger mt-3";
        message.textContent = "Enter both Manager ID and Manager PIN.";
        return;
    }

    const confirmed = window.confirm(
        `Are you sure you want to return ${qty} item(s) without a receipt?`
    );

    if (!confirmed) {
        message.className = "alert alert-warning mt-3";
        message.textContent = "No-receipt return cancelled.";
        return;
    }

    // Prepare API request data
    const returnData = {
        mobile: mobile,

        lines: [{
            sku_id: skuId,
            qty: qty,
            unit_price: unitPrice
        }]
    };

    if (managerId && managerPin) {
        returnData.manager_id = managerId;
        returnData.manager_pin = managerPin;
    }

    message.className = "alert alert-info mt-3";
    message.textContent = "Processing no-receipt return...";

    submitButton.disabled = true;

    try {

        const response = await fetch(
            "/api/v1/returns/no-receipt",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(returnData)
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.error || "No-receipt return failed."
            );
        }

        message.className = "alert alert-success mt-3";

        message.textContent =
            "No-receipt return successful! Return ID: " +
            result.return_id +
            " | Refund amount: ₹" +
            result.refund_amount;

        form.reset();

    } catch (error) {

        message.className = "alert alert-danger mt-3";
        message.textContent = "Error: " + error.message;

    } finally {

        submitButton.disabled = false;

    }

});