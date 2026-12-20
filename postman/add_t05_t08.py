# postman/add_t05_t08.py - adds T-05 and T-08 to the Postman collection
# run from the repo root:  python postman/add_t05_t08.py
# (T-06 is the till's offline queue and T-07 needs a half-paid sale, so those two stay in pytest.)
import json

SOURCE = "postman/pos_acceptance_t01_t04.postman_collection.json"
TARGET = "postman/pos_acceptance_t01_t08.postman_collection.json"


def url(path_parts):
    return {"raw": "{{baseUrl}}/" + "/".join(path_parts), "host": ["{{baseUrl}}"], "path": path_parts}


def item(name, path_parts, body, tests, key=None, prerequest=None):
    headers = [{"key": "Content-Type", "value": "application/json"}]
    if key:
        headers.append({"key": "Idempotency-Key", "value": key})
    events = []
    if prerequest:
        events.append({"listen": "prerequest", "script": {"type": "text/javascript", "exec": prerequest}})
    events.append({"listen": "test", "script": {"type": "text/javascript", "exec": tests}})
    return {"name": name, "event": events,
            "request": {"method": "POST", "header": headers, "url": url(path_parts),
                        "body": {"mode": "raw", "raw": json.dumps(body, indent=2),
                                 "options": {"raw": {"language": "json"}}}}}


def no_receipt(**extra):
    body = {"mobile": "{{t05_mobile}}",
            "lines": [{"sku_id": "SKU009", "qty": 1, "unit_price": "1500.00"}]}
    body.update(extra)
    return body


new_items = [
    item("T-05a No-receipt return of 1,500.00 without a PIN", ["api", "v1", "returns", "no-receipt"],
         no_receipt(),
         prerequest=['// a new customer number each run, so the 2,000 a day limit never carries over',
                     'pm.collectionVariables.set("t05_mobile", "9" + String(Date.now()).slice(-9));'],
         tests=['pm.test("T-05: status is 403", function () { pm.response.to.have.status(403); });',
                'pm.test("T-05: a manager is required", function () { pm.expect(pm.response.json().error).to.eql("manager approval required"); });']),

    item("T-05b The same return with a valid PIN", ["api", "v1", "returns", "no-receipt"],
         no_receipt(manager_id="M01", manager_pin="1234"),
         tests=['pm.test("T-05: status is 201 Created", function () { pm.response.to.have.status(201); });',
                'pm.test("T-05: the refund is 1500.00", function () { pm.expect(pm.response.json().refund_amount).to.eql("1500.00"); });']),

    item("T-08a Create a sale dated yesterday", ["api", "v1", "transactions"],
         {"cashier_id": "C01", "business_date": "{{yesterday}}",
          "lines": [{"sku_id": "SKU001", "qty": 2, "unit_price": "1180.00", "line_discount_pct": 10, "tax_rate": 18}],
          "tenders": [{"method": "cash", "amount": "2124.00"}]},
         key="{{t08_id}}",
         prerequest=['pm.collectionVariables.set("t08_id", pm.variables.replaceIn("{{$guid}}"));',
                     'const day = new Date(); day.setDate(day.getDate() - 1);',
                     'pm.collectionVariables.set("yesterday", day.toISOString().slice(0, 10));'],
         tests=['pm.test("T-08: the old sale is created", function () { pm.response.to.have.status(201); });']),

    item("T-08b Void the sale from the previous business date", ["api", "v1", "transactions", "{{t08_id}}", "void"],
         {"manager_id": "M01", "manager_pin": "1234", "reason_code": "wrong_entry"},
         tests=['pm.test("T-08: status is 422", function () { pm.response.to.have.status(422); });',
                'pm.test("T-08: not the same business day", function () { pm.expect(pm.response.json().error).to.eql("not the same business day"); });']),
]

with open(SOURCE) as source_file:
    collection = json.load(source_file)
collection["info"]["name"] = "RET-CP-02 POS API - acceptance tests T-01 to T-08 (T-06 and T-07 are in pytest)"
collection["item"].extend(new_items)
with open(TARGET, "w") as target_file:
    json.dump(collection, target_file, indent=2)
print("collection written:", len(collection["item"]), "requests")