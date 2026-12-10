"""Emisión de credenciales temporales de aula y exportación del listado de un grupo autorizado.

CU10: emisión excepcional de credenciales temporales de un grupo.

La operación revoca las contraseñas anteriores del alumnado
y solo entrega las nuevas credenciales en la respuesta HTTP.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU10, RF43, BR22, RNF05"""
from datetime import datetime, timezone
from secrets import choice
from string import ascii_letters, digits
from io import StringIO
import csv

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models import AuditLog, Enrollment, Group, Student, TeachingAssignment, User
from app.security.passwords import hash_password

_ALPHABET = ascii_letters + digits + "-_"


class ClassroomCredentialsError(Exception):
    """Error de dominio que interrumpe la operación de emisión de credenciales temporales de aula y exportación del listado de un grupo autorizado."""
    pass


class ClassroomCredentialsForbidden(ClassroomCredentialsError):
    """Error de dominio que interrumpe la operación de emisión de credenciales temporales de aula y exportación del listado de un grupo autorizado."""
    pass


def _safe_csv_cell(value: str) -> str:
    """Evita que las hojas de cálculo interpreten el valor como una fórmula."""
    if value and value[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + value
    return value


def generate_classroom_credentials(group_id: int, actor_id: int) -> str:
    """Regenera las contraseñas en una transacción y devuelve un único CSV."""
    with SessionLocal() as db:
        db.connection().exec_driver_sql("BEGIN IMMEDIATE")
        actor = db.get(User, actor_id)
        if actor is None or not actor.is_active:
            raise ClassroomCredentialsForbidden("Usuario sin permisos")
        group = db.get(Group, group_id)
        if group is None:
            raise ClassroomCredentialsError("El grupo no existe")
        if actor.role == "TEACHER":
            assigned = db.scalar(select(TeachingAssignment.id).where(
                TeachingAssignment.group_id == group_id,
                TeachingAssignment.teacher_user_id == actor_id,
                TeachingAssignment.is_active.is_(True),
            ))
            if assigned is None:
                raise ClassroomCredentialsForbidden("No tienes asignado este grupo")
        elif actor.role != "ADMINISTRATOR":
            raise ClassroomCredentialsForbidden("No tens permisos")

        rows = db.execute(
            select(Enrollment, Student, User)
            .join(Student, Enrollment.student_id == Student.id)
            .outerjoin(User, Student.user_id == User.id)
            .where(Enrollment.group_id == group_id, Enrollment.is_active.is_(True))
            .order_by(Student.last_name, Student.first_name, Enrollment.id)
        ).all()
        if not rows:
            raise ClassroomCredentialsError("El grupo no tiene matrículas activas")
        if any(user is None or user.role != "STUDENT" or not user.is_active
               for _, _, user in rows):
            raise ClassroomCredentialsError(
                "Hay alumnos sin una cuenta de estudiante activa. Revisa las matrículas"
            )
        if len({user.id for _, _, user in rows}) != len(rows):
            raise ClassroomCredentialsError("Hay cuentas de alumno duplicadas")

        buffer = StringIO(newline="")
        writer = csv.writer(buffer)
        writer.writerow(("Alumno", "Apellidos", "Alias", "Correo", "Contraseña temporal"))
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        for enrollment, student, user in rows:
            temporary = "".join(choice(_ALPHABET) for _ in range(24))
            old = {
                "must_change_password": user.must_change_password,
                "session_version": user.session_version,
            }
            user.password_hash = hash_password(temporary)
            user.must_change_password = True
            user.session_version += 1
            db.add(AuditLog(
                user_id=actor_id, action="UPDATE", entity_type="User",
                entity_id=user.id, created_at=now, old_values=old,
                new_values={
                    "must_change_password": True,
                    "session_version": user.session_version,
                    "credential_export_group_id": group_id,
                }
            ))
            writer.writerow([
                _safe_csv_cell(student.first_name),
                _safe_csv_cell(student.last_name),
                _safe_csv_cell(enrollment.alias),
                _safe_csv_cell(user.email),
                temporary,
            ])
        db.commit()
        return buffer.getvalue()
