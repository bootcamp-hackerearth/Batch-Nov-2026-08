
// ========================================
// POS CENTRAL - RECEIPT RETURN
// ========================================
const RETURNS_API_BASE_URL = "http://127.0.0.1:5000/api/v1";

// Get the return form
const returnForm = document.getElementById("returnForm");

// Get the message area
const returnMessage = document.getElementById("returnMessage");

// Listen for form submission
returnForm.addEventListener("submit", async function (event) {

    // Prevent page refresh
    event.preventDefault();

    // Get form values
    const txnId = document.getElementById("txnId").value.trim();
    const lineNo = Number(document.getElementById("lineNo").value);
    const quantity = Number(document.getElementById("quantity").value);
    const refundMethod = document.getElementById("refundMethod").value;

    // Clear previous message
    returnMessage.innerHTML = "";

    // Basic JavaScript validation
    if (!txnId || !lineNo || !quantity || !refundMethod) {
        showMessage("Please fill in all fields.", "danger");
        return;
    }

    if (lineNo < 1 || quantity < 1) {
        showMessage("Line number and quantity must be positive.", "danger");
        return;
    }

    // Confirm return
    const confirmed = confirm(
        "Are you sure you want to process this product return?"
    );

    if (!confirmed) {
        return;
    }

    // Prepare request body
    const requestBody = {
        lines: [
            {
                line_no: lineNo,
                qty: quantity
            }
        ],
        refund_tender: {
            method: refundMethod
        }
    };

    try {

        // Disable button while processing
        const submitButton = returnForm.querySelector(
            'button[type="submit"]'
        );

        submitButton.disabled = true;
        submitButton.textContent = "Processing...";

        // Send POST request to Flask API
        // Get JWT access token from localStorage
        const token = sessionStorage.getItem("posAccessToken");

        // Check whether the user is logged in
        if (!token) {
            throw new Error("Please login first. Authentication token not found.");
        }

        // Send POST request to Flask API
        const response = await fetch(
            `${RETURNS_API_BASE_URL}/transactions/${encodeURIComponent(txnId)}/returns`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },
                body: JSON.stringify(requestBody)
            }
        );

        // Read API response
       const responseText = await response.text();

        let data = {};

        try {
            data = responseText ? JSON.parse(responseText) : {};
        } catch {
            throw new Error("Server returned an invalid response.");
        }

        if (!response.ok) {
            throw new Error(
                data.message || data.error || `HTTP Error: ${response.status}`
            );
        }

        if (!response.ok) {
            throw new Error(
                data.message || data.error || JSON.stringify(data)
            );
        }

        // Display success message
        showMessage(
            `Return successful! Refund amount: ₹${data.refund_amount}. Return ID: ${data.return_id}`,
            "success"
        );

        // Reset form after successful return
        returnForm.reset();

    } catch (error) {

        // Display error message
        showMessage(
            `Return failed: ${error.message}`,
            "danger"
        );

        console.error("Receipt return error:", error);

    } finally {

        // Enable button again
        const submitButton = returnForm.querySelector(
            'button[type="submit"]'
        );

        submitButton.disabled = false;
        submitButton.textContent = "Process Return";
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
