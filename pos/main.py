import csv
from datetime import date

from pos.config import Config
from pos.domain.exceptions import PosError
from pos.domain.models import Txn_line, to_paise, to_rupees
from pos.domain.returns import return_no_receipt, return_with_receipt
from pos.domain.tenders import make_tender
from pos.domain.totals import calc_totals
from pos.reports.reconciliation import reconcile_till
from pos.sync.sync_service import sync_offline
from pos.till.offline_queue import OfflineQueue
from pos.till.sale_service import SalesStore
from pos.till.void_services import void_sale


def main():
    # load sample items from csv into a dict
    skus={}
    with open("pos/data/sample/sample_sku.csv", "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            skus[row["sku_id"]]=row

    store=SalesStore()
    queue=OfflineQueue("pos/data/offline_queue.json", Config.OFFLINE_MAX_TXNS, Config.OFFLINE_MAX_HOURS)
    bill_lines={}   # save lines per bill so returns work
    bill_tenders={} # save tender amt per bill for eod
    returned={}     # track returned qty per bill
    mob_refunds={}  # track daily no-receipt refund per mobile
    refunds=[]      # list of all refund amts for eod



    while True:
        print("\nPOS TILL")
        print("1. Show Products")
        print("2. New Sale")
        print("3. View Sales")
        print("4. Return Item")
        print("5. Void Sale")
        print("6. Offline Queue / Sync")
        print("7. EOD Check")
        print("0. Exit")

        choice=input("Enter choice: ").strip()

        try:
            if choice=="1":
                for item in skus.values():
                    print(item["sku_id"], "-", item["name"], "Rs."+item["unit_price_inr"], f"({item['tax_rate']}% gst)")

            elif choice=="2":
                bill_id="TXN-"+str(len(store.transactions)+1)
                lines=[]
                while True:
                    sku=input("Enter SKU (or done): ").strip().upper()
                    if sku=="DONE":   #until we enter done we can add more items
                        break
                    if sku not in skus: #cjecking if prodict id is in the product list(sample.csv)
                        print("unknown sku, try again")
                        continue
                    item=skus[sku]
                    qty=int(input("Qty: "))
                    disc=float(input("Discount % (0 if none): ") or 0)
                    price=to_paise(float(item["unit_price_inr"]))
                    lines.append(Txn_line(bill_id, len(lines)+1, sku, qty, price, disc, int(item["tax_rate"])))

                totals=calc_totals(lines)  # get total before asking payment
                print("Total to pay: Rs."+to_rupees(totals["grand_total"]))

                method=input("Payment (cash/card/upi/gift_card): ").strip()
                paid=to_paise(float(input("Amount in Rs: ")))
                ref=None
                if method!="cash":
                    ref=input("Enter token / upi ref / gift card id: ").strip()
                tender=make_tender(bill_id, 1, method, paid, ref, {"GC-123456": 500000})
                mgr_id=None
                mgr_pin= None
                reason=None
                if totals["needs_approval"]:
                       print("manager approval is needed !!")
                       mgr_id=input("Manager ID (enter to skip): ").strip() or None
                       mgr_pin=input("Manager PIN (enter to skip): ").strip() or None
                       reason=input("Reason (enter to skip): ").strip() or None
                       
                offline=input("Offline bill? (y/n): ").strip().lower()=="y"
                #create sale takes cashierid, lines of prodcut, tenders, txn_id, date, offline, mng_id, mng_pin, reason_code
                sale_object=store.create_sale("C01", lines, [tender], bill_id, date.today(), offline, mgr_id, mgr_pin, reason)
                if offline:
                    # keep the full bill in the queue so /api/v1/sync can accept it later
                    payload={
                        "txn_id": bill_id,
                        "grand_total": sale_object["txn"].grand_total/100,
                        "lines": [
                            {
                                "sku_id": l.sku_id,
                                "qty": l.qty,
                                "unit_price": l.unit_price/100,
                                "line_discount_pct": l.line_discount_pct,
                                "tax_rate": l.tax_rate,
                            }
                            for l in lines
                        ],
                        "tenders": [{"method": tender.method, "amount": tender.amount/100, "reference": tender.reference}],
                    }
                    queue.enqueue(bill_id, payload, [tender.method])
                bill_lines[bill_id]=lines
                bill_tenders[bill_id]=tender.amount
                print("Bill saved:", bill_id, "| Total: Rs."+to_rupees(sale_object["txn"].grand_total), "| Change: Rs."+to_rupees(sale_object["change"]))

            elif choice=="3":
                if not store.transactions:
                    print("no bills yet")
                for tid, t in store.transactions.items():
                    print(tid, "|", t.status, "| Rs."+to_rupees(t.grand_total), "| offline:", t.offline)
                    for l in bill_lines[tid]:
                        print("  Line", l.line_no, "-", l.sku_id, "x"+str(l.qty), "Rs."+to_rupees(l.line_total))

            elif choice=="4":
                options=input("1.With receipt  2.No receipt: ").strip()
                if options=="1":
                    tid=input("Bill id (like TXN-1): ").strip().upper()
                    txn=store.transactions[tid]
                    for l in bill_lines[tid]:
                        print("  Line", l.line_no, "-", l.sku_id, "bought:", l.qty)
                    line_no=int(input("Line no: "))
                    qty=int(input("Return qty: "))
                    if tid not in returned:
                        returned[tid]={}
                    sale_object=  return_with_receipt(txn, bill_lines[tid], returned[tid], [{"line_no": line_no, "qty": qty}], date.today())
                    returned[tid][line_no]=returned[tid].get(line_no, 0)+qty
                elif options=="2":
                    mob=input("Customer mobile: ").strip()
                    amt=to_paise(float(input("Refund Rs: ")))
                    mgr_id=input("Manager ID (enter to skip): ").strip() or None
                    mgr_pin=input("Manager PIN (enter to skip): ").strip() or None
                    sale_object=return_no_receipt(mob, amt, mob_refunds.get(mob, 0), mgr_id, mgr_pin)
                    mob_refunds[mob]=mob_refunds.get(mob, 0)+sale_object["refund_amount"]
                else:
                    print("pick 1 or 2")
                    continue

                refunds.append(sale_object["refund_amount"])
                print("Refund done: Rs."+to_rupees(sale_object["refund_amount"]))

            elif choice=="5":
                tid=input("Bill id to void (like TXN-1): ").strip().upper()
                txn=store.transactions[tid]
                mgr_id=input("Manager ID: ").strip()
                mgr_pin=input("Manager PIN: ").strip()
                reason=input("Void reason: ").strip() or "mistake"
                log=void_sale(txn, date.today(), mgr_id, mgr_pin, reason)
                print("Voided", tid, "action:", log.action)

            elif choice=="6":
                batch=queue.get_batch()
                print("Bills waiting in queue:", len(batch))
                print("Offline limit reached?", queue.is_limit_reached())
                url=input("Server URL to sync (enter to skip): ").strip()
                if url:
                    print(sync_offline(queue, url, "pos/data/sync_log.json"))

            elif choice=="7":
                # skip voided bills and add refunds into changes for eod math
                sales=[]
                tenders=[]
                changes=[]
                for tid, t in store.transactions.items():
                    if t.status!="voided":
                        sales.append(t.grand_total)
                        tenders.append(bill_tenders[tid])
                        changes.append(store.changes[tid])
                changes=changes+refunds
                report=reconcile_till(Config.STORE_ID, Config.TILL_ID, date.today(), sales, refunds, tenders, changes)
                print("Difference: Rs."+report["difference_inr"], "| Exceptions:", report["exceptions"])

            elif choice=="0":
                print("closing till...")
                break

            else:
                print("wrong option, try 0 to 7")

        except PosError as e:
            # catches our custom errors like tender short, wrong pin, pci card etc
            print("POS Error:", e)
        except Exception as e:
            # catches bad sku, non-number qty etc
            print("Invalid input:", e)


if __name__=="__main__":
    main()
