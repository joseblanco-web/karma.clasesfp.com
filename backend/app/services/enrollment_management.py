"""Matrícula de un estudiante en un grupo, alias, estado y saldo inicial asignado.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | Anexo IV | CU16, RF04, RF31, RF39, RF40, RF41, BR03, BR04, BR05, BR15, BR20"""


from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.session import SessionLocal

from app.models import (
    AuditLog,
    Enrollment,
    Group,
    SystemSettings,
)

from app.schemas.enrollment import (
    EnrollmentRead,
    EnrollmentUpdateRequest,
)

from app.services.enrollment_service import (
    EnrollmentConflictError,
)


class EnrollmentNotFoundError(Exception):
    """La matrícula solicitada no existe."""


def get_checked_enrollment(
    db: Session,
    enrollment_id: int,
    expected: EnrollmentRead,
) -> Enrollment:
    """Comprueba existencia, concurrencia y curso vigente."""

    enrollment = db.get(Enrollment, enrollment_id)

    if enrollment is None:
        raise EnrollmentNotFoundError(
            "La matrícula no existe"
        )

    current = EnrollmentRead.model_validate(enrollment)

    if current.model_dump() != expected.model_dump():
        raise EnrollmentConflictError(
            "La matrícula ha cambiado desde que se consultó. "
            "Actualiza su ficha antes de guardar."
        )

    group = db.get(Group, enrollment.group_id)
    settings = db.get(SystemSettings, 1)

    if settings is None or group is None:
        raise EnrollmentConflictError(
            "No se puede comprobar el curso académico"
        )

    if group.academic_year != settings.current_academic_year:
        raise EnrollmentConflictError(
            "No se pueden modificar matrículas históricas"
        )

    return enrollment


def audit_enrollment(
    db: Session,
    administrator_id: int,
    enrollment_id: int,
    action: str,
    old_values: dict,
    new_values: dict,
) -> None:
    """Registra una modificación sin incluir datos innecesarios.

    Añade el registro a la sesión recibida; la confirmación corresponde al llamador."""

    db.add(
        AuditLog(
            user_id=administrator_id,
            action=action,
            entity_type="Enrollment",
            entity_id=enrollment_id,
            created_at=datetime.now(
                timezone.utc
            ).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            old_values=old_values,
            new_values=new_values,
        )
    )


def update_enrollment_alias(
    enrollment_id: int,
    data: EnrollmentUpdateRequest,
    administrator_id: int,
) -> EnrollmentRead:
    """Modifica el alias sin alterar los datos académicos.

    Confirma la transacción en esta operación."""

    try:
        with SessionLocal() as db:
            db.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            enrollment = get_checked_enrollment(
                db,
                enrollment_id,
                data.expected,
            )

            new_alias = data.changes.alias
            old_alias = enrollment.alias

            # Si no cambia, no se crea auditoría.
            if old_alias == new_alias:
                return EnrollmentRead.model_validate(
                    enrollment
                )

            # El alias es único dentro de cada grupo.
            # SQLite aplica COLLATE NOCASE.
            existing = db.scalar(
                select(Enrollment.id).where(
                    Enrollment.group_id == enrollment.group_id,
                    Enrollment.alias == new_alias,
                    Enrollment.id != enrollment.id,
                )
            )

            if existing is not None:
                raise EnrollmentConflictError(
                    "El alias ya está utilizado en este grupo"
                )

            enrollment.alias = new_alias
            db.flush()

            audit_enrollment(
                db,
                administrator_id,
                enrollment.id,
                "UPDATE",
                {"alias": old_alias},
                {"alias": new_alias},
            )

            db.commit()

            return EnrollmentRead.model_validate(
                enrollment
            )

    except IntegrityError as exc:
        raise EnrollmentConflictError(
            "El alias ya existe o la base de datos "
            "ha rechazado la modificación"
        ) from exc


def set_enrollment_active(
    enrollment_id: int,
    active: bool,
    expected: EnrollmentRead,
    administrator_id: int,
) -> EnrollmentRead:
    """Activa o desactiva una matrícula.

    Confirma la transacción en esta operación."""

    try:
        with SessionLocal() as db:
            db.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            enrollment = get_checked_enrollment(
                db,
                enrollment_id,
                expected,
            )

            if enrollment.is_active == active:
                return EnrollmentRead.model_validate(
                    enrollment
                )

            # Al reactivar, comprobar que el estudiante
            # no tiene otra matrícula activa en ese curso.
            if active:
                other_active = db.scalar(
                    select(Enrollment.id)
                    .join(
                        Group,
                        Enrollment.group_id == Group.id,
                    )
                    .where(
                        Enrollment.student_id
                        == enrollment.student_id,
                        Enrollment.id != enrollment.id,
                        Enrollment.is_active.is_(True),
                        Group.academic_year
                        == enrollment.group.academic_year,
                    )
                )

                if other_active is not None:
                    raise EnrollmentConflictError(
                        "El estudiante ya tiene otra matrícula "
                        "activa en este curso académico"
                    )

            previous_state = enrollment.is_active

            enrollment.is_active = active
            db.flush()

            audit_enrollment(
                db,
                administrator_id,
                enrollment.id,
                "ACTIVATE" if active else "DEACTIVATE",
                {"is_active": previous_state},
                {"is_active": active},
            )

            db.commit()

            return EnrollmentRead.model_validate(
                enrollment
            )

    except IntegrityError as exc:
        raise EnrollmentConflictError(
            "La operación incumple una restricción "
            "de integridad de la matrícula"
        ) from exc
