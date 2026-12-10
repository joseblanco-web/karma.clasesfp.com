"""Pruebas de cuenta de acceso, rol, estado y operaciones de administración.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU14, RF03, BR01, RNF04"""


import pytest

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker

import app.models
from app.db.base import Base
from app.models import User, AuditLog
from app.schemas.user import UserUpdateRequest
from app.security.passwords import hash_password
from app.services import user_management


@pytest.fixture
def isolated_db(tmp_path, monkeypatch):
    """Crea una base de datos SQLite temporal."""

    db_path = tmp_path / "karma_test.db"
    engine = create_engine(f"sqlite:///{db_path}")

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _):
        """Habilita las claves foráneas en la conexión SQLite de prueba."""
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    # Solo para pruebas: nunca sobre la BD real.
    Base.metadata.create_all(engine)

    TestSession = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    # El servicio utilizará la BD temporal.
    monkeypatch.setattr(
        user_management,
        "SessionLocal",
        TestSession,
    )

    password_hash = hash_password(
        "ContrasenaFicticia2026!"
    )

    with TestSession() as db:
        admin = User(
            email="admin@example.com",
            password_hash=password_hash,
            role="ADMINISTRATOR",
            first_name="Administrador",
            last_name="Prueba",
            is_active=True,
            must_change_password=False,
            session_version=1,
        )

        teacher = User(
            email="teacher@example.com",
            password_hash=password_hash,
            role="TEACHER",
            first_name="Profesor",
            last_name="Prueba",
            is_active=True,
            must_change_password=False,
            session_version=1,
        )

        db.add_all([admin, teacher])
        db.commit()

        admin_id = admin.id
        teacher_id = teacher.id

    yield TestSession, admin_id, teacher_id

    engine.dispose()


def original_snapshot():
    """Preparación del escenario de cuenta de acceso, rol, estado y operaciones de administración."""
    return {
        "email": "teacher@example.com",
        "first_name": "Profesor",
        "last_name": "Prueba",
        "role": "TEACHER",
        "is_active": True,
    }


def test_update_user_and_audit(isolated_db):
    """Una modificación debe generar una auditoría."""

    TestSession, admin_id, teacher_id = isolated_db

    data = UserUpdateRequest(
        expected=original_snapshot(),
        changes={"last_name": "Actualizado"},
    )

    result = user_management.update_user(
        user_id=teacher_id,
        data=data,
        administrator_id=admin_id,
    )

    assert result.last_name == "Actualizado"

    with TestSession() as db:
        audits = db.scalars(
            select(AuditLog).where(
                AuditLog.action == "UPDATE",
                AuditLog.entity_type == "User",
            )
        ).all()

        assert len(audits) == 1
        assert audits[0].old_values == {
            "last_name": "Prueba"
        }
        assert audits[0].new_values == {
            "last_name": "Actualizado"
        }

    # Repetir una actualización con datos antiguos
    # debe producir un conflicto de concurrencia.
    with pytest.raises(
        user_management.UserConflictError
    ):
        user_management.update_user(
            user_id=teacher_id,
            data=data,
            administrator_id=admin_id,
        )


def test_deactivate_and_activate(isolated_db):
    """Cambiar el estado invalida sesiones anteriores."""

    TestSession, admin_id, teacher_id = isolated_db

    inactive = user_management.set_user_active(
        user_id=teacher_id,
        active=False,
        expected_is_active=True,
        administrator_id=admin_id,
    )

    assert inactive.is_active is False

    with TestSession() as db:
        teacher = db.get(User, teacher_id)
        assert teacher.session_version == 2

    active = user_management.set_user_active(
        user_id=teacher_id,
        active=True,
        expected_is_active=False,
        administrator_id=admin_id,
    )

    assert active.is_active is True

    with TestSession() as db:
        teacher = db.get(User, teacher_id)
        assert teacher.session_version == 3

        actions = db.scalars(
            select(AuditLog.action).order_by(AuditLog.id)
        ).all()

        assert actions == [
            "DEACTIVATE",
            "ACTIVATE",
        ]


def test_admin_cannot_deactivate_self(isolated_db):
    """El administrador no puede desactivarse a sí mismo."""

    _, admin_id, _ = isolated_db

    with pytest.raises(
        user_management.UserConflictError
    ):
        user_management.set_user_active(
            user_id=admin_id,
            active=False,
            expected_is_active=True,
            administrator_id=admin_id,
        )


def test_noop_does_not_create_audit(isolated_db):
    """Guardar sin cambios no genera auditoría."""

    TestSession, admin_id, teacher_id = isolated_db

    data = UserUpdateRequest(
        expected=original_snapshot(),
        changes={"last_name": "Prueba"},
    )

    result = user_management.update_user(
        user_id=teacher_id,
        data=data,
        administrator_id=admin_id,
    )

    assert result.last_name == "Prueba"

    with TestSession() as db:
        assert db.scalars(
            select(AuditLog)
        ).all() == []
