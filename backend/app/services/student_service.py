"""Ficha académica del estudiante y vínculo opcional con una cuenta de acceso.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | Anexo IV | CU16, RF04, BR03"""


from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db.session import SessionLocal
from app.models import Student, User, AuditLog
from app.schemas.student import StudentCreate, StudentRead


class StudentConflictError(Exception):
    """Conflicto con datos existentes."""


class StudentValidationError(Exception):
    """Datos académicos o vinculación inválidos."""


def create_student(
    data: StudentCreate,
    administrator_id: int,
) -> StudentRead:
    """Registra un estudiante y audita la creación.

    Confirma la transacción en esta operación."""

    try:
        with SessionLocal() as db:
            db.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            # Comprobar NIA único, cuando exista.
            if data.nia is not None:
                existing = db.scalar(
                    select(Student.id).where(
                        Student.nia == data.nia
                    )
                )

                if existing is not None:
                    raise StudentConflictError(
                        "Ya existe un estudiante con ese NIA"
                    )

            # Comprobar vinculación opcional con User.
            if data.user_id is not None:
                user = db.get(User, data.user_id)

                if user is None:
                    raise StudentValidationError(
                        "La cuenta de usuario no existe"
                    )

                if user.role != "STUDENT":
                    raise StudentValidationError(
                        "La cuenta debe tener rol STUDENT"
                    )

                linked_student = db.scalar(
                    select(Student.id).where(
                        Student.user_id == data.user_id
                    )
                )

                if linked_student is not None:
                    raise StudentConflictError(
                        "La cuenta ya está vinculada "
                        "a otro estudiante"
                    )

            student = Student(
                first_name=data.first_name,
                last_name=data.last_name,
                nia=data.nia,
                user_id=data.user_id,
            )

            db.add(student)
            db.flush()

            # Evitamos duplicar datos personales
            # innecesarios en el registro de auditoría.
            audit = AuditLog(
                user_id=administrator_id,
                action="CREATE",
                entity_type="Student",
                entity_id=student.id,
                created_at=datetime.now(
                    timezone.utc
                ).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
                old_values=None,
                new_values={
                    "user_id": student.user_id,
                    "nia_present": student.nia is not None,
                    "student_created": True,
                },
            )

            db.add(audit)

            result = StudentRead.model_validate(student)

            db.commit()

            return result

    except IntegrityError as exc:
        raise StudentConflictError(
            "No se ha podido registrar el estudiante "
            "por una restricción de integridad"
        ) from exc
