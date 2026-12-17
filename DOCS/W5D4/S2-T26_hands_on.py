from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import joinedload
from datetime import date

db=SQLAlchemy()

class Transaction(db.Model):

    __tablename__='txn'
    txn_id=db.Column(db.Integer, primary_key=True)
    store_id=db.Column(db.String(20), nullable=False)
    till_id=db.Column(db.String(20), nullable=False)
    txn_date=db.Column(db.Date, nullable=False)
    total_amount=db.Column(db.Numeric(10, 2), nullable=False)
    status=db.Column(db.String(20), nullable=False)

    #one transaction can ahave many product lines or txnlines ele

    lines=db.relationship("TxnLine", back_populates="transaction", cascade="all, delete-orphan")

    #also one transaction can have multiple payement tenders
    tenders=db.relationship("Tender", back_populates="transaction", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "txn_id": self.txn_id,
            "store_id": self.store_id,
            "till_id": self.till_id,
            "txn_date": str(self.txn_date),
            "total_amount":float(self.total_amount),
            "status": self.status
        }


class Product(db.Model):

    __tablename__='product'
    id=db.Column(db.Integer, primary_key=True)
    name=db.Column(db.String(100), nullable=False)
    price=db.Column(db.Numeric(10, 2), nullable=False)
    #one product can appear in mnay transaction lines
    lines=db.relationship("TxnLine", back_populates="product")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "price":self.price
        }



class TxnLine(db.Model):
    __tablename__="txnline"
    line_id=db.Column(db.Integer, primary_key=True)
    txn_id=db.Column(db.Integer,db.ForeignKey("txn.txn_id"),nullable=False)
    product_id=db.Column(db.Integer,db.ForeignKey("product.id"),nullable=False)
    quantity=db.Column(db.Integer, nullable=False)
    line_total=db.Column(db.Numeric(10, 2), nullable=False)

    transaction=db.relationship("Transaction", back_populates="lines")
    product=db.relationship("Product", back_populates="lines")

    def to_dict(self):
        return {
            "line_id":self.line_id,
            "txn_id": self.txn_id,
            "product_id":self.product_id,
            "quantity": self.quantity,
            "line_total": float(self.line_total)

        }
class Tender(db.Model):
    __tablename__="tender"

    tender_id=db.Column(db.Integer, primary_key=True)
    txn_id=db.Column(db.Integer, db.ForeignKey("txn.txn_id"),nullable=False)
    payment_method=db.Column(db.String(20), nullable=False)
    amount=db.Column(db.Numeric(10, 2), nullable=False)

    transaction=db.relationship("Transaction",back_populates="tenders" )

    def to_dict(self):
        return {
            "tender_id": self.tender_id,
            "txn_id": self.txn_id,
            "payment_method": self.payment_method,
            "amount": float(self.amount)
        }





#flask application doing


app=Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"]="sqlite:///:memory:"
db.init_app(app)


with app.app_context():
    db.create_all()


    #create ; add trsanaction, products , trasnaction lines  and payment 
    mouse=Product(name="Mouse", price=500.00)
    keyboard=Product(name="keyboard", price=1000.00)

    txn=Transaction(store_id="store01",till_id="till01", txn_date=date(2026,12,15), total_amount=1500.00, status="completed")

    txn.lines.extend([TxnLine(product=mouse, quantity=1, line_total=500.00),TxnLine(product=keyboard, quantity=2, line_total=1000.00)])

    txn.tenders.append(Tender(payment_method="UPI", amount=1500.00))


    db.session.add(txn)
    db.session.commit()

    print("txn created ")

    transaction=db.session.get(Transaction, txn.txn_id)
    print("Transaction Details: ", transaction.to_dict())
    mouse.price = 550.00
    db.session.commit()

    updated_mouse=db.session.get(Product, mouse.id)
    print("updated product: ", updated_mouse.to_dict())

    # JOINEDLOAD: Fetch transactions with lines and payments

    transactions = db.session.execute(
        db.select(Transaction).options(
            joinedload(Transaction.lines).joinedload(TxnLine.product),
            joinedload(Transaction.tenders)
        )
    ).unique().scalars().all()

    for t in transactions:
        print("Store:", t.store_id)

        for line in t.lines:
            print(
                "Product:", line.product.name,
                "Quantity:", line.quantity
            )

        for payment in t.tenders:
            print(
                "Payment method:", payment.payment_method,
                "Amount:", payment.amount
            )


    # DELETE: Remove a transaction and its related records

    db.session.delete(transaction)
    db.session.commit()

    print("Transactions left:", db.session.query(Transaction).count())
    print("Transaction lines left:", db.session.query(TxnLine).count())
    print("Payments left:", db.session.query(Tender).count())

