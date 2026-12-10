"""Modelo SQLAlchemy. Historial de operaciones con actor, entidad, identificador y cambios registrados.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.6, 2.7 | Anexo III | CU21, RF20, RF45, RNF06, BR11"""


from typing import Any

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    JSON,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Index

from app.db.base import Base


class AuditLog(Base):
    """Modelo SQLAlchemy. Historial de operaciones con actor, entidad, identificador y cambios registrados."""
    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("user.id", ondelete="RESTRICT"),
        nullable=True,
    )

    action: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    entity_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    entity_id: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    created_at: Mapped[str] = mapped_column(
        String(27),
        nullable=False,
    )

    old_values: Mapped[dict[str, Any] | None] = mapped_column(
        JSON(none_as_null=True),
        nullable=True,
    )

    new_values: Mapped[dict[str, Any] | None] = mapped_column(
        JSON(none_as_null=True),
        nullable=True,
    )

    # Relación con el usuario responsable
    user: Mapped["User | None"] = relationship(
        back_populates="audit_logs",
    )

    __table_args__ = (
        CheckConstraint(
            "action IN ("
            "'CREATE', 'UPDATE', 'ACTIVATE', "
            "'DEACTIVATE', 'CANCEL', "
            "'ACADEMIC_YEAR_ADVANCE', "
            "'BACKUP_SUCCESS', 'BACKUP_FAILURE', "
            "'RESTORE', 'MIGRATION')",
            name="ck_audit_log_action",
        ),
        CheckConstraint(
            "entity_type IN ("
            "'User', 'Student', 'Group', "
            "'Enrollment', 'TeachingAssignment', "
            "'KarmaBehavior', 'KarmaTransaction', "
            "'KarmaLevel', 'SystemSettings', "
            "'AuditLog', 'SYSTEM')",
            name="ck_audit_log_entity_type",
        ),
        CheckConstraint(
            "(entity_type = 'SYSTEM' AND entity_id IS NULL) "
            "OR (entity_type <> 'SYSTEM' "
            "AND entity_id IS NOT NULL AND entity_id > 0)",
            name="ck_audit_log_entity_id",
        ),
        CheckConstraint(
            "user_id IS NOT NULL OR "
            "(entity_type = 'SYSTEM' AND action IN "
            "('BACKUP_SUCCESS', 'BACKUP_FAILURE', "
            "'RESTORE', 'MIGRATION'))",
            name="ck_audit_log_user",
        ),
        CheckConstraint(
            "length(created_at) = 27 "
            "AND substr(created_at, 11, 1) = 'T' "
            "AND substr(created_at, 20, 1) = '.' "
            "AND substr(created_at, 27, 1) = 'Z'",
            name="ck_audit_log_created_at",
        ),
        CheckConstraint(
            "old_values IS NULL OR "
            "(json_valid(old_values) "
            "AND json_type(old_values) = 'object')",
            name="ck_audit_log_old_values",
        ),
        CheckConstraint(
            "new_values IS NULL OR "
            "(json_valid(new_values) "
            "AND json_type(new_values) = 'object')",
            name="ck_audit_log_new_values",
        ),
        CheckConstraint(
            "(action = 'CREATE' "
            "AND old_values IS NULL "
            "AND new_values IS NOT NULL) OR "
            "(action IN ('UPDATE', 'ACTIVATE', "
            "'DEACTIVATE', 'CANCEL', "
            "'ACADEMIC_YEAR_ADVANCE') "
            "AND old_values IS NOT NULL "
            "AND new_values IS NOT NULL) OR "
            "(action IN ('BACKUP_SUCCESS', "
            "'BACKUP_FAILURE') AND old_values IS NULL) OR "
            "(action IN ('RESTORE', 'MIGRATION'))",
            name="ck_audit_log_values_by_action",
        ),
        Index(
            "ix_audit_log_user_id",
            "user_id",
        ),
        Index(
            "ix_audit_log_created_at",
            "created_at",
        ),
        Index(
            "ix_audit_log_entity",
            "entity_type",
            "entity_id",
        ),
    )
