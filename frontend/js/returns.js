
(function () {

    function initializeReturnsPage() {

        const returnForm = document.getElementById("returnForm");

        if (!returnForm) return;

        const returnButton = document.getElementById("returnButton");
        const returnStatus = document.getElementById("returnStatus");

        returnForm.addEventListener("submit", async function (event) {

            event.preventDefault();

            // HTML5 validation
            if (!returnForm.checkValidity()) {
                returnForm.reportValidity();
                return;
            }

            const txnId = document
                .getElementById("returnTxnId")
                .value.trim();

            const lineNo = Number(
                document.getElementById("returnLineNo").value
            );

            const qty = Number(
                document.getElementById("returnQty").value
            );

            const method = document
                .getElementById("refundMethod").value;

            // Confirmation before processing
            const confirmed = window.confirm(
                `Are you sure you want to return ${qty} item(s) from this transaction?`
            );

            if (!confirmed) {
                returnStatus.textContent = "Return cancelled.";
                returnStatus.className = "mt-4 text-secondary";
                return;
            }

            // Backend request payload
            const payload = {
                lines: [
                    {
                        line_no: lineNo,
                        qty: qty
                    }
                ],
                refund_tender: {
                    method: method
                }
            };

            try {

                returnButton.disabled = true;
                returnButton.textContent = "Processing...";

                returnStatus.textContent = "Processing your return...";
                returnStatus.className = "mt-4 text-info";

                const response = await fetch(
                    `${window.API_BASE_URL}/transactions/${encodeURIComponent(txnId)}/returns`,
                    {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify(payload)
                    }
                );

                const result = await response.json();

                if (!response.ok) {
                    throw new Error(
                        result.error || "Return could not be processed."
                    );
                }

                // Success message
                returnStatus.textContent =
                    `Return successful! Return ID: ${result.return_id}. ` +
                    `Refund amount: ₹${result.refund_amount}`;

                returnStatus.className = "mt-4 text-success";

                returnForm.reset();

            } catch (error) {

                // Error message
                returnStatus.textContent = error.message;
                returnStatus.className = "mt-4 text-danger";

            } finally {

                returnButton.disabled = false;
                returnButton.textContent = "Process Return";

            }

        });

    }

    // Initialize when shared app.js loads this page
    initializeReturnsPage();

})();
