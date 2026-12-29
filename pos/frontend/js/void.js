
const voidForm = document.getElementById("voidForm");

voidForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const txnId = document.getElementById("voidTxnId").value.trim();
    const managerId = document.getElementById("managerId").value.trim();
    const managerPin = document.getElementById("managerPin").value.trim();
    const reasonCode = document.getElementById("voidReason").value;

    const statusMessage = document.getElementById("voidStatus");

    if (!txnId || !managerId || !managerPin) {
        statusMessage.className = "alert alert-danger mt-3";
        statusMessage.textContent = "Please provide all required details.";
        return;
    }

    const confirmed = window.confirm(
        `Are you sure you want to void transaction ${txnId}?`
    );

    if (!confirmed) {
        statusMessage.className = "alert alert-warning mt-3";
        statusMessage.textContent = "Transaction void cancelled.";
        return;
    }

    statusMessage.className = "alert alert-info mt-3";
    statusMessage.textContent = "Processing void request...";

    try {
        const response = await fetch(
            `/api/v1/transactions/${encodeURIComponent(txnId)}/void`,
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
            throw new Error(result.error || "Unable to void transaction.");
        }

        statusMessage.className = "alert alert-success mt-3";
        statusMessage.textContent =
            "Transaction voided successfully! " +
            JSON.stringify(result);

        voidForm.reset();

    } catch (error) {
        statusMessage.className = "alert alert-danger mt-3";
        statusMessage.textContent = "Error: " + error.message;
    }
});
