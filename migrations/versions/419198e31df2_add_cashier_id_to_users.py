
"""Add cashier ID to users

Revision ID: 419198e31df2
Revises: 2b4c157f491e
"""

from alembic import op
import sqlalchemy as sa


revision = '419198e31df2'
down_revision = '2b4c157f491e'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('user', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('cashier_id', sa.String(length=50), nullable=True)
        )
        batch_op.create_unique_constraint(
            'uq_user_cashier_id',
            ['cashier_id']
        )


def downgrade():
    with op.batch_alter_table('user', schema=None) as batch_op:
        batch_op.drop_constraint(
            'uq_user_cashier_id',
            type_='unique'
        )
        batch_op.drop_column('cashier_id')
