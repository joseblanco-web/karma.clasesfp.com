"""Modelo SQLAlchemy. Cuenta de acceso, rol, estado y operaciones de administración.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.6, 2.7 | Anexo III | CU14, RF03, BR01, RNF04"""


from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Integer,
    String,
    text,
)

from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base


class User(Base):
    """Modelo SQLAlchemy. Cuenta de acceso, rol, estado y operaciones de administración."""
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    email: Mapped[str] = mapped_column(
        String(254, collation="NOCASE"),
        nullable=False,
        unique=True,
    )

    password_hash: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("1"),
    )

    must_change_password: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("1"),
    )

    first_name: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    last_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    session_version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("1"),
    )

    student: Mapped["Student | None"] = relationship(
        back_populates="user",
        uselist=False,
    )

    teaching_assignments: Mapped[list["TeachingAssignment"]] = relationship(
        back_populates="teacher",
    )

    registered_transactions: Mapped[list["KarmaTransaction"]] = relationship(
        foreign_keys="KarmaTransaction.registered_by_user_id",
        back_populates="registered_by",
    )

    cancelled_transactions: Mapped[list["KarmaTransaction"]] = relationship(
        foreign_keys="KarmaTransaction.cancelled_by_user_id",
        back_populates="cancelled_by",
    )

    audit_logs: Mapped[list["AuditLog"]] = relationship(
        back_populates="user",
    )

    __table_args__ = (
        CheckConstraint(
            "role IN ('ADMINISTRATOR', 'TEACHER', 'STUDENT')",
            name="ck_user_role",
        ),
        CheckConstraint(
            "session_version >= 1",
            name="ck_user_session_version",
        ),
        CheckConstraint(
            "length(email) > 0 AND email = lower(trim(email))",
            name="ck_user_email",
        ),
        CheckConstraint(
            """role = 'STUDENT' OR (
                first_name IS NOT NULL
                AND length(trim(first_name)) > 0
                AND last_name IS NOT NULL
                AND length(trim(last_name)) > 0
            )""",
            name="ck_user_teacher_admin_names",
        ),
        CheckConstraint(
            "is_active IN (0, 1)",
            name="ck_user_active",
        ),
        CheckConstraint(
            "must_change_password IN (0, 1)",
            name="ck_user_must_change_password",
        ),
    )
