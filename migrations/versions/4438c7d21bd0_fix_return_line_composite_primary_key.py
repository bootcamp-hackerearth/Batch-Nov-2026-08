"""Fix return line composite primary key

Revision ID: 4438c7d21bd0
Revises: de7a11b28f62
Create Date: 2026-12-12 14:02:51.922116

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '4438c7d21bd0'
down_revision = 'de7a11b28f62'
branch_labels = None
depends_on = None


# def upgrade():
#     pass


# def downgrade():
#     pass
def upgrade():
    op.drop_constraint(
        "PRIMARY",
        "return_line",
        type_="primary"
    )

    op.create_primary_key(
        None,
        "return_line",
        ["return_id", "line_no"]
    )


def downgrade():
    op.drop_constraint(
        "PRIMARY",
        "return_line",
        type_="primary"
    )

    op.create_primary_key(
        None,
        "return_line",
        ["return_id"]
    )

