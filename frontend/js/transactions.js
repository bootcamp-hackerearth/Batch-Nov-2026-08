(() => {
  const API = window.API_BASE_URL;
  const result = document.getElementById("result");
  const cart = [];
  const $ = (id) => document.getElementById(id);
  const money = (paise) => `₹${(paise / 100).toFixed(2)}`;
  const lineTotals = (l) => {
  const gross = l.qty * Math.round(Number(l.unit_price) * 100);
  const discount = Math.round(gross * l.line_discount_pct / 100);
  const total = gross - discount;
  const tax = Math.round(total * l.tax_rate / (100 + l.tax_rate));
  return { gross, discount, total, tax };
};

  function show(kind, text) {
    result.className = `alert alert-${kind}`;
    result.textContent = text;
  }

 function render() {
  let gross = 0, discount = 0, total = 0, tax = 0;
  $("cartBody").innerHTML = cart.length ? cart.map((l, i) => {
    const t = lineTotals(l);
    gross += t.gross; discount += t.discount; total += t.total; tax += t.tax;
    return `<tr><td>${l.sku_id}</td><td>${l.unit_price}</td><td>${l.qty}</td>
      <td>${l.line_discount_pct}</td><td>${l.tax_rate}%</td>
      <td>${money(t.total)}</td>
      <td><button type="button" class="btn btn-sm btn-outline-danger" data-remove="${i}">Remove</button></td></tr>`;
  }).join("") : `<tr><td colspan="7" class="text-center">Your cart is empty. Add items above.</td></tr>`;
  $("sumSubtotal").textContent = money(gross);
  $("sumDiscount").textContent = money(discount);
  $("sumTax").textContent = money(tax);
  $("sumTotal").textContent = money(total);
}

  $("addLine").addEventListener("click", () => {
    if (![...document.querySelectorAll(".line-input")].every((i) => i.reportValidity())) return;
    cart.push({
      sku_id: $("sku_id").value.trim(),
      qty: Number($("qty").value),
      unit_price: $("unit_price").value,
      line_discount_pct: Number($("discount").value || 0),
      tax_rate: Number($("tax_rate").value),
    });
    $("sku_id").value = ""; $("unit_price").value = ""; $("qty").value = 1; $("discount").value = 0;
    render();
  });

  $("cartBody").addEventListener("click", (event) => {
    const index = event.target.dataset.remove;
    if (index !== undefined) { cart.splice(index, 1); render(); }
  });

  $("method").addEventListener("change", () => {
    $("reference").required = $("method").value !== "cash";
  });

  $("resetSale").addEventListener("click", () => {
    document.querySelectorAll(".sale-input, .line-input").forEach((i) => {
      if (i.type === "checkbox") i.checked = false;
      else if (i.tagName !== "SELECT") i.value = "";
    });
    $("method").value = "cash"; $("reason_code").value = ""; $("qty").value = 1; $("discount").value = 0;
    cart.length = 0;
    result.className = "alert d-none";
    render();
  });

  $("submitSale").addEventListener("click", async () => {
    if (![...document.querySelectorAll(".sale-input")].every((i) => i.reportValidity())) return;
    if (!cart.length) { show("danger", "Add at least one item to the cart."); return; }

    const body = {
      store_id: $("store_id").value.trim() || undefined,
      till_id: $("till_id").value.trim() || undefined,
      cashier_id: $("cashier_id").value.trim(),
      business_date: $("business_date").value || undefined,
      offline: $("offline").checked,
      lines: cart,
      tenders: [{
        method: $("method").value,
        amount: $("amount").value,
        reference: $("reference").value.trim() || null,
      }],
    };
    if ($("manager_id").value.trim()) {
      body.approval = {
        manager_id: $("manager_id").value.trim(),
        manager_pin: $("manager_pin").value,
        reason_code: $("reason_code").value || undefined,
      };
    }

    try {
      const response = await fetch(`${API}/transactions`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "Idempotency-Key": crypto.randomUUID() },
        body: JSON.stringify(body),
      });
      const data = await response.json();
      if (!response.ok) { show("danger", `${response.status}: ${data.error}`); return; }
      show("success", `Sale saved. Total ${data.grand_total} (tax ${data.tax_total}). ID ${data.txn_id}`);
      $("resetSale").click();
      $("void_txn_id").value = data.txn_id;
      result.className = "alert alert-success";
    } catch (error) {
      show("danger", "Cannot reach the server. Is the API running?");
    }
  });

  const voidMessage = $("voidResult");

  function showVoid(kind, text) {
    voidMessage.className = `alert alert-${kind}`;
    voidMessage.textContent = text;
  }

  $("voidSale").addEventListener("click", async () => {
    if (![...document.querySelectorAll(".void-input")].every((i) => i.reportValidity())) return;
    const txnId = $("void_txn_id").value.trim();
    if (!confirm(`Void sale ${txnId}? This cannot be undone.`)) return;

    try {
      const response = await fetch(`${API}/transactions/${txnId}/void`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          manager_id: $("void_manager_id").value.trim(),
          manager_pin: $("void_manager_pin").value,
          reason_code: $("void_reason").value,
        }),
      });
      const data = await response.json();
      if (!response.ok) {
        showVoid("danger", `${response.status}: ${data.error}`);
        return;
      }
      showVoid("success", `Sale ${txnId} voided. Status: ${data.status}`);
    } catch (error) {
      showVoid("danger", "Cannot reach the server. Is the API running?");
    }
  });

  render();
})();