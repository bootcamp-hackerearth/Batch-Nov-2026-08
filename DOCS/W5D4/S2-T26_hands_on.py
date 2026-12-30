
# DOCS/W5D4/S2-T26_pos_api.py

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

db=SQLAlchemy()


# 1. Transaction table
class Transaction(db.Model):
    __tablename__="txn"

    txn_id=db.Column(db.Integer, primary_key=True)
    store_id=db.Column(db.String(20))
    till_id=db.Column(db.String(20))
    total_amount=db.Column(db.Float)
    status=db.Column(db.String(20))

    lines=db.relationship(
        "TxnLine", back_populates="transaction",
        cascade="all, delete-orphan"
    )

    tenders=db.relationship(
        "Tender", back_populates="transaction",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "txn_id": self.txn_id,
            "store_id": self.store_id,
            "till_id": self.till_id,
            "total_amount": self.total_amount,
            "status": self.status
        }


# 2. Product table
class Product(db.Model):
    __tablename__="product"

    id=db.Column(db.Integer, primary_key=True)
    name=db.Column(db.String(100))
    price=db.Column(db.Float)

    lines=db.relationship("TxnLine", back_populates="product")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price
        }


# 3. Transaction line table
class TxnLine(db.Model):
    __tablename__="txn_line"

    line_id=db.Column(db.Integer, primary_key=True)
    txn_id=db.Column(db.Integer, db.ForeignKey("txn.txn_id"))
    product_id=db.Column(db.Integer, db.ForeignKey("product.id"))
    quantity=db.Column(db.Integer)
    line_total=db.Column(db.Float)

    transaction=db.relationship(
        "Transaction", back_populates="lines"
    )

    product=db.relationship(
        "Product", back_populates="lines"
    )

    def to_dict(self):
        return {
            "line_id": self.line_id,
            "txn_id": self.txn_id,
            "product_id": self.product_id,
            "quantity": self.quantity,
            "line_total": self.line_total
        }


# 4. Tender table
class Tender(db.Model):
    __tablename__="tender"

    tender_id=db.Column(db.Integer, primary_key=True)
    txn_id=db.Column(db.Integer, db.ForeignKey("txn.txn_id"))
    payment_method=db.Column(db.String(20))
    amount=db.Column(db.Float)

    transaction=db.relationship(
        "Transaction", back_populates="tenders"
    )

    def to_dict(self):
        return {
            "tender_id": self.tender_id,
            "txn_id": self.txn_id,
            "payment_method": self.payment_method,
            "amount": self.amount
        }


# Create Flask application
app=Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"]="sqlite:///:memory:"

db.init_app(app)


# CREATE AND READ TRANSACTIONS
@app.route("/transactions", methods=["GET", "POST"])
def transactions():

    if request.method == "POST":
        data=request.get_json()

        txn=Transaction(
            store_id=data["store_id"],
            till_id=data["till_id"],
            total_amount=data["total_amount"],
            status=data["status"]
        )

        db.session.add(txn)
        db.session.commit()

        return jsonify(txn.to_dict()), 201

    all_txns=Transaction.query.all()

    return jsonify([t.to_dict() for t in all_txns]), 200


# CREATE AND READ PRODUCTS
@app.route("/products", methods=["GET", "POST"])
def products():

    if request.method == "POST":
        data=request.get_json()

        product=Product(
            name=data["name"],
            price=data["price"]
        )

        db.session.add(product)
        db.session.commit()

        return jsonify(product.to_dict()), 201

    all_products=Product.query.all()

    return jsonify([p.to_dict() for p in all_products]), 200


# CREATE AND READ TRANSACTION LINES
@app.route("/txn-lines", methods=["GET", "POST"])
def txn_lines():

    if request.method == "POST":
        data=request.get_json()

        line=TxnLine(
            txn_id=data["txn_id"],
            product_id=data["product_id"],
            quantity=data["quantity"],
            line_total=data["line_total"]
        )

        db.session.add(line)
        db.session.commit()

        return jsonify(line.to_dict()), 201

    all_lines=TxnLine.query.all()

    return jsonify([l.to_dict() for l in all_lines]), 200


# CREATE AND READ PAYMENTS
@app.route("/tenders", methods=["GET", "POST"])
def tenders():

    if request.method == "POST":
        data=request.get_json()

        payment=Tender(
            txn_id=data["txn_id"],
            payment_method=data["payment_method"],
            amount=data["amount"]
        )

        db.session.add(payment)
        db.session.commit()

        return jsonify(payment.to_dict()), 201

    all_payments=Tender.query.all()

    return jsonify([p.to_dict() for p in all_payments]), 200


# UPDATE OR DELETE A PRODUCT
@app.route("/products/<int:product_id>", methods=["PATCH", "DELETE"])
def one_product(product_id):

    product=db.session.get(Product, product_id)

    if not product:
        return jsonify({"error": "Product not found"}), 404

    if request.method == "DELETE":
        db.session.delete(product)
        db.session.commit()

        return jsonify({"deleted": product_id}), 200

    data=request.get_json()

    if "price" in data:
        product.price=data["price"]

    if "name" in data:
        product.name=data["name"]

    db.session.commit()

    return jsonify(product.to_dict()), 200


# Run and test the application
with app.app_context():

    db.create_all()

    client=app.test_client()

    # Add a product
    print("Add product:",
          client.post("/products", json={
              "name": "Mouse",
              "price": 500
          }).get_json())

    # Add a transaction
    print("Add transaction:",
          client.post("/transactions", json={
              "store_id": "STORE01",
              "till_id": "TILL01",
              "total_amount": 500,
              "status": "completed"
          }).get_json())

    # Add transaction line
    print("Add transaction line:",
          client.post("/txn-lines", json={
              "txn_id": 1,
              "product_id": 1,
              "quantity": 1,
              "line_total": 500
          }).get_json())

    # Add payment
    print("Add payment:",
          client.post("/tenders", json={
              "txn_id": 1,
              "payment_method": "UPI",
              "amount": 500
          }).get_json())

    # Read all products
    print("All products:",
          client.get("/products").get_json())

    # Read all transactions
    print("All transactions:",
          client.get("/transactions").get_json())

    # Update product price
    print("Update product:",
          client.patch("/products/1", json={
              "price": 550
          }).get_json())

    # Delete transaction
    # Its transaction lines and tenders are deleted too
    txn=db.session.get(Transaction, 1)
    db.session.delete(txn)
    db.session.commit()

    print("Transactions left:", Transaction.query.count())
