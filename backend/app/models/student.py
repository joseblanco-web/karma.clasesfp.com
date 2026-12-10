"""Modelo SQLAlchemy. Ficha académica del estudiante y vínculo opcional con una cuenta de acceso.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.6, 2.7 | Anexo IV | Anexo III | CU16, RF04, BR03"""


from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Student(Base):
    """Modelo SQLAlchemy. Ficha académica del estudiante y vínculo opcional con una cuenta de acceso."""
    __tablename__ = "student"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    last_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    nia: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
        unique=True,
    )

    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("user.id", ondelete="RESTRICT"),
        nullable=True,
        unique=True,
    )

    user: Mapped["User | None"] = relationship(
        back_populates="student",
    )

    enrollments: Mapped[list["Enrollment"]] = relationship(
        back_populates="student",
    )

    __table_args__ = (
        CheckConstraint(
            "length(trim(first_name)) > 0 "
            "AND first_name = trim(first_name)",
            name="ck_student_first_name",
        ),
        CheckConstraint(
            "length(trim(last_name)) > 0 "
            "AND last_name = trim(last_name)",
            name="ck_student_last_name",
        ),
        CheckConstraint(
            "nia IS NULL OR "
            "(length(trim(nia)) > 0 AND nia = trim(nia))",
            name="ck_student_nia",
        ),
    )
