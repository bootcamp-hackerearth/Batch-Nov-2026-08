
"""add reconciliation fields to no receipt return

Revision ID: 93a9da6d3699
Revises: 3b7834797d35
Create Date: 2026-12-12 20:22:42.333525

"""
from alembic import op
import sqlalchemy as sa


revision = '93a9da6d3699'
down_revision = '3b7834797d35'
branch_labels = None
depends_on = None


def upgrade():

    with op.batch_alter_table('no_receipt_return') as batch_op:
        batch_op.add_column(
            sa.Column('store_id', sa.String(length=50), nullable=True)
        )
        batch_op.add_column(
            sa.Column('till_id', sa.String(length=50), nullable=True)
        )
        batch_op.add_column(
            sa.Column('business_date', sa.Date(), nullable=True)
        )

    # Backfill business_date using the existing created_at value.
    op.execute(
        """
        UPDATE no_receipt_return
        SET business_date = DATE(created_at)
        WHERE business_date IS NULL
        """
    )

    with op.batch_alter_table('no_receipt_return') as batch_op:
        batch_op.alter_column(
            'business_date',
            existing_type=sa.Date(),
            nullable=False
        )


def downgrade():

    with op.batch_alter_table('no_receipt_return') as batch_op:
        batch_op.drop_column('business_date')
        batch_op.drop_column('till_id')
        batch_op.drop_column('store_id')
