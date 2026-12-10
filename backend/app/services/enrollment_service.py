"""Matrícula de un estudiante en un grupo, alias, estado y saldo inicial asignado.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | Anexo IV | CU16, RF04, RF31, RF39, RF40, RF41, BR03, BR04, BR05, BR15, BR20"""


from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db.session import SessionLocal
from app.models import (
    AuditLog,
    Enrollment,
    Group,
    Student,
    SystemSettings,
)
from app.services.animal_alias_service import next_animal_alias

from app.schemas.enrollment import (
    EnrollmentCreate,
    EnrollmentRead,
)


class EnrollmentConflictError(Exception):
    """Conflicto con una matrícula existente."""


class EnrollmentValidationError(Exception):
    """Grupo, estudiante o curso no válido."""


def create_enrollment(
    data: EnrollmentCreate,
    administrator_id: int,
) -> EnrollmentRead:
    """Crea una matrícula y registra su auditoría.

    Confirma la transacción en esta operación."""

    try:
        with SessionLocal() as db:
            db.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            # 1. Comprobar configuración general.
            settings = db.get(SystemSettings, 1)

            if settings is None:
                raise EnrollmentValidationError(
                    "No existe la configuración del sistema"
                )

            # 2. Comprobar estudiante.
            student = db.get(Student, data.student_id)

            if student is None:
                raise EnrollmentValidationError(
                    "El estudiante no existe"
                )

            # 3. Comprobar grupo y curso.
            group = db.get(Group, data.group_id)

            if group is None:
                raise EnrollmentValidationError(
                    "El grupo no existe"
                )

            if not group.is_active:
                raise EnrollmentConflictError("No se puede matricular alumnado en un grupo desactivado.")

            if (
                group.academic_year
                != settings.current_academic_year
            ):
                raise EnrollmentConflictError(
                    "Solo pueden crearse matrículas "
                    "del curso académico vigente"
                )

            # 4. Evitar duplicar estudiante y grupo.
            existing = db.scalar(
                select(Enrollment.id).where(
                    Enrollment.student_id == data.student_id,
                    Enrollment.group_id == data.group_id,
                )
            )

            if existing is not None:
                raise EnrollmentConflictError(
                    "El estudiante ya tiene una matrícula "
                    "en este grupo"
                )

            # 5. Evitar dos matrículas activas
            # del mismo estudiante en el mismo curso.
            active_enrollment = db.scalar(
                select(Enrollment.id)
                .join(
                    Group,
                    Enrollment.group_id == Group.id,
                )
                .where(
                    Enrollment.student_id == data.student_id,
                    Enrollment.is_active.is_(True),
                    Group.academic_year == group.academic_year,
                )
            )

            if active_enrollment is not None:
                raise EnrollmentConflictError(
                    "El estudiante ya tiene una matrícula "
                    "activa en este curso académico"
                )

            alias = data.alias if data.alias is not None else next_animal_alias(db, data.group_id)

            # 6. Comprobar alias único por grupo.
            # La columna utiliza COLLATE NOCASE.
            alias_used = db.scalar(
                select(Enrollment.id).where(
                    Enrollment.group_id == data.group_id,
                    Enrollment.alias == alias,
                )
            )

            if alias_used is not None:
                raise EnrollmentConflictError(
                    "El alias ya está utilizado en este grupo"
                )

            # 7. Crear matrícula.
            # Copiamos el Karma inicial desde la configuración.
            enrollment = Enrollment(
                student_id=data.student_id,
                group_id=data.group_id,
                alias=alias,
                initial_karma=settings.initial_karma,
                is_active=True,
            )

            db.add(enrollment)
            db.flush()

            # 8. Registrar auditoría.
            audit = AuditLog(
                user_id=administrator_id,
                action="CREATE",
                entity_type="Enrollment",
                entity_id=enrollment.id,
                created_at=datetime.now(
                    timezone.utc
                ).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
                old_values=None,
                new_values={
                    "student_id": enrollment.student_id,
                    "group_id": enrollment.group_id,
                    "alias": enrollment.alias,
                    "initial_karma": enrollment.initial_karma,
                    "is_active": True,
                },
            )

            db.add(audit)

            result = EnrollmentRead.model_validate(
                enrollment
            )

            # 9. Confirmar ambas operaciones.
            db.commit()

            return result

    except IntegrityError as exc:
        raise EnrollmentConflictError(
            "La base de datos ha rechazado "
            "la matrícula por una restricción "
            "de integridad"
        ) from exc
