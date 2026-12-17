"""create the 5 pos tables

Revision ID: 1aeea8395850
Revises:
Create Date: 2026-12-17 23:35:00.462299

flask db upgrade   -> runs upgrade()  and creates the tables
flask db downgrade -> runs downgrade() and drops them again
"""
from alembic import op
import sqlalchemy as sa


revision = "1aeea8395850"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # 1 bill, then the rows that belong to it
    op.create_table(
        "txn",
        sa.Column("txn_id", sa.String(length=36), nullable=False),
        sa.Column("store_id", sa.String(length=20), nullable=False),
        sa.Column("till_id", sa.String(length=20), nullable=False),
        sa.Column("cashier_id", sa.String(length=30), nullable=False),
        sa.Column("business_date", sa.Date(), nullable=False),
        sa.Column("status", sa.String(length=25), nullable=False),
        sa.Column("subtotal", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("discount_total", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("tax_total", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("grand_total", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("offline", sa.Boolean(), nullable=False),
        sa.Column("synced_at", sa.DateTime(), nullable=True),
        sa.CheckConstraint(
            "status in ('open','completed','voided','returned','partially_returned')",
            name="check_txn_status",
        ),
        sa.PrimaryKeyConstraint("txn_id"),
    )

    # items on the bill
    op.create_table(
        "txn_line",
        sa.Column("txn_id", sa.String(length=36), nullable=False),
        sa.Column("line_no", sa.Integer(), nullable=False),
        sa.Column("sku_id", sa.String(length=30), nullable=False),
        sa.Column("qty", sa.Integer(), nullable=False),
        sa.Column("unit_price", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("line_discount_pct", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("tax_rate", sa.Integer(), nullable=False),
        sa.Column("line_total", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.CheckConstraint("qty>=1", name="check_line_qty"),
        sa.CheckConstraint(
            "line_discount_pct>=0 AND line_discount_pct<=100",
            name="check_line_discount",
        ),
        sa.CheckConstraint("tax_rate in (5,12,18,28)", name="check_tax_rate"),
        sa.ForeignKeyConstraint(["txn_id"], ["txn.txn_id"]),
        sa.PrimaryKeyConstraint("txn_id", "line_no"),
    )

    # how the bill was paid (cash / card / upi / gift card)
    op.create_table(
        "tender",
        sa.Column("txn_id", sa.String(length=36), nullable=False),
        sa.Column("seq", sa.Integer(), nullable=False),
        sa.Column("method", sa.String(length=20), nullable=False),
        sa.Column("amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("reference", sa.String(length=64), nullable=True),
        sa.CheckConstraint(
            "method in ('cash','card','upi','gift_card')",
            name="check_tender_method",
        ),
        sa.ForeignKeyConstraint(["txn_id"], ["txn.txn_id"]),
        sa.PrimaryKeyConstraint("txn_id", "seq"),
    )

    # returned items, with receipt or without
    op.create_table(
        "return_line",
        sa.Column("return_id", sa.String(length=36), nullable=False),
        sa.Column("original_txn_id", sa.String(length=36), nullable=True),
        sa.Column("line_no", sa.Integer(), nullable=False),
        sa.Column("qty_returned", sa.Integer(), nullable=False),
        sa.Column("refund_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("mobile", sa.String(length=20), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint("qty_returned>=1", name="check_return_qty"),
        sa.CheckConstraint("refund_amount>=0", name="check_refund_amount"),
        sa.ForeignKeyConstraint(["original_txn_id"], ["txn.txn_id"]),
        sa.PrimaryKeyConstraint("return_id"),
    )

    # manager approvals (discount pin, no receipt return, void)
    op.create_table(
        "approval_log",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("txn_id", sa.String(length=36), nullable=False),
        sa.Column("action", sa.String(length=30), nullable=False),
        sa.Column("manager_id", sa.String(length=30), nullable=False),
        sa.Column("reason_code", sa.String(length=50), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint(
            "action in ('discount_override','return_no_receipt','void')",
            name="check_ap",
        ),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade():
    # reverse order, child tables first
    op.drop_table("approval_log")
    op.drop_table("return_line")
    op.drop_table("tender")
    op.drop_table("txn_line")
    op.drop_table("txn")
