"""Pruebas de restablecimiento administrativo de la contraseña y revocación de sesiones anteriores.

Pruebas aisladas del restablecimiento administrativo de CU14.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU14, RF37, RF38, BR21"""
import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker

import app.models
from app.db.base import Base
from app.models import User, AuditLog
from app.security.passwords import hash_password, verify_password
from app.services import password_reset_service as reset
from app.services.user_management import UserConflictError, UserNotFoundError


@pytest.fixture
def db_setup(tmp_path, monkeypatch):
    """Prepara el escenario de restablecimiento administrativo de la contraseña y revocación de sesiones anteriores."""
    engine = create_engine(f"sqlite:///{tmp_path / 'cu14.db'}")
    @event.listens_for(engine, "connect")
    def foreign_keys(conn, _):
        """Habilita las claves foráneas en la conexión SQLite de prueba."""
        conn.execute("PRAGMA foreign_keys=ON")
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine, expire_on_commit=False)
    monkeypatch.setattr(reset, "SessionLocal", TestSession)
    with TestSession() as db:
        admin = User(email="admin@example.com", password_hash=hash_password("OldExamplePassword123!"),
                     role="ADMINISTRATOR", first_name="Admin", last_name="Test",
                     is_active=True, must_change_password=False, session_version=1)
        teacher = User(email="teacher@example.com", password_hash=hash_password("OldExamplePassword123!"),
                       role="TEACHER", first_name="Teacher", last_name="Test",
                       is_active=True, must_change_password=False, session_version=1)
        db.add_all([admin, teacher])
        db.commit()
        ids = (admin.id, teacher.id)
    yield TestSession, *ids
    engine.dispose()


def test_reset_rotates_secret_and_audits_without_leak(db_setup):
    """El restablecimiento rota el secreto y audita la operación sin exponerlo."""
    Session, admin_id, teacher_id = db_setup
    result = reset.reset_user_password(
        user_id=teacher_id, administrator_id=admin_id, expected_is_active=True
    )
    assert len(result.temporary_password) == 24
    with Session() as db:
        target = db.get(User, teacher_id)
        assert target.session_version == 2
        assert target.must_change_password is True
        assert verify_password(result.temporary_password, target.password_hash)
        assert not verify_password("OldExamplePassword123!", target.password_hash)
        audit = db.scalar(select(AuditLog).where(AuditLog.action == "UPDATE"))
        assert audit.user_id == admin_id
        assert result.temporary_password not in str(audit.old_values)
        assert result.temporary_password not in str(audit.new_values)


def test_reset_rejects_self_inactive_stale_and_missing(db_setup):
    """Se rechazan el restablecimiento propio, la cuenta inactiva, el estado obsoleto y el destino inexistente."""
    Session, admin_id, teacher_id = db_setup
    with pytest.raises(UserConflictError):
        reset.reset_user_password(user_id=admin_id, administrator_id=admin_id, expected_is_active=True)
    with pytest.raises(UserConflictError):
        reset.reset_user_password(user_id=teacher_id, administrator_id=admin_id, expected_is_active=False)
    with pytest.raises(UserNotFoundError):
        reset.reset_user_password(user_id=999999, administrator_id=admin_id, expected_is_active=True)
    with Session() as db:
        db.get(User, teacher_id).is_active = False
        db.commit()
    with pytest.raises(UserConflictError):
        reset.reset_user_password(user_id=teacher_id, administrator_id=admin_id, expected_is_active=False)
