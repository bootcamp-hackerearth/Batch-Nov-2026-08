"""Add cancelled status to transaction status constraint."""

from alembic import op


revision = "a1b2c3d4e5f6"
down_revision = "93a9da6d3699"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_constraint(
        "ck_txn_status",
        "txn",
        type_="check"
    )

    op.create_check_constraint(
        "ck_txn_status",
        "txn",
        "status IN ('open', 'completed', 'cancelled', "
        "'voided', 'partially_returned', 'returned')"
    )


def downgrade():
    op.drop_constraint(
        "ck_txn_status",
        "txn",
        type_="check"
    )

    op.create_check_constraint(
        "ck_txn_status",
        "txn",
        "status IN ('open', 'completed', 'voided', "
        "'partially_returned', 'returned')"
    )