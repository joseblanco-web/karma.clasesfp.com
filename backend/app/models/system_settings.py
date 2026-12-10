"""Modelo SQLAlchemy. Curso actual, saldo inicial de nuevas matrículas y modalidad de clasificación.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.6, 2.7 | Anexo III | CU20, RF34, RF42, BR07, BR18, BR20, RNF16"""


from sqlalchemy import (
    CheckConstraint,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class SystemSettings(Base):
    """Modelo SQLAlchemy. Curso actual, saldo inicial de nuevas matrículas y modalidad de clasificación."""
    __tablename__ = "system_settings"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    current_academic_year: Mapped[str] = mapped_column(
        String(9),
        nullable=False,
    )

    initial_karma: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    ranking_mode: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    __table_args__ = (
        CheckConstraint(
            "id = 1",
            name="ck_system_settings_singleton",
        ),
        CheckConstraint(
            "length(current_academic_year) = 9 "
            "AND current_academic_year GLOB "
            "'[0-9][0-9][0-9][0-9]-"
            "[0-9][0-9][0-9][0-9]' "
            "AND CAST(substr(current_academic_year, 6, 4) "
            "AS INTEGER) = "
            "CAST(substr(current_academic_year, 1, 4) "
            "AS INTEGER) + 1",
            name="ck_system_settings_academic_year",
        ),
        CheckConstraint(
            "initial_karma >= 0",
            name="ck_system_settings_initial_karma",
        ),
        CheckConstraint(
            "ranking_mode IN "
            "('NOMINAL', 'PSEUDONYMIZED', 'DISABLED')",
            name="ck_system_settings_ranking_mode",
        ),
    )
