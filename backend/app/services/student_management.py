"""Ficha académica del estudiante y vínculo opcional con una cuenta de acceso.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | Anexo IV | CU16, RF04, BR03"""


from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models import AuditLog, Student, User

from app.schemas.student import (
    StudentRead,
    StudentUpdateRequest,
)

from app.services.student_service import (
    StudentConflictError,
    StudentValidationError,
)


class StudentNotFoundError(Exception):
    """Error de dominio que interrumpe la operación de ficha académica del estudiante y vínculo opcional con una cuenta de acceso."""
    pass


def get_checked_student(
    db: Session,
    student_id: int,
    expected: StudentRead,
) -> Student:
    """Comprueba existencia y concurrencia optimista."""

    student = db.get(Student, student_id)

    if student is None:
        raise StudentNotFoundError(
            "El estudiante no existe"
        )

    current = StudentRead.model_validate(student)

    if current.model_dump() != expected.model_dump():
        raise StudentConflictError(
            "Los datos del estudiante han cambiado. "
            "Actualiza su ficha antes de guardar."
        )

    return student


def audit_student_change(
    db: Session,
    administrator_id: int,
    student_id: int,
    old_values: dict,
    new_values: dict,
):
    """Añade a la sesión el evento de auditoría con los valores anteriores y posteriores de la ficha.

    Entrada: administrator_id, student_id, old_values, new_values."""
    db.add(
        AuditLog(
            user_id=administrator_id,
            action="UPDATE",
            entity_type="Student",
            entity_id=student_id,
            created_at=datetime.now(
                timezone.utc
            ).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            old_values=old_values,
            new_values=new_values,
        )
    )


def update_student(
    student_id: int,
    data: StudentUpdateRequest,
    administrator_id: int,
) -> StudentRead:
    """Modifica datos personales con control de concurrencia.

    Confirma la transacción en esta operación."""

    try:
        with SessionLocal() as db:
            db.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            student = get_checked_student(
                db, student_id, data.expected
            )

            old_values = {}
            new_values = {}

            for field in ("first_name", "last_name", "nia"):
                if field not in data.changes.model_fields_set:
                    continue

                old = getattr(student, field)
                new = getattr(data.changes, field)

                if old == new:
                    continue

                setattr(student, field, new)

                if field == "nia":
                    # No duplicamos el NIA completo
                    # en el historial de auditoría.
                    old_values["nia_present"] = old is not None
                    new_values["nia_present"] = new is not None
                    new_values["nia_modified"] = True
                else:
                    old_values[field] = old
                    new_values[field] = new

            if old_values:
                db.flush()

                audit_student_change(
                    db,
                    administrator_id,
                    student.id,
                    old_values,
                    new_values,
                )

                db.commit()

            return StudentRead.model_validate(student)

    except IntegrityError as exc:
        raise StudentConflictError(
            "El NIA ya está registrado o se ha "
            "incumplido una restricción de integridad"
        ) from exc


def link_student_account(
    student_id: int,
    expected: StudentRead,
    user_id: int,
    administrator_id: int,
) -> StudentRead:
    """Vincula una cuenta STUDENT no vinculada previamente.

    Confirma la transacción en esta operación."""

    try:
        with SessionLocal() as db:
            db.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            student = get_checked_student(
                db, student_id, expected
            )

            if student.user_id is not None:
                raise StudentConflictError(
                    "El estudiante ya tiene una cuenta vinculada"
                )

            user = db.get(User, user_id)

            if user is None:
                raise StudentValidationError(
                    "La cuenta de usuario no existe"
                )

            if user.role != "STUDENT":
                raise StudentValidationError(
                    "La cuenta debe tener rol STUDENT"
                )

            linked = db.scalar(
                select(Student.id).where(
                    Student.user_id == user_id
                )
            )

            if linked is not None:
                raise StudentConflictError(
                    "La cuenta ya pertenece a otro estudiante"
                )

            student.user_id = user_id
            db.flush()

            audit_student_change(
                db,
                administrator_id,
                student.id,
                {"user_id": None},
                {"user_id": user_id},
            )

            db.commit()

            return StudentRead.model_validate(student)

    except IntegrityError as exc:
        raise StudentConflictError(
            "No se ha podido vincular la cuenta"
        ) from exc


def unlink_student_account(
    student_id: int,
    expected: StudentRead,
    administrator_id: int,
) -> StudentRead:
    """Desvincula una cuenta sin eliminar ningún registro.

    Confirma la transacción en esta operación."""

    with SessionLocal() as db:
        db.connection().exec_driver_sql(
            "BEGIN IMMEDIATE"
        )

        student = get_checked_student(
            db, student_id, expected
        )

        if student.user_id is None:
            raise StudentConflictError(
                "El estudiante no tiene una cuenta vinculada"
            )

        previous_user_id = student.user_id
        student.user_id = None

        db.flush()

        audit_student_change(
            db,
            administrator_id,
            student.id,
            {"user_id": previous_user_id},
            {"user_id": None},
        )

        db.commit()

        return StudentRead.model_validate(student)
