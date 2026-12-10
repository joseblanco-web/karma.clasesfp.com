"""Asignaciones que delimitan en qué grupos puede operar una cuenta docente.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU17, RF32, RF33, BR06"""


from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db.session import SessionLocal

from app.models import (
    AuditLog,
    Group,
    SystemSettings,
    TeachingAssignment,
    User,
)

from app.schemas.teaching_assignment import (
    TeachingAssignmentCreate,
    TeachingAssignmentRead,
)


class AssignmentNotFoundError(Exception):
    """Error de dominio que interrumpe la operación de asignaciones que delimitan en qué grupos puede operar una cuenta docente."""
    pass


class AssignmentValidationError(Exception):
    """Error de dominio que interrumpe la operación de asignaciones que delimitan en qué grupos puede operar una cuenta docente."""
    pass


class AssignmentConflictError(Exception):
    """Error de dominio que interrumpe la operación de asignaciones que delimitan en qué grupos puede operar una cuenta docente."""
    pass


def audit_assignment(
    db,
    administrator_id: int,
    assignment_id: int,
    action: str,
    old_values: dict | None,
    new_values: dict,
):
    """Registra una operación sobre la asignación.

    Añade el registro a la sesión recibida; la confirmación corresponde al llamador."""

    db.add(
        AuditLog(
            user_id=administrator_id,
            action=action,
            entity_type="TeachingAssignment",
            entity_id=assignment_id,
            created_at=datetime.now(
                timezone.utc
            ).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            old_values=old_values,
            new_values=new_values,
        )
    )


def create_assignment(
    data: TeachingAssignmentCreate,
    administrator_id: int,
) -> TeachingAssignmentRead:
    """Asigna un profesor a un grupo.

    Confirma la transacción en esta operación."""

    try:
        with SessionLocal() as db:

            db.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            # Comprobar el profesor.
            teacher = db.get(
                User, data.teacher_user_id
            )

            if teacher is None:
                raise AssignmentValidationError(
                    "La cuenta del profesor no existe"
                )

            if teacher.role != "TEACHER":
                raise AssignmentValidationError(
                    "La cuenta debe tener rol TEACHER"
                )

            if not teacher.is_active:
                raise AssignmentConflictError(
                    "No se puede asignar un profesor "
                    "con la cuenta desactivada"
                )

            # Comprobar el grupo.
            group = db.get(Group, data.group_id)

            if group is None:
                raise AssignmentValidationError(
                    "El grupo no existe"
                )

            if not group.is_active:
                raise AssignmentConflictError("No se puede asignar profesorado a un grupo desactivado.")

            settings = db.get(SystemSettings, 1)

            if settings is None:
                raise AssignmentValidationError(
                    "No existe la configuración del sistema"
                )

            # Curso actual o siguiente.
            current_year = settings.current_academic_year
            start = int(current_year[:4])

            next_year = (
                f"{start + 1:04d}-{start + 2:04d}"
            )

            if group.academic_year not in {
                current_year,
                next_year,
            }:
                raise AssignmentConflictError(
                    "Solo se permiten asignaciones "
                    "del curso actual o del siguiente"
                )

            # La pareja profesor-grupo es única,
            # incluso si la asignación está inactiva.
            existing = db.scalar(
                select(TeachingAssignment.id).where(
                    TeachingAssignment.teacher_user_id
                    == data.teacher_user_id,
                    TeachingAssignment.group_id
                    == data.group_id,
                )
            )

            if existing is not None:
                raise AssignmentConflictError(
                    "El profesor ya tiene una asignación "
                    "en ese grupo"
                )

            assignment = TeachingAssignment(
                teacher_user_id=data.teacher_user_id,
                group_id=data.group_id,
                is_active=True,
            )

            db.add(assignment)
            db.flush()

            audit_assignment(
                db,
                administrator_id,
                assignment.id,
                "CREATE",
                None,
                {
                    "teacher_user_id": data.teacher_user_id,
                    "group_id": data.group_id,
                    "is_active": True,
                },
            )

            result = TeachingAssignmentRead.model_validate(
                assignment
            )

            db.commit()

            return result

    except IntegrityError as exc:
        raise AssignmentConflictError(
            "La base de datos ha rechazado "
            "la asignación docente"
        ) from exc


def set_assignment_active(
    assignment_id: int,
    active: bool,
    expected: TeachingAssignmentRead,
    administrator_id: int,
) -> TeachingAssignmentRead:
    """Activa o desactiva una asignación docente.

    Confirma la transacción en esta operación."""

    try:
        with SessionLocal() as db:

            db.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            assignment = db.get(
                TeachingAssignment, assignment_id
            )

            if assignment is None:
                raise AssignmentNotFoundError(
                    "La asignación no existe"
                )

            # Control de concurrencia optimista.
            current = TeachingAssignmentRead.model_validate(
                assignment
            )

            if current.model_dump() != expected.model_dump():
                raise AssignmentConflictError(
                    "La asignación ha cambiado desde "
                    "que se consultó. Actualiza la ficha."
                )

            group = db.get(
                Group, assignment.group_id
            )
            settings = db.get(SystemSettings, 1)

            if group is None or settings is None:
                raise AssignmentValidationError(
                    "No se puede comprobar el curso académico"
                )

            # Solo se modifican asignaciones
            # del curso académico vigente.
            if (
                group.academic_year
                != settings.current_academic_year
            ):
                raise AssignmentConflictError(
                    "No se puede modificar una asignación "
                    "fuera del curso académico vigente"
                )

            # Sin cambios: no generar auditoría.
            if assignment.is_active == active:
                return current

            # Para reactivar, el profesor debe
            # tener una cuenta activa.
            if active:
                if not group.is_active:
                    raise AssignmentConflictError(
                        "No se puede reactivar una asignación de un grupo desactivado"
                    )
                teacher = db.get(
                    User, assignment.teacher_user_id
                )

                if (
                    teacher is None
                    or teacher.role != "TEACHER"
                    or not teacher.is_active
                ):
                    raise AssignmentConflictError(
                        "El profesor no tiene una "
                        "cuenta docente activa"
                    )

            previous_state = assignment.is_active

            assignment.is_active = active

            db.flush()

            audit_assignment(
                db,
                administrator_id,
                assignment.id,
                "ACTIVATE" if active else "DEACTIVATE",
                {"is_active": previous_state},
                {"is_active": active},
            )

            result = TeachingAssignmentRead.model_validate(
                assignment
            )

            db.commit()

            return result

    except IntegrityError as exc:
        raise AssignmentConflictError(
            "La operación incumple una restricción "
            "de integridad de la asignación"
        ) from exc
