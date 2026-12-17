import pytest
from datetime import date , datetime , timedelta, timezone
from pos.central import create_app
from pos.central.models import db, TenderModel, TxnModel
from pos.config import Config

from pos.domain.exceptions import OfflineLimitError
from pos.till.offline_queue import OfflineQueue



@pytest.fixture
def client():
    #using sqlite 

    Config.DATABASE_URL='sqlite:///:memory:'
    app=create_app()
    app.config["TESTING"]=True
    with app.app_context():
        db.create_all()
    with app.test_client() as c:
        yield c
    with app.app_context():
        db.drop_all()
        db.session.remove()


def test_t01_discount_and_tax(client):
    res=client.post("/api/v1/transactions", json={
        "txn_id":"t01",
        "lines":[
            {"sku_id":"01", "qty":2, "unit_price":100, "line_discount_pct": 10, "tax_rate":18,},
        {"sku_id":"02", "qty":3, "unit_price":50, "line_discount_pct": 10, "tax_rate":18,},],
        "tenders": [{"method":"cash","amount":315}],
        })
    data=res.get_json()
    assert res.status_code==201, "Failed to create transaction"
    assert data["txn_id"]=="t01"
    assert data["grand_total"]==315.00
    assert data["tax_total"]==48.05

def test_t02_tender_validation(client):
    res=client.post("/api/v1/transactions", json={
        "txn_id":"t02",
        "lines":[
            {"sku_id":"01", "qty":2, "unit_price":100, "line_discount_pct": 10, "tax_rate":18,},
        {"sku_id":"02", "qty":3, "unit_price":50, "line_discount_pct": 10, "tax_rate":18,},],
        "tenders": [{"method":"cash","amount":222}],

    })
    data=res.get_json()
    assert res.status_code==422
    assert "tender short" in res.get_json()["error"]


def test_t03_duplicate_sync(client):
    bill={
        "txn_id": "t03",
        "lines":[ {"sku_id":"01", "qty":2, "unit_price":100, "line_discount_pct": 10, "tax_rate":18,},
        {"sku_id":"02", "qty":3, "unit_price":50, "line_discount_pct": 10, "tax_rate":18,}],
        "tenders": [{"method": "cash", "amount": 315}]
    }

    res=client.post("/api/v1/sync", json={"transactions":[bill,bill]})

    data=res.get_json()
    assert res.status_code==200
    assert data["accepted"]==["t03"]
    assert data["duplicates"]==["t03"]
    assert data["rejected"]==[]



def test_t04_return_qty_limit(client):
    sale=client.post("/api/v1/transactions", json={
        "txn_id":"t02",
        "lines":[
            {"sku_id":"01", "qty":2, "unit_price":100, "line_discount_pct": 10, "tax_rate":18,},
        {"sku_id":"02", "qty":3, "unit_price":50, "line_discount_pct": 10, "tax_rate":18,},],
        "tenders": [{"method":"cash","amount":315}],

    })

    assert sale.status_code==201

    #bought 2 , trying to return 3
    res=client.post("/api/v1/transactions/t02/returns", json={
        "lines":[{"line_no":2, "qty":4}]
    })
    data=res.get_json()
    assert res.status_code==422
    assert "remaining" in res.get_json()["error"]


def test_t05_no_receipt_limit(client):
    # 1500 without pin -> 403
    r=client.post("/api/v1/returns/no-receipt", json={"mobile":"9876543210","refund_amount":1500})
    assert r.status_code==403

    # with manager pin -> 201
    r=client.post("/api/v1/returns/no-receipt", json={"mobile":"9876543210","refund_amount":1500,"manager_id":"M01","manager_pin":"1234"})
    assert r.status_code==201

    # 1500 + 600 = 2100 -> past 2000 daily limit
    r=client.post("/api/v1/returns/no-receipt", json={"mobile":"9876543210","refund_amount":600,"manager_id":"M01","manager_pin":"1234"})
    assert r.status_code==403


def test_t06_offline_limit(tmp_path):
    q=OfflineQueue(str(tmp_path/"q.json"))
    start=datetime(2026,12,1,8,0,tzinfo=timezone.utc)
    late=start+timedelta(hours=4, minutes=1)
    q.enqueue("o1", {"txn_id":"o1"}, ["cash"], now=start)

    # after 4h 1m card blocked, cash still works
    with pytest.raises(OfflineLimitError):
        q.enqueue("o2", {"txn_id":"o2"}, ["card"], now=late)
    q.enqueue("o3", {"txn_id":"o3"}, ["cash"], now=late)
    assert len(q.get_batch())==2


def test_t07_reconciliation_difference(client):
    client.post("/api/v1/transactions", json={
        "txn_id":"r1",
        "lines":[{"sku_id":"01","qty":10,"unit_price":1000,"tax_rate":18}],
        "tenders":[{"method":"cash","amount":10000}],
    })
    # make tenders 9950 -> 50 short
    with client.application.app_context():
        TenderModel.query.filter_by(txn_id="r1").first().amount=9950
        db.session.commit()

    res=client.get("/api/v1/reconciliation?store_id=S001&till_id=T01&date="+str(date.today()))
    data=res.get_json()
    assert res.status_code==200
    assert data["difference"]==50.0
    assert len(data["exceptions"])==1


def test_t08_void_rule(client):
    client.post("/api/v1/transactions", json={
        "txn_id":"v1",
        "lines":[{"sku_id":"01","qty":1,"unit_price":100,"tax_rate":18}],
        "tenders":[{"method":"cash","amount":100}],
    })
    # move bill to yesterday -> cant void
    with client.application.app_context():
        db.session.get(TxnModel, "v1").business_date=date.today()-timedelta(days=1)
        db.session.commit()
    res=client.post("/api/v1/transactions/v1/void", json={"manager_id":"M01","manager_pin":"1234","reason_code":"mistake"})
    assert res.status_code==422

    # same day bill can be voided
    client.post("/api/v1/transactions", json={
        "txn_id":"v2",
        "lines":[{"sku_id":"01","qty":1,"unit_price":100,"tax_rate":18}],
        "tenders":[{"method":"cash","amount":100}],
    })
    res=client.post("/api/v1/transactions/v2/void", json={"manager_id":"M01","manager_pin":"1234","reason_code":"mistake"})
    assert res.status_code==200

def test_t09_get_list(client):
    client.post("/api/v1/transactions", json={
        "txn_id":"g1",
        "lines":[{"sku_id":"01","qty":1,"unit_price":100,"tax_rate":18}],
        "tenders":[{"method":"cash","amount":100}],
    })
    assert client.get("/api/v1/transactions/g1").status_code==200
    r=client.get("/api/v1/transactions?store_id=S001")
    assert r.status_code==200
    assert r.get_json()["count"]==1
