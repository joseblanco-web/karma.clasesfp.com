"""Saldo, nivel e historial de la matrícula dentro del ámbito docente.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU07, RF10, RF11, RF13, RF15, BR06, BR08, BR13"""


from sqlalchemy import (
    and_,
    func,
    select,
)
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.services.karma_level_service import find_karma_level

from app.models import (
    Enrollment,
    Group,
    KarmaTransaction,
    KarmaLevel,
    SystemSettings,
    TeachingAssignment,
    User,
)

from app.schemas.karma_query import (
    KarmaSummaryRead,
    KarmaHistoryPage,
    KarmaMovementRead,
)


class KarmaEnrollmentAccessError(Exception):
    """La matrícula no existe o no es accesible."""


def get_authorized_enrollment(
    db: Session,
    enrollment_id: int,
    teacher_user_id: int,
) -> Enrollment:
    """
    Obtiene una matrícula únicamente si el profesor
    tiene autorización sobre ella.
    """

    statement = (
        select(Enrollment)
        .join(
            Group,
            Enrollment.group_id == Group.id,
        )
        .join(
            SystemSettings,
            and_(
                SystemSettings.id == 1,
                Group.academic_year
                == SystemSettings.current_academic_year,
            ),
        )
        .join(
            TeachingAssignment,
            and_(
                TeachingAssignment.group_id == Group.id,
                TeachingAssignment.teacher_user_id
                == teacher_user_id,
                TeachingAssignment.is_active.is_(True),
            ),
        )
        .join(
            User,
            User.id == TeachingAssignment.teacher_user_id,
        )
        .where(
            Enrollment.id == enrollment_id,
            Enrollment.is_active.is_(True),
            User.role == "TEACHER",
            User.is_active.is_(True),
            User.must_change_password.is_(False),
        )
    )

    enrollment = db.scalar(statement)

    if enrollment is None:
        raise KarmaEnrollmentAccessError(
            "La matrícula no existe o no está disponible"
        )

    return enrollment


def get_karma_summary(
    enrollment_id: int,
    teacher_user_id: int,
) -> KarmaSummaryRead:
    """Calcula el saldo sin almacenar valores derivados."""

    with SessionLocal() as db:

        enrollment = get_authorized_enrollment(
            db,
            enrollment_id,
            teacher_user_id,
        )

        # Sumar únicamente movimientos NO anulados.
        net_points, valid_count = db.execute(
            select(
                func.coalesce(
                    # BR08. El saldo se reconstruye a partir de puntos históricos de movimientos vigentes.
                    func.sum(KarmaTransaction.points_applied),
                    0,
                ),
                func.count(KarmaTransaction.id),
            )
            .where(
                KarmaTransaction.enrollment_id
                == enrollment.id,
                KarmaTransaction.is_cancelled.is_(False),
            )
        ).one()

        # Contar movimientos anulados por separado.
        cancelled_count = db.scalar(
            select(
                func.count(KarmaTransaction.id)
            )
            .where(
                KarmaTransaction.enrollment_id
                == enrollment.id,
                KarmaTransaction.is_cancelled.is_(True),
            )
        )

        current_karma = enrollment.initial_karma + int(net_points)
        level = find_karma_level(current_karma, db.scalars(select(KarmaLevel)).all())

        return KarmaSummaryRead(
            enrollment_id=enrollment.id,
            group_id=enrollment.group_id,
            alias=enrollment.alias,
            initial_karma=enrollment.initial_karma,
            net_points=int(net_points),
            current_karma=current_karma,
            valid_movements=int(valid_count),
            cancelled_movements=int(cancelled_count),
            level_name=level.name,
            level_indicator=level.visual_indicator,
            level_privileges=level.privileges,
        )


def get_karma_history(
    enrollment_id: int,
    teacher_user_id: int,
    offset: int,
    limit: int,
) -> KarmaHistoryPage:
    """Devuelve un historial completo y paginado."""

    with SessionLocal() as db:

        enrollment = get_authorized_enrollment(
            db,
            enrollment_id,
            teacher_user_id,
        )

        # Incluimos anulados para conservar el historial.
        total = db.scalar(
            select(func.count(KarmaTransaction.id))
            .where(
                KarmaTransaction.enrollment_id
                == enrollment.id
            )
        )

        movements = db.scalars(
            select(KarmaTransaction)
            .where(
                KarmaTransaction.enrollment_id
                == enrollment.id
            )
            .order_by(
                KarmaTransaction.occurred_at.desc(),
                KarmaTransaction.id.desc(),
            )
            .offset(offset)
            .limit(limit)
        ).all()

        return KarmaHistoryPage(
            enrollment_id=enrollment.id,
            total=int(total),
            offset=offset,
            limit=limit,
            items=[
                KarmaMovementRead.model_validate(movement)
                for movement in movements
            ],
        )
