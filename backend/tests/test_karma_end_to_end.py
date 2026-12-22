"""Pruebas de registro y anulación de movimientos con autoría, fechas y puntuación histórica.

Pruebas HTTP sobre una SQLite temporal con las migraciones reales.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | Anexo IV | CU05, CU06, RF07, RF08, RF09, RF18, RF19, RF20, BR09, BR10, BR11"""

import importlib.util
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, func, select
from sqlalchemy.orm import sessionmaker

from app.api.dependencies import get_authenticated_user, get_db
from app.main import app
from app.models import (
    AuditLog, Enrollment, Group, KarmaBehavior, KarmaTransaction,
    Student, TeachingAssignment, User,
)
from app.services import (
    karma_cancellation_service,
    karma_query_service,
    karma_transaction_service,
    teacher_group_service,
)

from sqlalchemy.exc import IntegrityError

def apply_migration(engine, versions_dir, revision):
    """Aplica una revisión al motor de la prueba."""
    files = list(versions_dir.glob(f"{revision}_*.py"))
    assert len(files) == 1, f"No se encuentra una única migración {revision}"

    path = files[0]
    spec = importlib.util.spec_from_file_location(
        f"karma_test_migration_{revision}", path
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    with engine.begin() as connection:
        context = MigrationContext.configure(connection)
        with Operations.context(context):
            module.upgrade()


@pytest.fixture
def environment(tmp_path, monkeypatch):
    """No abre ni modifica la base de datos real del proyecto."""
    engine = create_engine(f"sqlite:///{tmp_path / 'karma_test.db'}")

    @event.listens_for(engine, "connect")
    def sqlite_settings(dbapi_connection, _):
        """Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica."""
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.close()

    versions = Path(__file__).resolve().parents[1] / "migrations" / "versions"
    apply_migration(engine, versions, "2e82fc9e090f")
    apply_migration(engine, versions, "0ad20e0575ab")
    apply_migration(engine, versions, "c41e1b2a93d7")
    apply_migration(engine, versions, "8a9b2c3d4e5f")
    apply_migration(engine, versions, "71e8a9f3c524")
    apply_migration(engine, versions, "91d2a6e5f703")

    with engine.connect() as connection:
        trigger_count = connection.exec_driver_sql(
            "SELECT COUNT(*) FROM sqlite_master WHERE type='trigger'"
        ).scalar_one()
        assert trigger_count == 27

    TestSession = sessionmaker(
        bind=engine, autoflush=False, expire_on_commit=False
    )

    for service in (
        karma_transaction_service,
        karma_cancellation_service,
        karma_query_service,
        teacher_group_service,
    ):
        monkeypatch.setattr(service, "SessionLocal", TestSession)

    with TestSession() as db:
        admin = User(
            email="admin-test@example.com", password_hash="dummy",
            role="ADMINISTRATOR", first_name="Admin", last_name="Test",
            is_active=True, must_change_password=False, session_version=1,
        )
        teacher = User(
            email="teacher-test@example.com", password_hash="dummy",
            role="TEACHER", first_name="Docente", last_name="Uno",
            is_active=True, must_change_password=False, session_version=1,
        )
        other_teacher = User(
            email="other-teacher@example.com", password_hash="dummy",
            role="TEACHER", first_name="Docente", last_name="Dos",
            is_active=True, must_change_password=False, session_version=1,
        )
        db.add_all([admin, teacher, other_teacher])
        db.flush()

        group = Group(name="1FPGB-A", academic_year="2026-2027")
        other_group = Group(name="1FPGB-B", academic_year="2026-2027")
        student = Student(first_name="Ana", last_name="Prueba", nia="TEST-1")
        other_student = Student(first_name="Luis", last_name="Prueba", nia="TEST-2")
        positive = KarmaBehavior(
            name="Colabora con sus compañeros", type="POSITIVE",
            points=6, is_active=True,
        )
        negative = KarmaBehavior(
            name="Distrae a sus compañeros", type="NEGATIVE",
            points=-2, is_active=True,
        )
        db.add_all([
            group, other_group, student, other_student, positive, negative,
        ])
        db.flush()

        enrollment = Enrollment(
            student_id=student.id, group_id=group.id,
            alias="Tigre01", initial_karma=100, is_active=True,
        )
        other_enrollment = Enrollment(
            student_id=other_student.id, group_id=other_group.id,
            alias="Lince02", initial_karma=100, is_active=True,
        )
        db.add_all([
            enrollment, other_enrollment,
            TeachingAssignment(
                teacher_user_id=teacher.id, group_id=group.id, is_active=True,
            ),
            TeachingAssignment(
                teacher_user_id=other_teacher.id,
                group_id=other_group.id, is_active=True,
            ),
        ])
        db.flush()
        ids = SimpleNamespace(
            admin=admin.id,
            teacher=teacher.id,
            other_teacher=other_teacher.id,
            group=group.id,
            other_group=other_group.id,
            enrollment=enrollment.id,
            other_enrollment=other_enrollment.id,
            positive=positive.id,
            negative=negative.id,
        )
        db.commit()

    def override_db():
        """Proporciona la sesión de base de datos del escenario."""
        with TestSession() as db:
            yield db

    def login_as(user_id, role):
        """Autentica la cuenta seleccionada en el cliente de prueba."""
        app.dependency_overrides[get_authenticated_user] = lambda: SimpleNamespace(
            id=user_id, role=role, is_active=True,
            must_change_password=False,
        )

    app.dependency_overrides[get_db] = override_db
    login_as(ids.teacher, "TEACHER")

    try:
        with TestClient(app) as client:
            yield SimpleNamespace(
                client=client, session=TestSession, ids=ids,
                login_as=login_as,
            )
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def movement_payload(ids, behavior_id, key=None, observation="Prueba de clase"):
    """Construye el cuerpo de alta de un movimiento para la matrícula del escenario."""
    return {
        "enrollment_id": ids.enrollment,
        "behavior_id": behavior_id,
        "observation": observation,
        "idempotency_key": key or str(uuid4()),
    }


def test_teacher_sees_only_own_group(environment):
    """Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica."""
    e = environment
    response = e.client.get("/api/teacher/groups")
    assert response.status_code == 200
    assert [g["id"] for g in response.json()] == [e.ids.group]
    assert response.json()[0]["active_students"] == 1

    response = e.client.get(f"/api/teacher/groups/{e.ids.group}/students")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["current_karma"] == 100

    response = e.client.get(
        f"/api/teacher/groups/{e.ids.other_group}/students"
    )
    assert response.status_code == 404


def test_register_retries_do_not_duplicate_movements(environment):
    """Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica."""
    e = environment
    payload = movement_payload(e.ids, e.ids.positive)
    url = "/api/teacher/karma-transactions"
    headers = {"X-Karma-Request": "1"}

    first = e.client.post(url, json=payload, headers=headers)
    assert first.status_code == 201, first.text
    assert first.json()["points_applied"] == 6

    retry = e.client.post(url, json=payload, headers=headers)
    assert retry.status_code == 200, retry.text
    assert retry.json()["id"] == first.json()["id"]

    different = dict(payload, observation="Otra observación")
    conflict = e.client.post(url, json=different, headers=headers)
    assert conflict.status_code == 409

    with e.session() as db:
        assert db.scalar(select(func.count()).select_from(KarmaTransaction)) == 1
        assert db.scalar(
            select(func.count()).select_from(AuditLog).where(
                AuditLog.entity_type == "KarmaTransaction",
                AuditLog.action == "CREATE",
            )
        ) == 1


def test_balance_snapshot_and_history(environment):
    """Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica."""
    e = environment
    for behavior_id in (e.ids.positive, e.ids.negative):
        response = e.client.post(
            "/api/teacher/karma-transactions",
            json=movement_payload(e.ids, behavior_id),
            headers={"X-Karma-Request": "1"},
        )
        assert response.status_code == 201, response.text

    with e.session() as db:
        positive = db.get(KarmaBehavior, e.ids.positive)
        positive.points = 12  # El histórico debe conservar +6.
        db.commit()

    summary = e.client.get(
        f"/api/teacher/enrollments/{e.ids.enrollment}/karma-summary"
    )
    assert summary.status_code == 200
    assert summary.json()["net_points"] == 4
    assert summary.json()["current_karma"] == 104
    assert summary.json()["valid_movements"] == 2

    history = e.client.get(
        f"/api/teacher/enrollments/{e.ids.enrollment}/karma-transactions"
    )
    assert history.status_code == 200
    assert history.json()["total"] == 2
    assert sorted(i["points_applied"] for i in history.json()["items"]) == [-2, 6]

    students = e.client.get(f"/api/teacher/groups/{e.ids.group}/students")
    assert students.json()[0]["current_karma"] == 104


def test_cancellation_updates_balance_only_once(environment):
    """Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica."""
    e = environment
    response = e.client.post(
        "/api/teacher/karma-transactions",
        json=movement_payload(e.ids, e.ids.negative),
        headers={"X-Karma-Request": "1"},
    )
    assert response.status_code == 201, response.text
    transaction_id = response.json()["id"]
    cancel_url = f"/api/teacher/karma-transactions/{transaction_id}/cancel"

    cancelled = e.client.post(
        cancel_url,
        json={"reason": "Anotación introducida por error"},
        headers={"X-Karma-Request": "1"},
    )
    assert cancelled.status_code == 200, cancelled.text
    assert cancelled.json()["is_cancelled"] is True
    assert cancelled.json()["points_applied"] == -2

    second = e.client.post(
        cancel_url,
        json={"reason": "Anotación introducida por error"},
        headers={"X-Karma-Request": "1"},
    )
    assert second.status_code == 409

    summary = e.client.get(
        f"/api/teacher/enrollments/{e.ids.enrollment}/karma-summary"
    )
    assert summary.json()["current_karma"] == 100
    assert summary.json()["cancelled_movements"] == 1

    with e.session() as db:
        assert db.scalar(
            select(func.count()).select_from(AuditLog).where(
                AuditLog.entity_type == "KarmaTransaction",
                AuditLog.action == "CANCEL",
            )
        ) == 1


def test_teacher_cannot_register_in_other_group(environment):
    """Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica."""
    e = environment
    payload = movement_payload(e.ids, e.ids.positive)
    payload["enrollment_id"] = e.ids.other_enrollment
    response = e.client.post(
        "/api/teacher/karma-transactions",
        json=payload,
        headers={"X-Karma-Request": "1"},
    )
    assert response.status_code == 403

    summary = e.client.get(
        f"/api/teacher/enrollments/{e.ids.other_enrollment}/karma-summary"
    )
    assert summary.status_code == 404

    with e.session() as db:
        assert db.scalar(select(func.count()).select_from(KarmaTransaction)) == 0


def test_admin_sees_reports_but_cannot_register_karma(environment):
    """Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica."""
    e = environment
    e.login_as(e.ids.admin, "ADMINISTRATOR")

    assert e.client.get("/api/admin/karma-transactions").status_code == 200
    assert e.client.get("/api/admin/audit-logs").status_code == 200
    assert e.client.get(
        f"/api/admin/enrollments/{e.ids.enrollment}/karma-summary"
    ).status_code == 200

    response = e.client.post(
        "/api/teacher/karma-transactions",
        json=movement_payload(e.ids, e.ids.positive),
        headers={"X-Karma-Request": "1"},
    )
    assert response.status_code == 403
    assert e.client.get("/api/teacher/groups").status_code == 403


def test_inactive_teacher_blocked_even_if_session_is_mocked(environment):
    """Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica."""
    e = environment
    with e.session() as db:
        teacher = db.get(User, e.ids.teacher)
        teacher.is_active = False
        db.commit()

    response = e.client.post(
        "/api/teacher/karma-transactions",
        json=movement_payload(e.ids, e.ids.positive),
        headers={"X-Karma-Request": "1"},
    )
    assert response.status_code == 403
    assert e.client.get("/api/teacher/groups").json() == []


def test_karma_write_requires_request_protection(environment):
    """La API rechaza escrituras sin protección de origen."""

    e = environment

    payload = movement_payload(
        e.ids,
        e.ids.positive,
    )

    url = "/api/teacher/karma-transactions"

    # Falta la cabecera obligatoria.
    response = e.client.post(
        url,
        json=payload,
    )

    assert response.status_code == 403

    # Petición identificada como procedente
    # de otro sitio.
    response = e.client.post(
        url,
        json=payload,
        headers={
            "X-Karma-Request": "1",
            "Sec-Fetch-Site": "cross-site",
        },
    )

    assert response.status_code == 403

    with e.session() as db:
        assert db.scalar(
            select(func.count())
            .select_from(KarmaTransaction)
        ) == 0


def test_other_teacher_cannot_cancel_transaction(environment):
    """Un profesor de otro grupo no puede anular."""

    e = environment

    response = e.client.post(
        "/api/teacher/karma-transactions",
        json=movement_payload(
            e.ids,
            e.ids.positive,
        ),
        headers={"X-Karma-Request": "1"},
    )

    assert response.status_code == 201

    transaction_id = response.json()["id"]

    # Cambiar a un profesor que solo está
    # asignado a otro grupo.
    e.login_as(
        e.ids.other_teacher,
        "TEACHER",
    )

    response = e.client.post(
        (
            "/api/teacher/karma-transactions/"
            f"{transaction_id}/cancel"
        ),
        json={
            "reason": "Intento de anulación no autorizado",
        },
        headers={"X-Karma-Request": "1"},
    )

    assert response.status_code == 404

    with e.session() as db:
        transaction = db.get(
            KarmaTransaction,
            transaction_id,
        )

        assert transaction.is_cancelled is False

        cancellations = db.scalar(
            select(func.count())
            .select_from(AuditLog)
            .where(
                AuditLog.action == "CANCEL",
                AuditLog.entity_type
                == "KarmaTransaction",
            )
        )

        assert cancellations == 0


def test_database_protects_original_karma_transaction(
    environment,
):
    """SQLite impide alterar o borrar movimientos."""

    e = environment

    response = e.client.post(
        "/api/teacher/karma-transactions",
        json=movement_payload(
            e.ids,
            e.ids.positive,
        ),
        headers={"X-Karma-Request": "1"},
    )

    assert response.status_code == 201

    transaction_id = response.json()["id"]

    with e.session() as db:
        transaction = db.get(
            KarmaTransaction,
            transaction_id,
        )

        # Intentar falsificar los puntos originales.
        transaction.points_applied = 999

        with pytest.raises(IntegrityError):
            db.commit()

        db.rollback()

        # Intentar eliminar físicamente el movimiento.
        transaction = db.get(
            KarmaTransaction,
            transaction_id,
        )

        db.delete(transaction)

        with pytest.raises(IntegrityError):
            db.commit()

        db.rollback()

    # Confirmar que el original permanece intacto.
    with e.session() as db:
        transaction = db.get(
            KarmaTransaction,
            transaction_id,
        )

        assert transaction is not None
        assert transaction.points_applied == 6
        assert transaction.is_cancelled is False


def test_audit_log_is_append_only(environment):
    """SQLite impide modificar y eliminar auditorías."""

    e = environment

    response = e.client.post(
        "/api/teacher/karma-transactions",
        json=movement_payload(
            e.ids,
            e.ids.positive,
        ),
        headers={"X-Karma-Request": "1"},
    )

    assert response.status_code == 201

    with e.session() as db:
        audit = db.scalar(
            select(AuditLog).where(
                AuditLog.action == "CREATE",
                AuditLog.entity_type
                == "KarmaTransaction",
            )
        )

        assert audit is not None

        audit_id = audit.id

        # Intentar alterar un registro de auditoría.
        audit.action = "UPDATE"

        with pytest.raises(IntegrityError):
            db.commit()

        db.rollback()

        # Intentar eliminarlo.
        audit = db.get(AuditLog, audit_id)

        db.delete(audit)

        with pytest.raises(IntegrityError):
            db.commit()

        db.rollback()

    # Verificar que la auditoría original permanece.
    with e.session() as db:
        audit = db.get(AuditLog, audit_id)

        assert audit is not None
        assert audit.action == "CREATE"
