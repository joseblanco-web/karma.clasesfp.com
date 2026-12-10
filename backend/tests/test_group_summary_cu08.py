"""Pruebas de indicadores por grupo y periodo, distribución por nivel y conductas frecuentes.

CU08: comprobaciones del resumen agregado de grupo.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU08, RF21, RF23, RF27, BR06, BR07"""
import pytest
from app.schemas.teacher_group import TeacherGroupSummaryRead
from app.services.teacher_group_service import TeacherGroupNotAvailableError


def test_empty_group_summary_has_no_misleading_average():
    """Un grupo vacío no presenta una media ficticia."""
    summary = TeacherGroupSummaryRead(
        group_id=1, active_students=0, total_initial_karma=0,
        total_current_karma=0, average_current_karma=None,
        minimum_current_karma=None, maximum_current_karma=None,
        positive_movements=0, negative_movements=0, cancelled_movements=0,
    )
    assert summary.average_current_karma is None
    assert summary.minimum_current_karma is None


def test_group_summary_schema_serializes_expected_indicators():
    """El esquema serializa los indicadores del resumen."""
    summary = TeacherGroupSummaryRead(
        group_id=4, active_students=2, total_initial_karma=100,
        total_current_karma=112, average_current_karma=56,
        minimum_current_karma=52, maximum_current_karma=60,
        positive_movements=3, negative_movements=1, cancelled_movements=2,
    )
    assert summary.model_dump()["total_current_karma"] == 112
    assert summary.cancelled_movements == 2


@pytest.fixture
def populated_group(tmp_path, monkeypatch):
    """Base SQLite real con dos alumnos activos, uno inactivo y un grupo ajeno."""
    from uuid import uuid4
    from sqlalchemy import create_engine, event
    from sqlalchemy.orm import sessionmaker
    from app.db.base import Base
    import app.models
    from app.models import (
        Enrollment, Group, KarmaBehavior, KarmaTransaction, KarmaLevel,
        Student, SystemSettings, TeachingAssignment, User,
    )
    from app.services import teacher_group_service, teacher_group_summary_service

    engine = create_engine(f"sqlite:///{tmp_path / 'cu08.db'}")
    @event.listens_for(engine, "connect")
    def enable_foreign_keys(conn, _):
        """Habilita las claves foráneas en la conexión SQLite de prueba."""
        conn.execute("PRAGMA foreign_keys=ON")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, expire_on_commit=False)
    monkeypatch.setattr(teacher_group_service, "SessionLocal", Session)
    monkeypatch.setattr(teacher_group_summary_service, "SessionLocal", Session)

    def create_transaction(enrollment_id, behavior_id, points, cancelled=False):
        """Prepara un movimiento con las fechas y estado que necesita el resumen."""
        stamp = "2026-10-23T12:00:00.000000Z"
        return KarmaTransaction(
            enrollment_id=enrollment_id, behavior_id=behavior_id,
            registered_by_user_id=teacher.id,
            behavior_name_applied="Prova positiva" if points > 0 else "Prova negativa",
            points_applied=points, occurred_at=stamp, created_at=stamp,
            observation=None, is_cancelled=cancelled,
            cancelled_by_user_id=teacher.id if cancelled else None,
            cancelled_at=stamp if cancelled else None,
            cancellation_reason="Anul·lació de prova" if cancelled else None,
            idempotency_key=str(uuid4()),
        )

    with Session() as db:
        teacher = User(email="docent@example.com", role="TEACHER",
                       first_name="Docent", last_name="Autoritzat",
                       password_hash="hash", is_active=True,
                       must_change_password=False, session_version=1)
        other_teacher = User(email="altre@example.com", role="TEACHER",
                             first_name="Docent", last_name="Extern",
                             password_hash="hash", is_active=True,
                             must_change_password=False, session_version=1)
        group = Group(name="Primer", academic_year="2026-2027")
        empty_group = Group(name="Buit", academic_year="2026-2027")
        foreign_group = Group(name="Alié", academic_year="2026-2027")
        settings = SystemSettings(id=1, current_academic_year="2026-2027",
                                  initial_karma=50, ranking_mode="DISABLED")
        plus = KarmaBehavior(name="Prova positiva", type="POSITIVE", points=10, is_active=True)
        minus = KarmaBehavior(name="Prova negativa", type="NEGATIVE", points=-3, is_active=True)
        db.add_all([teacher, other_teacher, group, empty_group, foreign_group, settings, plus, minus,
                    KarmaLevel(name="Inicial", min_points=None, max_points=None, visual_indicator="⭐")])
        db.flush()
        db.add_all([
            TeachingAssignment(teacher_user_id=teacher.id, group_id=group.id, is_active=True),
            TeachingAssignment(teacher_user_id=teacher.id, group_id=empty_group.id, is_active=True),
        ])
        first = Student(first_name="Alumno", last_name="Primer")
        second = Student(first_name="Alumno", last_name="Segon")
        inactive = Student(first_name="Alumno", last_name="Inactiu")
        db.add_all([first, second, inactive])
        db.flush()
        e1 = Enrollment(student_id=first.id, group_id=group.id, alias="AguilaReial",
                        initial_karma=50, is_active=True)
        e2 = Enrollment(student_id=second.id, group_id=group.id, alias="LlopIberic",
                        initial_karma=50, is_active=True)
        e3 = Enrollment(student_id=inactive.id, group_id=group.id, alias="GuineuArtica",
                        initial_karma=50, is_active=False)
        db.add_all([e1, e2, e3])
        db.flush()
        db.add_all([
            create_transaction(e1.id, plus.id, 10),
            create_transaction(e1.id, minus.id, -3),
            create_transaction(e2.id, plus.id, 10),
            create_transaction(e2.id, plus.id, 10, cancelled=True),
            create_transaction(e3.id, plus.id, 10),
        ])
        ids = (teacher.id, other_teacher.id, group.id, empty_group.id, foreign_group.id)
        db.commit()
    yield ids
    engine.dispose()


def test_real_totals_exclude_cancelled_and_inactive(populated_group):
    """Los totales excluyen anulaciones y matrículas inactivas."""
    from app.services.teacher_group_summary_service import get_teacher_group_summary
    teacher_id, _, group_id, _, _ = populated_group
    summary = get_teacher_group_summary(group_id, teacher_id)
    assert summary.active_students == 2
    assert summary.total_initial_karma == 100
    assert summary.total_current_karma == 117  # 50+10-3 y 50+10
    assert summary.average_current_karma == 58.5
    assert summary.minimum_current_karma == 57
    assert summary.maximum_current_karma == 60
    assert summary.positive_movements == 2
    assert summary.negative_movements == 1
    assert summary.cancelled_movements == 1


def test_empty_authorized_group(populated_group):
    """Se puede consultar un grupo autorizado sin alumnado."""
    from app.services.teacher_group_summary_service import get_teacher_group_summary
    teacher_id, _, _, empty_id, _ = populated_group
    summary = get_teacher_group_summary(empty_id, teacher_id)
    assert summary.active_students == 0
    assert summary.total_current_karma == 0
    assert summary.average_current_karma is None
    assert summary.minimum_current_karma is None
    assert summary.maximum_current_karma is None
    assert summary.positive_movements == 0


def test_teacher_cannot_read_foreign_group(populated_group):
    """Un docente no puede consultar el resumen de otro grupo."""
    from app.services.teacher_group_summary_service import get_teacher_group_summary
    teacher_id, other_id, group_id, _, foreign_id = populated_group
    with pytest.raises(TeacherGroupNotAvailableError):
        get_teacher_group_summary(foreign_id, teacher_id)
    with pytest.raises(TeacherGroupNotAvailableError):
        get_teacher_group_summary(group_id, other_id)


def test_period_filters_use_occurrence_date_not_registration_date(populated_group):
    """El filtro de periodo utiliza la fecha de la conducta."""
    from datetime import date
    from app.services.teacher_group_summary_service import get_teacher_group_summary

    teacher_id, _, group_id, _, _ = populated_group
    oct23 = get_teacher_group_summary(
        group_id, teacher_id, date(2026, 10, 23), date(2026, 10, 23)
    )
    assert oct23.positive_movements == 2
    assert oct23.negative_movements == 1
    assert oct23.cancelled_movements == 1
    assert oct23.total_current_karma == 117
    assert [(item.behavior_name, item.occurrences) for item in oct23.frequent_behaviors] == [
        ("Prova positiva", 2), ("Prova negativa", 1)
    ]

    september = get_teacher_group_summary(
        group_id, teacher_id, date(2026, 9, 1), date(2026, 9, 30)
    )
    assert september.positive_movements == 0
    assert september.negative_movements == 0
    assert september.cancelled_movements == 0
    assert september.frequent_behaviors == []
    # Los saldos son los actuales y no dependen del filtro de movimientos.
    assert september.total_current_karma == 117
    assert september.level_distribution[0].students == 2


def test_summary_open_date_ranges_and_empty_period(populated_group):
    """Se admiten periodos abiertos y periodos sin movimientos."""
    from datetime import date
    from app.services.teacher_group_summary_service import get_teacher_group_summary

    teacher_id, _, group_id, _, _ = populated_group
    before = get_teacher_group_summary(group_id, teacher_id, end_date=date(2026, 10, 22))
    after = get_teacher_group_summary(group_id, teacher_id, start_date=date(2026, 10, 24))
    assert before.positive_movements == after.negative_movements == 0
    assert before.period_end == "2026-10-22"
    assert after.period_start == "2026-10-24"
    assert before.frequent_behaviors == []
