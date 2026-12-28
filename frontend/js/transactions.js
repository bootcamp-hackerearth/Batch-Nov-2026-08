const API = "http://127.0.0.1:5000/api/v1";
const form = document.getElementById("sale-form");
const result = document.getElementById("result");
const method = document.getElementById("method");
const reference = document.getElementById("reference");

function show(kind, text) {
  result.className = `alert alert-${kind}`;
  result.textContent = text;
}

// every method except cash needs a reference
method.addEventListener("change", () => {
  reference.required = method.value !== "cash";
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!form.checkValidity()) {
    form.classList.add("was-validated");
    return;
  }

  const body = {
    cashier_id: form.cashier_id.value.trim(),
    lines: [{
      sku_id: form.sku_id.value.trim(),
      qty: Number(form.qty.value),
      unit_price: form.unit_price.value,
      line_discount_pct: Number(form.discount.value || 0),
      tax_rate: Number(form.tax_rate.value),
    }],
    tenders: [{
      method: method.value,
      amount: form.amount.value,
      reference: reference.value.trim() || null,
    }],
  };

  try {
    const response = await fetch(`${API}/transactions`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Idempotency-Key": crypto.randomUUID(),
      },
      body: JSON.stringify(body),
    });
    const data = await response.json();
    if (!response.ok) {
      show("danger", `${response.status}: ${data.error}`);
      return;
    }
    show("success", `Sale saved. Total ${data.grand_total} (tax ${data.tax_total}). ID ${data.txn_id}`);
    form.reset();
    form.classList.remove("was-validated");
  } catch (error) {
    show("danger", "Cannot reach the server. Is the API running?");
  }
});