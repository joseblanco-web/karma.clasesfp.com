"""Modelo SQLAlchemy. Registro y anulación de movimientos con autoría, fechas y puntuación histórica.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.6, 2.7 | Anexo IV | Anexo III | CU05, CU06, RF07, RF08, RF09, RF18, RF19, RF20, BR09, BR10, BR11"""


from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Integer,
    String,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Index

from app.db.base import Base


class KarmaTransaction(Base):
    """Modelo SQLAlchemy. Registro y anulación de movimientos con autoría, fechas y puntuación histórica."""
    __tablename__ = "karma_transaction"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    enrollment_id: Mapped[int] = mapped_column(
        ForeignKey("enrollment.id", ondelete="RESTRICT"),
        nullable=False,
    )

    behavior_id: Mapped[int] = mapped_column(
        ForeignKey("karma_behavior.id", ondelete="RESTRICT"),
        nullable=False,
    )

    registered_by_user_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="RESTRICT"),
        nullable=False,
    )

    behavior_name_applied: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    points_applied: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    occurred_at: Mapped[str] = mapped_column(
        String(27),
        nullable=False,
    )

    created_at: Mapped[str] = mapped_column(
        String(27),
        nullable=False,
    )

    observation: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    is_cancelled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("0"),
    )

    cancelled_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("user.id", ondelete="RESTRICT"),
        nullable=True,
    )

    cancelled_at: Mapped[str | None] = mapped_column(
        String(27),
        nullable=True,
    )

    cancellation_reason: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    idempotency_key: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
        unique=True,
    )

    # Relaciones ORM

    enrollment: Mapped["Enrollment"] = relationship(
        back_populates="transactions",
    )

    behavior: Mapped["KarmaBehavior"] = relationship(
        back_populates="transactions",
    )

    registered_by: Mapped["User"] = relationship(
        foreign_keys=[registered_by_user_id],
        back_populates="registered_transactions",
    )

    cancelled_by: Mapped["User | None"] = relationship(
        foreign_keys=[cancelled_by_user_id],
        back_populates="cancelled_transactions",
    )

    __table_args__ = (
        CheckConstraint(
            "length(trim(behavior_name_applied)) > 0 "
            "AND behavior_name_applied = trim(behavior_name_applied)",
            name="ck_transaction_behavior_name",
        ),
        CheckConstraint(
            "points_applied <> 0",
            name="ck_transaction_points",
        ),
        CheckConstraint(
            "is_cancelled IN (0, 1)",
            name="ck_transaction_cancelled",
        ),
        CheckConstraint(
            "observation IS NULL OR "
            "(length(observation) BETWEEN 1 AND 500 "
            "AND observation = trim(observation))",
            name="ck_transaction_observation",
        ),
        CheckConstraint(
            "(is_cancelled = 0 "
            "AND cancelled_by_user_id IS NULL "
            "AND cancelled_at IS NULL "
            "AND cancellation_reason IS NULL) OR "
            "(is_cancelled = 1 "
            "AND cancelled_by_user_id IS NOT NULL "
            "AND cancelled_at IS NOT NULL "
            "AND cancellation_reason IS NOT NULL "
            "AND length(cancellation_reason) BETWEEN 10 AND 500 "
            "AND cancellation_reason = trim(cancellation_reason))",
            name="ck_transaction_cancellation_data",
        ),
        CheckConstraint(
            "length(idempotency_key) = 36",
            name="ck_transaction_idempotency_length",
        ),
        Index(
            "ix_karma_transaction_enrollment_occurred",
            "enrollment_id",
            "occurred_at",
        ),
        Index(
            "ix_karma_transaction_behavior_id",
            "behavior_id",
        ),
        Index(
            "ix_karma_transaction_registered_by",
            "registered_by_user_id",
        ),
        Index(
            "ix_karma_transaction_cancelled_by",
            "cancelled_by_user_id",
        ),
    )
