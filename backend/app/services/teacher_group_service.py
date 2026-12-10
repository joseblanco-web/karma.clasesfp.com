"""Selección de grupos autorizados y listado de matrículas con su karma vigente.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU04, RF21, RF27, RF33, BR06, BR07"""


from sqlalchemy import and_, func, select

from app.db.session import SessionLocal
from app.services.karma_level_service import find_karma_level

from app.models import (
    Enrollment,
    Group,
    KarmaTransaction,
    KarmaLevel,
    Student,
    SystemSettings,
    TeachingAssignment,
    User,
)

from app.schemas.teacher_group import (
    TeacherGroupRead,
    TeacherGroupStudentRead,
)


class TeacherGroupNotAvailableError(Exception):
    """El grupo no existe o el profesor no tiene acceso."""


def authorized_groups_query(teacher_user_id: int):
    """
    Consulta base de grupos accesibles para un profesor.

    Solo grupos del curso vigente con una
    asignación docente activa.
    """

    return (
        select(Group)
        .join(
            TeachingAssignment,
            TeachingAssignment.group_id == Group.id,
        )
        .join(
            User,
            User.id == TeachingAssignment.teacher_user_id,
        )
        .join(
            SystemSettings,
            SystemSettings.id == 1,
        )
        .where(
            TeachingAssignment.teacher_user_id
            == teacher_user_id,
            # BR06. La asignación delimita el ámbito incluso cuando la cuenta docente sigue activa.
            TeachingAssignment.is_active.is_(True),
            Group.is_active.is_(True),
            Group.academic_year
            == SystemSettings.current_academic_year,
            User.role == "TEACHER",
            User.is_active.is_(True),
            User.must_change_password.is_(False),
        )
    )


def get_teacher_groups(
    teacher_user_id: int,
) -> list[TeacherGroupRead]:
    """Lista los grupos del profesor y su alumnado activo."""

    with SessionLocal() as db:

        statement = (
            select(
                Group.id.label("id"),
                Group.name.label("name"),
                Group.academic_year.label("academic_year"),
                func.count(Enrollment.id).label(
                    "active_students"
                ),
            )
            .join(
                TeachingAssignment,
                TeachingAssignment.group_id == Group.id,
            )
            .join(
                User,
                User.id == TeachingAssignment.teacher_user_id,
            )
            .join(
                SystemSettings,
                SystemSettings.id == 1,
            )
            .outerjoin(
                Enrollment,
                and_(
                    Enrollment.group_id == Group.id,
                    Enrollment.is_active.is_(True),
                ),
            )
            .where(
                TeachingAssignment.teacher_user_id
                == teacher_user_id,
                TeachingAssignment.is_active.is_(True),
                Group.is_active.is_(True),
                Group.academic_year
                == SystemSettings.current_academic_year,
                User.role == "TEACHER",
                User.is_active.is_(True),
                User.must_change_password.is_(False),
            )
            .group_by(
                Group.id,
                Group.name,
                Group.academic_year,
            )
            .order_by(Group.name, Group.id)
        )

        rows = db.execute(statement).all()

        return [
            TeacherGroupRead(
                id=row.id,
                name=row.name,
                academic_year=row.academic_year,
                active_students=int(row.active_students),
            )
            for row in rows
        ]


def get_teacher_group_students(
    group_id: int,
    teacher_user_id: int,
) -> list[TeacherGroupStudentRead]:
    """
    Devuelve estudiantes activos y saldo de Karma.

    La autorización se verifica antes de consultar
    los datos personales y académicos.
    """

    with SessionLocal() as db:

        # 1. Comprobar el acceso del profesor al grupo.
        authorized_group = db.scalar(
            authorized_groups_query(
                teacher_user_id
            ).where(Group.id == group_id)
        )

        if authorized_group is None:
            raise TeacherGroupNotAvailableError(
                "El grupo no existe o no está disponible"
            )

        # 2. Sumar movimientos válidos por matrícula.
        # Los movimientos anulados no aportan puntos.
        karma_totals = (
            select(
                KarmaTransaction.enrollment_id.label(
                    "enrollment_id"
                ),
                func.sum(
                    KarmaTransaction.points_applied
                ).label("net_points"),
            )
            .join(
                Enrollment,
                Enrollment.id
                == KarmaTransaction.enrollment_id,
            )
            .where(
                Enrollment.group_id == group_id,
                KarmaTransaction.is_cancelled.is_(False),
            )
            .group_by(
                KarmaTransaction.enrollment_id
            )
            .subquery()
        )

        # 3. Consultar estudiantes y saldos mediante
        # una sola consulta, evitando una por alumno.
        statement = (
            select(
                Enrollment.id.label("enrollment_id"),
                Enrollment.student_id.label("student_id"),
                Enrollment.group_id.label("group_id"),
                Student.first_name.label("first_name"),
                Student.last_name.label("last_name"),
                Enrollment.alias.label("alias"),
                Enrollment.initial_karma.label(
                    "initial_karma"
                ),
                func.coalesce(
                    karma_totals.c.net_points, 0
                ).label("net_points"),
            )
            .join(
                Student,
                Student.id == Enrollment.student_id,
            )
            .outerjoin(
                karma_totals,
                karma_totals.c.enrollment_id
                == Enrollment.id,
            )
            .where(
                Enrollment.group_id == group_id,
                Enrollment.is_active.is_(True),
            )
            .order_by(
                Enrollment.alias.collate("NOCASE"),
                Enrollment.id,
            )
        )

        rows = db.execute(statement).all()
        levels = db.scalars(select(KarmaLevel)).all()

        result: list[TeacherGroupStudentRead] = []
        for row in rows:
            current_karma = row.initial_karma + int(row.net_points)
            level = find_karma_level(current_karma, levels)
            result.append(TeacherGroupStudentRead(
                enrollment_id=row.enrollment_id,
                student_id=row.student_id,
                group_id=row.group_id,
                first_name=row.first_name,
                last_name=row.last_name,
                alias=row.alias,
                initial_karma=row.initial_karma,
                net_points=int(row.net_points),
                current_karma=current_karma,
                level_name=level.name,
                level_indicator=level.visual_indicator,
            ))
        return result
