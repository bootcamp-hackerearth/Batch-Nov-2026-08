"""Create all POS tables.

Revision ID: 41c9ebc39aee
Revises:
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

revision = "41c9ebc39aee"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():

    # 1. Transaction table
    op.create_table(
        "txn",
        sa.Column("txn_id", sa.CHAR(36), primary_key=True),
        sa.Column("store_id", sa.String(50), nullable=False),
        sa.Column("till_id", sa.String(50), nullable=False),
        sa.Column("cashier_id", sa.String(50), nullable=False),
        sa.Column("business_date", sa.Date(), nullable=False),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column("subtotal", sa.Numeric(12, 2), nullable=False),
        sa.Column("discount_total", sa.Numeric(12, 2), nullable=False),
        sa.Column("tax_total", sa.Numeric(12, 2), nullable=False),
        sa.Column("grand_total", sa.Numeric(12, 2), nullable=False),
        sa.Column("offline", sa.Boolean(), nullable=False),
        sa.Column("synced_at", mysql.TIMESTAMP(), nullable=True),
        sa.CheckConstraint(
            "status IN ('open', 'completed', 'voided', "
            "'partially_returned', 'returned')",
            name="chk_txn_status",
        ),
        sa.CheckConstraint(
            "subtotal >= 0 AND discount_total >= 0 "
            "AND tax_total >= 0 AND grand_total >= 0",
            name="chk_txn_amounts",
        ),
    )

    # 2. Transaction line table
    op.create_table(
        "txn_line",
        sa.Column("txn_id", sa.CHAR(36), nullable=False),
        sa.Column("line_no", sa.Integer(), nullable=False),
        sa.Column("sku_id", sa.String(50), nullable=False),
        sa.Column("qty", sa.Integer(), nullable=False),
        sa.Column("unit_price", sa.Numeric(10, 2), nullable=False),
        sa.Column("line_discount_pct", sa.Numeric(5, 2), nullable=False),
        sa.Column("tax_rate", sa.Integer(), nullable=False),
        sa.Column("line_total", sa.Numeric(12, 2), nullable=False),
        sa.ForeignKeyConstraint(["txn_id"], ["txn.txn_id"]),
        sa.PrimaryKeyConstraint("txn_id", "line_no"),
        sa.CheckConstraint("line_no >= 1", name="chk_txn_line_no"),
        sa.CheckConstraint("qty >= 1", name="chk_txn_line_qty"),
        sa.CheckConstraint(
            "line_discount_pct >= 0 AND line_discount_pct <= 100",
            name="chk_txn_line_discount",
        ),
        sa.CheckConstraint(
            "tax_rate IN (5, 12, 18, 28)",
            name="chk_txn_line_tax",
        ),
        sa.CheckConstraint(
            "unit_price >= 0 AND line_total >= 0",
            name="chk_txn_line_amounts",
        ),
    )

    # 3. Tender table
    op.create_table(
        "tender",
        sa.Column("txn_id", sa.CHAR(36), nullable=False),
        sa.Column("seq", sa.Integer(), nullable=False),
        sa.Column("method", sa.String(20), nullable=False),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("reference", sa.String(255), nullable=True),
        sa.ForeignKeyConstraint(["txn_id"], ["txn.txn_id"]),
        sa.PrimaryKeyConstraint("txn_id", "seq"),
        sa.CheckConstraint("seq >= 1", name="chk_tender_seq"),
        sa.CheckConstraint(
            "method IN ('cash', 'card', 'upi', 'gift_card')",
            name="chk_tender_method",
        ),
        sa.CheckConstraint("amount > 0", name="chk_tender_amount"),
    )

    # 4. Approval log table
    op.create_table(
        "approval_log",
        sa.Column("id", sa.CHAR(36), nullable=False),
        sa.Column("txn_id", sa.CHAR(36), nullable=True),
        sa.Column("return_id", sa.CHAR(36), nullable=True),
        sa.Column("action", sa.String(50), nullable=False),
        sa.Column("manager_id", sa.String(50), nullable=False),
        sa.Column("reason_code", sa.String(100), nullable=False),
        sa.Column("created_at", mysql.TIMESTAMP(), nullable=False),
        sa.ForeignKeyConstraint(["txn_id"], ["txn.txn_id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint(
            "action IN ('discount_override', 'return_no_receipt', 'void')",
            name="chk_approval_log_action",
        ),
    )

    # 5. Return line table
    op.create_table(
        "return_line",
        sa.Column("return_id", sa.CHAR(36), nullable=False),
        sa.Column("original_txn_id", sa.CHAR(36), nullable=False),
        sa.Column("line_no", sa.Integer(), nullable=False),
        sa.Column("qty_returned", sa.Integer(), nullable=False),
        sa.Column("refund_amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("created_at", mysql.TIMESTAMP(), nullable=False),
        sa.ForeignKeyConstraint(["original_txn_id"], ["txn.txn_id"]),
        sa.PrimaryKeyConstraint("return_id", "line_no"),
        sa.CheckConstraint(
            "qty_returned >= 1",
            name="chk_return_line_qty",
        ),
    )

    # 6. No-receipt return table
    op.create_table(
        "no_receipt_return",
        sa.Column("return_id", sa.CHAR(36), nullable=False),
        sa.Column("line_no", sa.Integer(), nullable=False),
        sa.Column("mobile", sa.String(10), nullable=False),
        sa.Column("sku_id", sa.String(50), nullable=False),
        sa.Column("qty_returned", sa.Integer(), nullable=False),
        sa.Column("refund_amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("store_id", sa.String(50), nullable=True),
        sa.Column("till_id", sa.String(50), nullable=True),
        sa.Column("business_date", sa.Date(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.func.current_timestamp(),
        ),
        sa.PrimaryKeyConstraint("return_id", "line_no"),
        sa.CheckConstraint("qty_returned >= 1", name="ck_no_receipt_qty"),
        sa.CheckConstraint(
            "refund_amount >= 0",
            name="ck_no_receipt_refund",
        ),
    )

    op.create_index(
        "ix_no_receipt_return_mobile",
        "no_receipt_return",
        ["mobile"],
    )


def downgrade():

    op.drop_index(
        "ix_no_receipt_return_mobile",
        table_name="no_receipt_return",
    )

    op.drop_table("no_receipt_return")
    op.drop_table("return_line")
    op.drop_table("approval_log")
    op.drop_table("tender")
    op.drop_table("txn_line")
    op.drop_table("txn")
