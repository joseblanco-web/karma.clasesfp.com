"""Modelo SQLAlchemy. Intervalos de nivel, límites inclusivos y privilegios aplicables al saldo vigente.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.6, 2.7 | Anexo III | CU19, RF12, RF13, RF14, BR12, BR13, BR14"""


from sqlalchemy import (
    CheckConstraint,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class KarmaLevel(Base):
    """Modelo SQLAlchemy. Intervalos de nivel, límites inclusivos y privilegios aplicables al saldo vigente."""
    __tablename__ = "karma_level"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String(100, collation="NOCASE"),
        nullable=False,
        unique=True,
    )

    description: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    min_points: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    max_points: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    visual_indicator: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    privileges: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    __table_args__ = (
        CheckConstraint(
            "length(trim(name)) > 0 "
            "AND name = trim(name)",
            name="ck_karma_level_name",
        ),
        CheckConstraint(
            "description IS NULL OR "
            "(length(description) BETWEEN 1 AND 500 "
            "AND description = trim(description))",
            name="ck_karma_level_description",
        ),
        CheckConstraint(
            "length(trim(visual_indicator)) > 0 "
            "AND visual_indicator = trim(visual_indicator)",
            name="ck_karma_level_indicator",
        ),
        CheckConstraint(
            "privileges IS NULL OR "
            "(length(privileges) BETWEEN 1 AND 1000 "
            "AND privileges = trim(privileges))",
            name="ck_karma_level_privileges",
        ),
        CheckConstraint(
            "min_points IS NULL OR max_points IS NULL "
            "OR min_points <= max_points",
            name="ck_karma_level_range",
        ),
    )
