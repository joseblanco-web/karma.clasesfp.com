"""Indicadores por grupo y periodo, distribución por nivel y conductas frecuentes.

CU08: indicadores agregados del grupo docente autorizado.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU08, RF21, RF23, RF27, BR06, BR07"""
from datetime import date

from sqlalchemy import func, select

from app.db.session import SessionLocal
from app.models import Enrollment, Group, KarmaTransaction, KarmaLevel
from app.schemas.teacher_group import TeacherGroupSummaryRead, LevelDistributionRead, FrequentBehaviorRead
from app.services.karma_level_service import validate_level_coverage
from app.services.teacher_group_service import (
    TeacherGroupNotAvailableError,
    authorized_groups_query,
    get_teacher_group_students,
)


def get_teacher_group_summary(
    group_id: int, teacher_user_id: int,
    start_date: date | None = None, end_date: date | None = None,
) -> TeacherGroupSummaryRead:
    """Usa los mismos saldos que el listado y excluye los movimientos anulados."""
    with SessionLocal() as db:
        authorized = db.scalar(
            authorized_groups_query(teacher_user_id).where(Group.id == group_id)
        )
        if authorized is None:
            raise TeacherGroupNotAvailableError("Grupo no disponible")

        # Filtra por la fecha en que ocurrió la conducta, con independencia de cuándo se registró.
        filters = [
            Enrollment.group_id == group_id,
            Enrollment.is_active.is_(True),
        ]
        if start_date is not None:
            filters.append(KarmaTransaction.occurred_at >= start_date.isoformat() + "T00:00:00.000000Z")
        if end_date is not None:
            filters.append(KarmaTransaction.occurred_at <= end_date.isoformat() + "T23:59:59.999999Z")

        positive, negative, cancelled = db.execute(
            select(
                func.count(KarmaTransaction.id).filter(
                    KarmaTransaction.is_cancelled.is_(False),
                    KarmaTransaction.points_applied > 0,
                ),
                func.count(KarmaTransaction.id).filter(
                    KarmaTransaction.is_cancelled.is_(False),
                    KarmaTransaction.points_applied < 0,
                ),
                func.count(KarmaTransaction.id).filter(
                    KarmaTransaction.is_cancelled.is_(True),
                ),
            )
            .join(Enrollment, KarmaTransaction.enrollment_id == Enrollment.id)
            .where(*filters)
        ).one()
        frequent = db.execute(
            select(
                KarmaTransaction.behavior_name_applied,
                KarmaTransaction.points_applied,
                func.count(KarmaTransaction.id).label("occurrences"),
            )
            .join(Enrollment, KarmaTransaction.enrollment_id == Enrollment.id)
            .where(*filters, KarmaTransaction.is_cancelled.is_(False))
            .group_by(KarmaTransaction.behavior_name_applied, KarmaTransaction.points_applied)
            .order_by(
                func.count(KarmaTransaction.id).desc(),
                KarmaTransaction.behavior_name_applied.asc(),
                KarmaTransaction.points_applied.asc(),
            )
            .limit(5)
        ).all()
        levels = validate_level_coverage(db.scalars(select(KarmaLevel)).all())

    students = get_teacher_group_students(group_id, teacher_user_id)
    scores = [student.current_karma for student in students]
    counts: dict[str, int] = {}
    for student in students:
        if student.level_name is not None:
            counts[student.level_name] = counts.get(student.level_name, 0) + 1
    distribution = [
        LevelDistributionRead(
            level_name=level.name, level_indicator=level.visual_indicator,
            students=counts.get(level.name, 0),
        )
        for level in levels
    ]
    return TeacherGroupSummaryRead(
        group_id=group_id,
        active_students=len(students),
        total_initial_karma=sum(student.initial_karma for student in students),
        total_current_karma=sum(scores),
        average_current_karma=round(sum(scores) / len(scores), 2) if scores else None,
        minimum_current_karma=min(scores) if scores else None,
        maximum_current_karma=max(scores) if scores else None,
        positive_movements=int(positive or 0),
        negative_movements=int(negative or 0),
        cancelled_movements=int(cancelled or 0),
        level_distribution=distribution,
        period_start=start_date.isoformat() if start_date else None,
        period_end=end_date.isoformat() if end_date else None,
        frequent_behaviors=[FrequentBehaviorRead(behavior_name=name, points=int(points), occurrences=int(count)) for name, points, count in frequent],
    )
