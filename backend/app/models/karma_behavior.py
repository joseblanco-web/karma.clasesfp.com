"""Modelo SQLAlchemy. Catálogo de conductas, signo de la puntuación y estado de disponibilidad.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.6, 2.7 | Anexo III | CU18, RF05, RF06, RF22, BR09"""


from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Integer,
    String,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class KarmaBehavior(Base):
    """Modelo SQLAlchemy. Catálogo de conductas, signo de la puntuación y estado de disponibilidad."""
    __tablename__ = "karma_behavior"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String(150, collation="NOCASE"),
        nullable=False,
        unique=True,
    )

    type: Mapped[str] = mapped_column(
        String(8),
        nullable=False,
    )

    points: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("1"),
    )

    transactions: Mapped[list["KarmaTransaction"]] = relationship(
        back_populates="behavior",
    )

    __table_args__ = (
        CheckConstraint(
            "length(trim(name)) > 0 AND name = trim(name)",
            name="ck_karma_behavior_name",
        ),
        CheckConstraint(
            "type IN ('POSITIVE', 'NEGATIVE')",
            name="ck_karma_behavior_type",
        ),
        CheckConstraint(
            "(type = 'POSITIVE' AND points > 0) OR "
            "(type = 'NEGATIVE' AND points < 0)",
            name="ck_karma_behavior_points",
        ),
        CheckConstraint(
            "is_active IN (0, 1)",
            name="ck_karma_behavior_active",
        ),
    )
