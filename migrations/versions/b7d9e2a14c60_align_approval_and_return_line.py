"""Align approval_log and return_line schemas with TDD.

Revision ID: b7d9e2a14c60
Revises: 46643836c95c
"""

from alembic import op
import sqlalchemy as sa


revision = "b7d9e2a14c60"
down_revision = "46643836c95c"
branch_labels = None
depends_on = None


def upgrade():

    # Convert existing UUID strings to the 32-character UUID format.
    # This preserves the same UUID values.
    op.execute(
        "UPDATE approval_log "
        "SET id = replace(id, '-', '')"
    )

    op.execute(
        "UPDATE return_line "
        "SET return_id = replace(return_id, '-', '')"
    )

    # Correct approval_log column types.
    with op.batch_alter_table(
        "approval_log",
        recreate="always"
    ) as batch_op:

        batch_op.alter_column(
            "id",
            existing_type=sa.String(length=50),
            type_=sa.Uuid(as_uuid=False),
            existing_nullable=False,
        )

        batch_op.alter_column(
            "action",
            existing_type=sa.String(length=50),
            type_=sa.Text(),
            existing_nullable=False,
        )

        batch_op.alter_column(
            "manager_id",
            existing_type=sa.String(length=50),
            type_=sa.Text(),
            existing_nullable=False,
        )

        batch_op.alter_column(
            "reason_code",
            existing_type=sa.String(length=50),
            type_=sa.Text(),
            existing_nullable=False,
        )

        batch_op.alter_column(
            "created_at",
            existing_type=sa.DateTime(),
            type_=sa.TIMESTAMP(),
            existing_nullable=False,
        )

    # Correct return_line primary key and column types.
    with op.batch_alter_table(
        "return_line",
        recreate="always",
        naming_convention={
            "pk": "pk_%(table_name)s"
        },
    ) as batch_op:

        # Remove the old refund_amount >= 0 constraint.
        batch_op.drop_constraint(
            "ck_return_line_refund",
            type_="check",
        )

        # Remove line_no from the old composite primary key.
        batch_op.drop_constraint(
            "pk_return_line",
            type_="primary",
        )

        batch_op.alter_column(
            "return_id",
            existing_type=sa.String(length=50),
            type_=sa.Uuid(as_uuid=False),
            existing_nullable=False,
        )

        batch_op.alter_column(
            "refund_amount",
            existing_type=sa.Integer(),
            type_=sa.Numeric(precision=12, scale=2),
            existing_nullable=False,
        )

        batch_op.alter_column(
            "created_at",
            existing_type=sa.DateTime(),
            type_=sa.TIMESTAMP(),
            existing_nullable=False,
        )

        # TDD specifies return_id as the only primary key.
        batch_op.create_primary_key(
            "pk_return_line",
            ["return_id"],
        )


def downgrade():

    # Restore the original return_line structure.
    with op.batch_alter_table(
        "return_line",
        recreate="always",
        naming_convention={
            "pk": "pk_%(table_name)s"
        },
    ) as batch_op:

        batch_op.drop_constraint(
            "pk_return_line",
            type_="primary",
        )

        batch_op.alter_column(
            "return_id",
            existing_type=sa.Uuid(as_uuid=False),
            type_=sa.String(length=50),
            existing_nullable=False,
        )

        batch_op.alter_column(
            "refund_amount",
            existing_type=sa.Numeric(precision=12, scale=2),
            type_=sa.Integer(),
            existing_nullable=False,
        )

        batch_op.alter_column(
            "created_at",
            existing_type=sa.TIMESTAMP(),
            type_=sa.DateTime(),
            existing_nullable=False,
        )

        batch_op.create_primary_key(
            "pk_return_line",
            ["return_id", "line_no"],
        )

        batch_op.create_check_constraint(
            "ck_return_line_refund",
            "refund_amount >= 0",
        )

    # Restore the original approval_log column types.
    with op.batch_alter_table(
        "approval_log",
        recreate="always",
    ) as batch_op:

        batch_op.alter_column(
            "id",
            existing_type=sa.Uuid(as_uuid=False),
            type_=sa.String(length=50),
            existing_nullable=False,
        )

        batch_op.alter_column(
            "action",
            existing_type=sa.Text(),
            type_=sa.String(length=50),
            existing_nullable=False,
        )

        batch_op.alter_column(
            "manager_id",
            existing_type=sa.Text(),
            type_=sa.String(length=50),
            existing_nullable=False,
        )

        batch_op.alter_column(
            "reason_code",
            existing_type=sa.Text(),
            type_=sa.String(length=50),
            existing_nullable=False,
        )

        batch_op.alter_column(
            "created_at",
            existing_type=sa.TIMESTAMP(),
            type_=sa.DateTime(),
            existing_nullable=False,
        )

    # Restore hyphenated UUID formatting.
    op.execute("""
        UPDATE approval_log
        SET id =
            substr(id, 1, 8) || '-' ||
            substr(id, 9, 4) || '-' ||
            substr(id, 13, 4) || '-' ||
            substr(id, 17, 4) || '-' ||
            substr(id, 21, 12)
    """)

    op.execute("""
        UPDATE return_line
        SET return_id =
            substr(return_id, 1, 8) || '-' ||
            substr(return_id, 9, 4) || '-' ||
            substr(return_id, 13, 4) || '-' ||
            substr(return_id, 17, 4) || '-' ||
            substr(return_id, 21, 12)
    """)
