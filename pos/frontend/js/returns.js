
const returnForm = document.getElementById("returnForm");

returnForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const txnId = document.getElementById("returnTxnId").value.trim();
    const lineNo = Number(document.getElementById("returnLineNo").value);
    const qty = Number(document.getElementById("returnQty").value);
    const refundTender = document.getElementById("refundTender").value;
    const statusMessage = document.getElementById("returnStatus");

    if (!txnId || lineNo <= 0 || qty <= 0) {
        statusMessage.textContent = "Please enter valid return details.";
        return;
    }

    const confirmed = window.confirm(
        `Are you sure you want to return ${qty} item(s) from transaction ${txnId}?`
    );

    if (!confirmed) {
        statusMessage.textContent = "Return cancelled.";
        return;
    }

    statusMessage.textContent = "Processing return...";

    try {
        const response = await fetch(
            `/api/v1/transactions/${encodeURIComponent(txnId)}/returns`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    lines: [
                        {
                            line_no: lineNo,
                            qty: qty
                        }
                    ],
                    refund_tender: refundTender
                })
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Return failed.");
        }

        statusMessage.textContent =
            `Return successful! Return ID: ${result.return_id}. ` +
            `Refund amount: ₹${result.refund_amount}`;

        returnForm.reset();

    } catch (error) {
        statusMessage.textContent = `Error: ${error.message}`;
    }
});
