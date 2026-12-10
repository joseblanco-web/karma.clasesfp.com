"""Incorporación del estado operativo a los grupos escolares.

Añade un estado de activación reversible para los grupos.

ID de revisión: 8a9b2c3d4e5f
Revisa: c41e1b2a93d7

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.6, 2.7 | Anexo III | CU15, RF04"""
from alembic import op
import sqlalchemy as sa

revision = "8a9b2c3d4e5f"
down_revision = "c41e1b2a93d7"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Aplica la revisión de Alembic de este módulo."""
    op.add_column("group", sa.Column(
        "is_active", sa.Boolean(), nullable=False, server_default=sa.text("1")
    ))


def downgrade() -> None:
    """Revierte la revisión de Alembic de este módulo."""
    with op.batch_alter_table("group") as batch:
        batch.drop_column("is_active")
