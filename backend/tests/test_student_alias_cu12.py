"""Pruebas de vinculación de cuenta, consulta del karma propio y modificación del alias de la matrícula activa.

CU12: pruebas HTTP con SQLite aislada y sin datos reales.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | Anexo IV | CU11, CU12, CU16, RF16, RF17, RF28, RF29, RF30, BR08, BR15, BR16"""
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker

import app.models
from app.api.dependencies import get_authenticated_user, get_db
from app.db.base import Base
from app.main import app
from app.models import AuditLog, Enrollment, Group, KarmaLevel, Student, SystemSettings, User


@pytest.fixture
def context(tmp_path):
    """Prepara el escenario de vinculación de cuenta, consulta del karma propio y modificación del alias de la matrícula activa."""
    engine = create_engine(f"sqlite:///{tmp_path / 'cu12.sqlite'}")
    @event.listens_for(engine, "connect")
    def config(dbapi, _):
        """Preparación del escenario de vinculación de cuenta, consulta del karma propio y modificación del alias de la matrícula activa."""
        dbapi.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    SessionTest = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    with SessionTest() as db:
        own_user = User(email="student-cu12@example.com", first_name="Alumno", last_name="Prova",
                        password_hash="dummy", role="STUDENT", is_active=True,
                        must_change_password=False, session_version=1)
        another_user = User(email="another-cu12@example.com", first_name="Altra", last_name="Prova",
                            password_hash="dummy", role="STUDENT", is_active=True,
                            must_change_password=False, session_version=1)
        teacher = User(email="teacher-cu12@example.com", first_name="Docent", last_name="Prova",
                       password_hash="dummy", role="TEACHER", is_active=True,
                       must_change_password=False, session_version=1)
        db.add_all([own_user, another_user, teacher])
        db.flush()
        own = Student(first_name="Alumno", last_name="Prova", user_id=own_user.id)
        another = Student(first_name="Altra", last_name="Prova", user_id=another_user.id)
        group = Group(name="1FPGB-A", academic_year="2026-2027")
        db.add_all([own, another, group])
        db.flush()
        first = Enrollment(student_id=own.id, group_id=group.id, alias="TIGRE01", initial_karma=100, is_active=True)
        second = Enrollment(student_id=another.id, group_id=group.id, alias="PANDA02", initial_karma=100, is_active=True)
        db.add_all([first, second, SystemSettings(id=1, current_academic_year="2026-2027",
                                                    initial_karma=100, ranking_mode="PSEUDONYMIZED"),
                    KarmaLevel(name="Inicial", min_points=None, max_points=None,
                               visual_indicator="⭐")])
        db.commit()
        ids = SimpleNamespace(student=own_user.id, teacher=teacher.id, enrollment=first.id)

    def get_test_db():
        """Preparación del escenario de vinculación de cuenta, consulta del karma propio y modificación del alias de la matrícula activa."""
        with SessionTest() as session:
            yield session

    def assume_role(role, user_id):
        """Preparación del escenario de vinculación de cuenta, consulta del karma propio y modificación del alias de la matrícula activa."""
        app.dependency_overrides[get_authenticated_user] = lambda: SimpleNamespace(
            id=user_id, role=role, is_active=True, must_change_password=False
        )

    app.dependency_overrides[get_db] = get_test_db
    assume_role("STUDENT", ids.student)
    try:
        with TestClient(app) as client:
            yield SimpleNamespace(client=client, db=SessionTest, ids=ids, assume_role=assume_role)
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


URL = "/api/student/me/alias"
HEADERS = {"X-Karma-Request": "1"}


def submit(c, value, previous="TIGRE01", headers=None):
    """Envía la petición de cambio de alias del escenario."""
    return c.client.patch(URL, headers=HEADERS if headers is None else headers,
                          json={"expected_alias": previous, "alias": value})


def test_change_alias_keeps_history_and_audits(context):
    """Cambiar el alias conserva el historial y registra auditoría."""
    c = context
    response = submit(c, "LLOP03")
    assert response.status_code == 200, response.text
    assert response.json() == {"alias": "LLOP03", "changed": True}
    with c.db() as db:
        row = db.get(Enrollment, c.ids.enrollment)
        assert row.alias == "LLOP03" and row.initial_karma == 100
        logs = db.scalars(select(AuditLog).where(AuditLog.entity_type == "Enrollment")).all()
        assert len(logs) == 1
        assert logs[0].user_id == c.ids.student
        assert logs[0].old_values == {"alias": "TIGRE01"}
        assert logs[0].new_values == {"alias": "LLOP03"}
    assert c.client.get("/api/student/me/karma-summary").json()["alias"] == "LLOP03"


def test_duplicate_alias_is_rejected_without_audit(context):
    """Se rechaza un alias duplicado sin crear auditoría."""
    c = context
    response = submit(c, "panda02")
    assert response.status_code == 409, response.text
    with c.db() as db:
        assert db.get(Enrollment, c.ids.enrollment).alias == "TIGRE01"
        assert db.scalars(select(AuditLog)).all() == []


@pytest.mark.parametrize("value", ["AB", "espai blanc", "ÀGUILA", "a" * 21, "--"])
def test_invalid_alias_is_rejected(context, value):
    """Se rechazan los alias con formato inválido."""
    assert submit(context, value).status_code == 422


def test_outdated_snapshot_rejected(context):
    """Una instantánea desactualizada impide sobrescribir el alias."""
    c = context
    assert submit(c, "LLOP03").status_code == 200
    assert submit(c, "OSBRU", "TIGRE01").status_code == 409


def test_same_alias_does_not_create_audit(context):
    """Enviar el mismo alias no genera auditoría."""
    assert submit(context, "TIGRE01").json() == {"alias": "TIGRE01", "changed": False}
    with context.db() as db:
        assert db.scalars(select(AuditLog)).all() == []


def test_teacher_forbidden(context):
    """La operación personal de cambio de alias rechaza al profesorado."""
    context.assume_role("TEACHER", context.ids.teacher)
    assert submit(context, "LLOP03").status_code == 403


def test_requires_csrf_header(context):
    """La petición exige la cabecera de protección de origen."""
    assert submit(context, "LLOP03", headers={}).status_code == 403


def test_inactive_enrollment_rejected(context):
    """Una matrícula inactiva no admite el cambio."""
    with context.db() as db:
        db.get(Enrollment, context.ids.enrollment).is_active = False
        db.commit()
    assert submit(context, "LLOP03").status_code == 404
