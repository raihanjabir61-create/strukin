"""add transaction cost breakdown columns

Revision ID: 0002_tx_cost_breakdown
Revises: 0001_initial_schema
Create Date: 2026-12-22 14:40:00.000000
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0002_tx_cost_breakdown"
down_revision: Union[str, Sequence[str], None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "transactions",
        sa.Column("items_subtotal", sa.Numeric(12, 2), nullable=False, server_default="0.00"),
    )
    op.add_column(
        "transactions",
        sa.Column("discount_amount", sa.Numeric(12, 2), nullable=False, server_default="0.00"),
    )
    op.add_column(
        "transactions",
        sa.Column("tax_amount", sa.Numeric(12, 2), nullable=False, server_default="0.00"),
    )
    op.add_column(
        "transactions",
        sa.Column("service_charge", sa.Numeric(12, 2), nullable=False, server_default="0.00"),
    )
    op.add_column(
        "transactions",
        sa.Column("other_charges", sa.Numeric(12, 2), nullable=False, server_default="0.00"),
    )
    op.add_column(
        "transactions",
        sa.Column("rounding_amount", sa.Numeric(12, 2), nullable=False, server_default="0.00"),
    )
    op.execute("UPDATE transactions SET items_subtotal = total_amount WHERE items_subtotal = 0")


def downgrade() -> None:
    op.drop_column("transactions", "rounding_amount")
    op.drop_column("transactions", "other_charges")
    op.drop_column("transactions", "service_charge")
    op.drop_column("transactions", "tax_amount")
    op.drop_column("transactions", "discount_amount")
    op.drop_column("transactions", "items_subtotal")
