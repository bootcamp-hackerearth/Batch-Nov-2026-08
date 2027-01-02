
"use strict";

/* ==========================================
   RETAILGRID - NO-RECEIPT RETURNS
========================================== */

(function () {

    // ======================================
    // 1. GET HTML ELEMENTS
    // ======================================

    const returnForm =
        document.getElementById("noReceiptReturnForm");

    const returnMessage =
        document.getElementById("noReceiptReturnMessage");

    const businessDateInput =
        document.getElementById("businessDate");

    // Stop if this page is not currently loaded.
    if (!returnForm || !returnMessage || !businessDateInput) {
        console.error("No-Receipt Returns page elements not found.");
        return;
    }

    const submitButton =
        returnForm.querySelector('button[type="submit"]');

    // ======================================
    // 2. SET TODAY'S BUSINESS DATE
    // ======================================

    function getLocalDate() {

        const today = new Date();

        return new Date(
            today.getTime() -
            today.getTimezoneOffset() * 60000
        ).toISOString().split("T")[0];
    }

    const localDate = getLocalDate();

    businessDateInput.value = localDate;

    // ======================================
    // 3. DISPLAY MESSAGE
    // ======================================

    function showMessage(text, type = "danger") {

        returnMessage.replaceChildren();

        const alert = document.createElement("div");

        alert.className = `alert alert-${type}`;
        alert.textContent = text;

        returnMessage.appendChild(alert);
    }

    function clearMessage() {
        returnMessage.replaceChildren();
    }

    // ======================================
    // 4. FORM SUBMISSION
    // ======================================

    returnForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        clearMessage();

        // HTML form validation.
        if (!returnForm.checkValidity()) {

            returnForm.classList.add("was-validated");
            returnForm.reportValidity();

            return;
        }

        // ======================================
        // 5. GET FORM VALUES
        // ======================================

        const mobile =
            document.getElementById("mobile").value.trim();

        const storeId =
            document.getElementById("storeId").value.trim();

        const tillId =
            document.getElementById("tillId").value.trim();

        const businessDate =
            businessDateInput.value;

        const skuId =
            document.getElementById("skuId").value.trim();

        const quantity =
            Number(document.getElementById("quantity").value);

        const unitPrice =
            Number(document.getElementById("unitPrice").value);

        const managerId =
            document.getElementById("managerId").value.trim();

        const managerPin =
            document.getElementById("managerPin").value.trim();

        // ======================================
        // 6. VALIDATION
        // ======================================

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

        // Calculate estimated individual return amount.
        const estimatedRefund = Math.round(
            (unitPrice * quantity + Number.EPSILON) * 100
        ) / 100;

        // Manager approval required above ₹1,000.
        if (estimatedRefund > 1000 && (!managerId || !managerPin)) {

            showMessage(
                "Manager ID and Manager PIN are required for returns above ₹1,000.",
                "danger"
            );

            return;
        }

        // Both manager fields must be entered together.
        if ((managerId && !managerPin) || (!managerId && managerPin)) {

            showMessage(
                "Please enter both Manager ID and Manager PIN.",
                "danger"
            );

            return;
        }

        // ======================================
        // 7. CONFIRM RETURN
        // ======================================

        const confirmed = confirm(
            `Process no-receipt return of ₹${estimatedRefund.toFixed(2)}?`
        );

        if (!confirmed) {
            return;
        }

        // ======================================
        // 8. PREPARE REQUEST BODY
        // ======================================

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

        if (managerId) {
            requestBody.manager_id = managerId;
        }

        if (managerPin) {
            requestBody.manager_pin = managerPin;
        }

        // ======================================
        // 9. SEND REQUEST TO BACKEND
        // ======================================

        const originalButtonText = submitButton.textContent;

        try {

            submitButton.disabled = true;
            submitButton.textContent = "Processing...";

            const response = await window.apiFetch(
                `${window.API_BASE_URL}/returns/no-receipt`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json",
                        "Accept": "application/json"
                    },

                    body: JSON.stringify(requestBody)
                }
            );

            const responseText = await response.text();

            let data = {};

            try {
                data = responseText ? JSON.parse(responseText) : {};
            } catch {
                throw new Error(
                    "Server returned an invalid response."
                );
            }

            if (!response.ok) {

                if (response.status === 401) {
                    throw new Error(
                        "Session expired or unauthorized. Please login again."
                    );
                }

                throw new Error(
                    data.error ||
                    data.message ||
                    `Request failed with status ${response.status}.`
                );
            }

            // ======================================
            // 10. SUCCESS RESPONSE
            // ======================================

            const refundAmount =
                data.refund_amount !== undefined
                    ? Number(data.refund_amount).toFixed(2)
                    : estimatedRefund.toFixed(2);

            const returnId =
                data.return_id || "Not provided";

            showMessage(
                `No-receipt return successful! Refund: ₹${refundAmount}. Return ID: ${returnId}.`,
                "success"
            );

            // Reset form after successful return.
            returnForm.reset();

            // Restore today's business date.
            businessDateInput.value = localDate;

            returnForm.classList.remove("was-validated");

        } catch (error) {

            console.error(
                "No-receipt return error:",
                error
            );

            showMessage(
                `Return failed: ${error.message}`,
                "danger"
            );

        } finally {

            submitButton.disabled = false;
            submitButton.textContent = originalButtonText;
        }

    });

    console.log("RetailGrid No-Receipt Returns initialized.");

})();
