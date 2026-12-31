    const cart = [];

const cartBody = document.getElementById("cartBody");
const historyBody = document.getElementById("historyBody");
const msgBox = document.getElementById("saleMsg");

document.getElementById("business_date").valueAsDate = new Date();

function renderCart() {
  if (cart.length === 0) {
    cartBody.innerHTML = '<tr><td colspan="8">Your cart is empty. Add products above.</td></tr>';
  } else {
    cartBody.innerHTML = cart.map((item, idx) => {
      const gross = item.qty * item.unit_price;
      const disc = gross * (item.line_discount_pct / 100);
      const total = gross - disc;
      return `<tr>
        <td>${idx + 1}</td>
        <td>${item.sku_id}</td>
        <td>${item.unit_price.toFixed(2)}</td>
        <td>${item.qty}</td>
        <td>${item.line_discount_pct}%</td>
        <td>${item.tax_rate}%</td>
        <td>${total.toFixed(2)}</td>
        <td><button type="button" onclick="removeItem(${idx})">Remove</button></td>
      </tr>`;
    }).join("");
  }

  let sub = 0;
  let discSum = 0;
  let taxSum = 0;
  let grand = 0;
  for (const item of cart) {
    const gross = item.qty * item.unit_price;
    const d = gross * (item.line_discount_pct / 100);
    const net = gross - d;
    const tax = net * (item.tax_rate / (100 + item.tax_rate));
    sub += gross;
    discSum += d;
    taxSum += tax;
    grand += net;
  }

  document.getElementById("subTotal").textContent = sub.toFixed(2);
  document.getElementById("discTotal").textContent = discSum.toFixed(2);
  document.getElementById("taxTotal").textContent = taxSum.toFixed(2);
  document.getElementById("grandTotal").textContent = grand.toFixed(2);
}

window.removeItem = function (idx) {
  cart.splice(idx, 1);
  renderCart();
};

document.getElementById("addBtn").addEventListener("click", () => {
  const sku = document.getElementById("sku_id").value.trim();
  const price = Number(document.getElementById("unit_price").value);
  const qty = Number(document.getElementById("qty").value);
  const disc = Number(document.getElementById("disc").value || 0);
  const tax = Number(document.getElementById("tax_rate").value);

  if (!sku || price <= 0 || qty < 1) {
    msgBox.textContent = "Enter valid SKU, price and qty.";
    return;
  }

  cart.push({ sku_id: sku, unit_price: price, qty: qty, line_discount_pct: disc, tax_rate: tax });
  renderCart();
});

document.getElementById("resetBtn").addEventListener("click", () => {
  cart.length = 0;
  renderCart();
  msgBox.textContent = "";
});

document.getElementById("saleForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  msgBox.textContent = "";

  if (cart.length === 0) {
    msgBox.textContent = "Cart is empty. Add at least 1 product.";
    return;
  }

  const payload = {
    store_id: document.getElementById("store_id").value.trim(),
    till_id: document.getElementById("till_id").value.trim(),
    cashier_id: document.getElementById("cashier_id").value.trim(),
    offline: document.getElementById("offline").checked,
    lines: cart,
    tenders: [{
      method: document.getElementById("method").value,
      amount: Number(document.getElementById("amount").value),
      reference: document.getElementById("reference").value.trim() || null
    }],
    manager_id: document.getElementById("manager_id").value.trim() || null,
    manager_pin: document.getElementById("manager_pin").value.trim() || null,
    reason_code: document.getElementById("reason_code").value || null
  };

  try {
    const res = await fetch("http://127.0.0.1:5000/api/v1/transactions", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "IdempotencyKey": crypto.randomUUID()
      },
      body: JSON.stringify(payload)
    });

    const data = await res.json();
    if (!res.ok) {
      msgBox.textContent = "Error: " + data.error;
      return;
    }

    msgBox.textContent = `Sale saved! Bill: ${data.txn_id} | Grand Total: Rs.${data.grand_total}`;
    const row = `<tr>
      <td>${data.txn_id}</td>
      <td>${document.getElementById("business_date").value}</td>
      <td>${payload.cashier_id}</td>
      <td>Rs.${data.grand_total}</td>
      <td>completed</td>
    </tr>`;
    if (historyBody.textContent.includes("No transactions")) {
      historyBody.innerHTML = row;
    } else {
      historyBody.insertAdjacentHTML("afterbegin", row);
    }
  } catch (err) {
    msgBox.textContent = "Server not reachable.";
  }
});
