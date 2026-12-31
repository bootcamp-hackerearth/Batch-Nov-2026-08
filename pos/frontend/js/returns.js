const returnForm=document.getElementById("returnForm");
const returnMsg=document.getElementById("returnMsg");

returnForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  returnMsg.textContent="";

  const txnId=document.getElementById("txn_id").value.trim();
  const lineNo=Number(document.getElementById("line_no").value);
  const qty=Number(document.getElementById("qty").value);
  const refundTender=document.getElementById("refund_tender").value;

  // ask confirmation before sending return
  if (!confirm(`Confirm return of ${qty} item(s) on line ${lineNo} for bill ${txnId}?`)) {
    returnMsg.textContent="Return cancelled.";
    return;
  }

  try {
    const res=await fetch(`http://127.0.0.1:5000/api/v1/transactions/${txnId}/returns`, {
      method:"POST",
      headers: { "Content-Type": "application/json" },
      body:JSON.stringify({
        lines: [{ line_no: lineNo, qty: qty }],
        refund_tender: refundTender
      })
    });

    const data=await res.json();
    if (!res.ok) {
      returnMsg.textContent="Error: " + data.error;
      return;
    }

    returnMsg.textContent=`Return processed! Return ID: ${data.return_id} | Refund: Rs.${data.refund_amount}`;
  } catch (err) {
    returnMsg.textContent="Server not reachable.";
  }
});

document.getElementById("resetBtn").addEventListener("click", () => {
  returnMsg.textContent="";
});