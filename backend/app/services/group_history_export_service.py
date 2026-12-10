"""Exportación CSV por grupo y periodo, con estado de anulación y fechas diferenciadas.

CU09: exportación CSV del historial completo de Karma de un grupo autorizado.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU09, RF10, RF44, BR06, RNF05"""
import csv
from datetime import date
from io import StringIO

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import Enrollment, Group, KarmaTransaction, Student
from app.services.teacher_group_service import (
    TeacherGroupNotAvailableError,
    authorized_groups_query,
)


def safe_csv(value: str | None) -> str:
    """Evita que las hojas de cálculo interpreten como fórmulas los campos aportados por usuarios."""
    text = value or ""
    if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(("\t", "\r", "\n")):
        return "'" + text
    return text


def export_group_history(
    group_id: int, teacher_user_id: int,
    start_date: date | None = None, end_date: date | None = None,
) -> str:
    """Incluye movimientos anulados para garantizar la trazabilidad y se limita al grupo autorizado."""
    with SessionLocal() as db:
        group = db.scalar(
            authorized_groups_query(teacher_user_id).where(Group.id == group_id)
        )
        if group is None:
            raise TeacherGroupNotAvailableError("El grupo no existe o no está disponible")
        filters = [Enrollment.group_id == group_id]
        if start_date is not None:
            filters.append(KarmaTransaction.occurred_at >= start_date.isoformat() + 'T00:00:00.000000Z')
        if end_date is not None:
            filters.append(KarmaTransaction.occurred_at <= end_date.isoformat() + 'T23:59:59.999999Z')
        rows = db.execute(
            select(KarmaTransaction, Enrollment, Student)
            .join(Enrollment, KarmaTransaction.enrollment_id == Enrollment.id)
            .join(Student, Enrollment.student_id == Student.id)
            .where(*filters)
            .order_by(KarmaTransaction.occurred_at, KarmaTransaction.id)
        ).all()

        buffer = StringIO(newline="")
        writer = csv.writer(buffer)
        writer.writerow((
            "ID del movimiento", "Fecha de la conducta", "Fecha del registro", "Alumno", "Apellidos", "Alias",
            "Conducta", "Puntos aplicados", "Observación", "Anulado",
            "Fecha de anulación", "Motivo de anulación",
        ))
        for movement, enrollment, student in rows:
            writer.writerow((
                movement.id, movement.occurred_at, movement.created_at,
                safe_csv(student.first_name), safe_csv(student.last_name),
                safe_csv(enrollment.alias),
                safe_csv(movement.behavior_name_applied), movement.points_applied,
                safe_csv(movement.observation),
                "Sí" if movement.is_cancelled else "No",
                movement.cancelled_at or "", safe_csv(movement.cancellation_reason),
            ))
        return buffer.getvalue()
