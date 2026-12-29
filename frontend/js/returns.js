(() => {
  const API = window.API_BASE_URL;
  const form = document.getElementById("returnForm");
  const message = document.getElementById("returnMessage");

  function show(kind, text) {
    message.className = `alert alert-${kind}`;
    message.textContent = text;
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!form.checkValidity()) {
      form.classList.add("was-validated");
      return;
    }

    const txnId = form.return_txn_id.value.trim();
    const qty = Number(form.return_qty.value);
    if (!confirm(`Return ${qty} item(s) from sale ${txnId}?`)) return;

    try {
      const response = await fetch(`${API}/transactions/${txnId}/returns`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          lines: [{ line_no: Number(form.return_line_no.value), qty }],
          refund_tender: form.refund_tender.value,
        }),
      });
      const data = await response.json();
      if (!response.ok) {
        show("danger", `${response.status}: ${data.error}`);
        return;
      }
      show("success", `Return saved. Refund ${data.refund_amount}. Return ID ${data.return_id}`);
      form.reset();
      form.classList.remove("was-validated");
    } catch (error) {
      show("danger", "Cannot reach the server. Is the API running?");
    }
  });
  form.addEventListener("reset", () => {
    form.classList.remove("was-validated");
    message.className = "alert d-none";
  });
})();