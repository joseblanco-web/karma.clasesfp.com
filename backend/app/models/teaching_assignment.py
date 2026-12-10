"""Modelo SQLAlchemy. Asignaciones que delimitan en qué grupos puede operar una cuenta docente.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.6, 2.7 | Anexo III | CU17, RF32, RF33, BR06"""


from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Integer,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Index

from app.db.base import Base

class TeachingAssignment(Base):
    """Modelo SQLAlchemy. Asignaciones que delimitan en qué grupos puede operar una cuenta docente."""
    __tablename__ = "teaching_assignment"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    teacher_user_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="RESTRICT"),
        nullable=False,
    )

    group_id: Mapped[int] = mapped_column(
        ForeignKey("group.id", ondelete="RESTRICT"),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("1"),
    )

    # Relaciones ORM
    teacher: Mapped["User"] = relationship(
        back_populates="teaching_assignments",
    )

    group: Mapped["Group"] = relationship(
        back_populates="teaching_assignments",
    )

    __table_args__ = (
        UniqueConstraint(
            "teacher_user_id",
            "group_id",
            name="uq_teaching_assignment_teacher_group",
        ),
        CheckConstraint(
            "is_active IN (0, 1)",
            name="ck_teaching_assignment_active",
        ),
        Index(
            "ix_teaching_assignment_group_id",
            "group_id",
        ),
    )
