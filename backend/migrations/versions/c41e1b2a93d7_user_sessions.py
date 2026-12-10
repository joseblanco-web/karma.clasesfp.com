"""Creación de la tabla de sesiones individuales revocables.

Sesiones individuales revocables.

ID de revisión: c41e1b2a93d7
Revisa: 0ad20e0575ab

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.6, 2.7 | Anexo III | CU02, RF35, RNF04"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c41e1b2a93d7"
down_revision: Union[str, Sequence[str], None] = "0ad20e0575ab"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Aplica la revisión de Alembic de este módulo."""
    op.create_table(
        "user_session",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.Integer(), nullable=False),
        sa.Column("expires_at", sa.Integer(), nullable=False),
        sa.Column("revoked_at", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["user.id"], ondelete="RESTRICT"),
        sa.UniqueConstraint("token_hash", name="uq_user_session_token_hash"),
        sa.CheckConstraint(
            "length(token_hash) = 64 AND token_hash NOT GLOB '*[^0-9a-f]*'",
            name="ck_user_session_token_hash",
        ),
        sa.CheckConstraint(
            "created_at >= 0 AND expires_at > created_at",
            name="ck_user_session_dates",
        ),
        sa.CheckConstraint(
            "revoked_at IS NULL OR revoked_at >= created_at",
            name="ck_user_session_revoked_at",
        ),
    )
    op.create_index("ix_user_session_user_id", "user_session", ["user_id"])
    op.create_index("ix_user_session_expires_at", "user_session", ["expires_at"])


def downgrade() -> None:
    # Advertencia: revertir la migración elimina los datos de revocación de sesiones individuales.
    """Revierte la revisión de Alembic de este módulo."""
    op.drop_index("ix_user_session_expires_at", table_name="user_session")
    op.drop_index("ix_user_session_user_id", table_name="user_session")
    op.drop_table("user_session")
