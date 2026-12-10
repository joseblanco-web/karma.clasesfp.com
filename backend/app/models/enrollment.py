"""Modelo SQLAlchemy. Matrícula de un estudiante en un grupo, alias, estado y saldo inicial asignado.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.6, 2.7 | Anexo IV | Anexo III | CU16, RF04, RF31, RF39, RF40, RF41, BR03, BR04, BR05, BR15, BR20"""


from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Enrollment(Base):
    """Modelo SQLAlchemy. Matrícula de un estudiante en un grupo, alias, estado y saldo inicial asignado."""
    __tablename__ = "enrollment"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    student_id: Mapped[int] = mapped_column(
        ForeignKey("student.id", ondelete="RESTRICT"),
        nullable=False,
    )

    group_id: Mapped[int] = mapped_column(
        ForeignKey("group.id", ondelete="RESTRICT"),
        nullable=False,
    )

    alias: Mapped[str] = mapped_column(
        String(20, collation="NOCASE"),
        nullable=False,
    )

    initial_karma: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("1"),
    )

    # Relaciones ORM
    student: Mapped["Student"] = relationship(
        back_populates="enrollments",
    )

    group: Mapped["Group"] = relationship(
        back_populates="enrollments",
    )

    transactions: Mapped[list["KarmaTransaction"]] = relationship(
        back_populates="enrollment",
    )

    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "group_id",
            name="uq_enrollment_student_group",
        ),
        UniqueConstraint(
            "group_id",
            "alias",
            name="uq_enrollment_group_alias",
        ),
        CheckConstraint(
            "length(alias) BETWEEN 3 AND 20 "
            "AND alias NOT GLOB '*[^0-9A-Za-z]*'",
            name="ck_enrollment_alias",
        ),
        CheckConstraint(
            "initial_karma >= 0",
            name="ck_enrollment_initial_karma",
        ),
        CheckConstraint(
            "is_active IN (0, 1)",
            name="ck_enrollment_active",
        ),
    )
