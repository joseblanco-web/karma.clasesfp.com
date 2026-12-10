"""Modelo SQLAlchemy. Identidad del grupo, curso académico y estado operativo.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.6, 2.7 | Anexo III | CU15, RF04, BR02"""


from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Integer,
    String,
    UniqueConstraint,
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

class Group(Base):
    """Modelo SQLAlchemy. Identidad del grupo, curso académico y estado operativo."""
    __tablename__ = "group"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String(100, collation="NOCASE"),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="1")

    academic_year: Mapped[str] = mapped_column(
        String(9),
        nullable=False,
    )

    enrollments: Mapped[list["Enrollment"]] = relationship(
        back_populates="group",
    )

    teaching_assignments: Mapped[list["TeachingAssignment"]] = relationship(
        back_populates="group",
    )

    __table_args__ = (
        UniqueConstraint(
            "name",
            "academic_year",
            name="uq_group_name_year",
        ),
        CheckConstraint(
            "length(name) > 0 "
            "AND name = upper(trim(name))",
            name="ck_group_name",
        ),
        CheckConstraint(
            "length(academic_year) = 9 "
            "AND academic_year GLOB "
            "'[0-9][0-9][0-9][0-9]-"
            "[0-9][0-9][0-9][0-9]' "
            "AND CAST(substr(academic_year, 6, 4) AS INTEGER) "
            "= CAST(substr(academic_year, 1, 4) AS INTEGER) + 1",
            name="ck_group_academic_year",
        ),
    )
