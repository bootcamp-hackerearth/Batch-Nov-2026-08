"""add notes column to txn

Revision ID: 5f31e4fe68ac
Revises: 1aeea8395850
Create Date: 2026-12-18 06:50:48.545639

small demo of a schema change: one new column, then upgrade again.
"""
from alembic import op
import sqlalchemy as sa


revision = "5f31e4fe68ac"
down_revision = "1aeea8395850"
branch_labels = None
depends_on = None


def upgrade():
    # old bills keep working, notes is nullable
    op.add_column("txn", sa.Column("notes", sa.String(length=200), nullable=True))


def downgrade():
    op.drop_column("txn", "notes")
