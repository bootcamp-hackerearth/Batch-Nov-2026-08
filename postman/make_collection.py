# postman/make_collection.py - writes pos_acceptance_t01_t04.postman_collection.json
# run from the repo root:  python postman/make_collection.py
import json


def url(path_parts, query=None):
    raw = "{{baseUrl}}/" + "/".join(path_parts)
    u = {"raw": raw, "host": ["{{baseUrl}}"], "path": path_parts}
    if query:
        u["raw"] += "?" + "&".join(f"{k}={v}" for k, v in query)
        u["query"] = [{"key": k, "value": v} for k, v in query]
    return u


def js(*lines):
    return {"type": "text/javascript", "exec": list(lines)}


def item(name, method, path_parts, body=None, key=None, prerequest=None, tests=(), query=None):
    headers = []
    if body is not None:
        headers.append({"key": "Content-Type", "value": "application/json"})
    if key:
        headers.append({"key": "Idempotency-Key", "value": key})
    request = {"method": method, "header": headers, "url": url(path_parts, query)}
    if body is not None:
        request["body"] = {"mode": "raw", "raw": json.dumps(body, indent=2),
                           "options": {"raw": {"language": "json"}}}
    events = []
    if prerequest:
        events.append({"listen": "prerequest", "script": js(*prerequest)})
    events.append({"listen": "test", "script": js(*tests)})
    return {"name": name, "event": events, "request": request}


def new_id(var):
    return [f'pm.collectionVariables.set("{var}", pm.variables.replaceIn("{{{{$guid}}}}"));']


LINE = {"sku_id": "SKU001", "qty": 2, "unit_price": "1180.00", "line_discount_pct": 10, "tax_rate": 18}


def sale(cash="2124.00"):
    return {"cashier_id": "C01", "lines": [LINE], "tenders": [{"method": "cash", "amount": cash}]}


def sync_item():
    return {"txn_id": "{{t03_id}}", "store_id": "{{t03_store}}", "till_id": "T01", "cashier_id": "C01",
            "business_date": "2026-12-02", "grand_total": "2124.00",
            "lines": [LINE], "tenders": [{"method": "cash", "amount": "2124.00"}]}


items = [
    item("T-01 Discount and tax example (qty 2, 1180.00, 10%, tax 18)", "POST", ["api", "v1", "transactions"],
         body=sale(), key="{{t01_id}}", prerequest=new_id("t01_id"), tests=[
        'pm.test("T-01: status is 201 Created", function () { pm.response.to.have.status(201); });',
        'const body = pm.response.json();',
        'pm.test("T-01: line total / grand total is 2124.00", function () { pm.expect(body.grand_total).to.eql("2124.00"); });',
        'pm.test("T-01: tax component is 324.00", function () { pm.expect(body.tax_total).to.eql("324.00"); });',
        'pm.test("T-01: the answer carries the txn_id", function () { pm.expect(body.txn_id).to.eql(pm.collectionVariables.get("t01_id")); });']),

    item("T-02a Tender mismatch (cash 2000.00 for 2124.00)", "POST", ["api", "v1", "transactions"],
         body=sale("2000.00"), key="{{t02_id}}", prerequest=new_id("t02_id"), tests=[
        'pm.test("T-02: status is 422", function () { pm.response.to.have.status(422); });',
        'pm.test("T-02: the error says tender short", function () { pm.expect(pm.response.json().error).to.eql("tender short"); });']),

    item("T-02b Same txn_id with the right payment (proves nothing was inserted)", "POST", ["api", "v1", "transactions"],
         body=sale(), key="{{t02_id}}", tests=[
        'pm.test("T-02: 201 Created, not 200 - so T-02a stored no transaction", function () { pm.response.to.have.status(201); });']),

    item("T-03a Sync one sale (first time)", "POST", ["api", "v1", "sync"],
         body={"transactions": [sync_item()]},
         prerequest=new_id("t03_id") + ['pm.collectionVariables.set("t03_store", "S" + Date.now());'], tests=[
        'pm.test("T-03: status is 200", function () { pm.response.to.have.status(200); });',
        'const body = pm.response.json();',
        'pm.test("T-03: the sale is accepted", function () { pm.expect(body.accepted).to.include(pm.collectionVariables.get("t03_id")); });']),

    item("T-03b Sync the same txn_id again", "POST", ["api", "v1", "sync"],
         body={"transactions": [sync_item()]}, tests=[
        'pm.test("T-03: status is 200", function () { pm.response.to.have.status(200); });',
        'const body = pm.response.json();',
        'pm.test("T-03: the second post returns it in duplicates", function () { pm.expect(body.duplicates).to.include(pm.collectionVariables.get("t03_id")); });',
        'pm.test("T-03: nothing is accepted the second time", function () { pm.expect(body.accepted).to.have.lengthOf(0); });']),

    item("T-03c One row in the txn table (reconciliation sales_count)", "GET", ["api", "v1", "reconciliation"],
         query=[("store_id", "{{t03_store}}"), ("till_id", "T01"), ("date", "2026-12-02")], tests=[
        'pm.test("T-03: status is 200", function () { pm.response.to.have.status(200); });',
        'pm.test("T-03: exactly one sale is stored for this store", function () { pm.expect(pm.response.json().sales_count).to.eql(1); });']),

    item("T-04a Create a sale of qty 2", "POST", ["api", "v1", "transactions"],
         body=sale(), key="{{t04_id}}", prerequest=new_id("t04_id"), tests=[
        'pm.test("T-04: the sale is created", function () { pm.response.to.have.status(201); });']),

    item("T-04b Return qty 3 of the 2 sold", "POST", ["api", "v1", "transactions", "{{t04_id}}", "returns"],
         body={"lines": [{"line_no": 1, "qty": 3}], "refund_tender": "cash"}, tests=[
        'pm.test("T-04: status is 422", function () { pm.response.to.have.status(422); });',
        'pm.test("T-04: the error says quantity exceeds sold", function () { pm.expect(pm.response.json().error).to.eql("quantity exceeds sold"); });']),
]

collection = {
    "info": {"name": "RET-CP-02 POS API - acceptance tests T-01 to T-04",
             "description": "Run top to bottom (Collection Runner). Start the API first: python -m flask --app pos.api run --debug",
             "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
    "variable": [{"key": "baseUrl", "value": "http://127.0.0.1:5000"}],
    "item": items,
}
with open("postman/pos_acceptance_t01_t04.postman_collection.json", "w") as collection_file:
    json.dump(collection, collection_file, indent=2)
print("collection written:", len(items), "requests")