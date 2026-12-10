"""Pruebas de sesiones independientes por dispositivo, caducidad y revocación.

Pruebas aisladas del servicio de sesiones revocables.

Ejecuta las TRES migraciones sobre una SQLite temporal; nunca abre la BD real.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU01, CU02, RF01, RF35, RNF04"""

from pathlib import Path

import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker

from app.models import User, UserSession
from app.security.session_cookie import SESSION_ABSOLUTE_SECONDS
from app.services.session_service import (
    create_user_session,
    get_valid_user_session,
    revoke_user_session,
)
from tests.test_karma_end_to_end import apply_migration


@pytest.fixture
def session_db(tmp_path):
    """Prepara el escenario de sesiones independientes por dispositivo, caducidad y revocación."""
    engine = create_engine(f"sqlite:///{tmp_path / 'test_sessions.db'}")

    @event.listens_for(engine, "connect")
    def enable_sqlite_constraints(connection, _):
        """Preparación del escenario de sesiones independientes por dispositivo, caducidad y revocación."""
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    versions = Path(__file__).resolve().parents[1] / "migrations" / "versions"
    for revision in (
        "2e82fc9e090f", "0ad20e0575ab", "c41e1b2a93d7",
    ):
        apply_migration(engine, versions, revision)

    SessionFactory = sessionmaker(bind=engine, expire_on_commit=False)
    with SessionFactory() as db:
        user = User(
            email="sessions-test@example.com",
            password_hash="test-hash",
            role="TEACHER",
            first_name="Prueba",
            last_name="Sesiones",
            is_active=True,
            must_change_password=False,
            session_version=1,
        )
        db.add(user)
        db.commit()
        user_id = user.id

    try:
        yield SessionFactory, user_id
    finally:
        engine.dispose()


def test_two_independent_sessions_selective_revocation(session_db):
    """Dos sesiones admiten revocación independiente."""
    factory, user_id = session_db
    with factory() as db:
        first = create_user_session(db, user_id=user_id)
        second = create_user_session(db, user_id=user_id)
        db.commit()

        rows = db.scalars(select(UserSession)).all()
        assert len(rows) == 2
        assert rows[0].token_hash != rows[1].token_hash
        assert all(len(row.token_hash) == 64 for row in rows)
        assert all(first.secret != row.token_hash for row in rows)

        assert get_valid_user_session(
            db, user_id=user_id, secret=first.secret, issued_at=first.issued_at
        ) is not None
        assert get_valid_user_session(
            db, user_id=user_id, secret=second.secret, issued_at=second.issued_at
        ) is not None

        assert revoke_user_session(db, user_id=user_id, secret=first.secret)
        db.commit()
        assert get_valid_user_session(
            db, user_id=user_id, secret=first.secret, issued_at=first.issued_at
        ) is None
        assert get_valid_user_session(
            db, user_id=user_id, secret=second.secret, issued_at=second.issued_at
        ) is not None
        assert not revoke_user_session(db, user_id=user_id, secret=first.secret)


def test_expiry_ownership_and_false_secrets(session_db):
    """La validación comprueba caducidad, titularidad y secreto."""
    factory, user_id = session_db
    now = 1_750_000_000
    with factory() as db:
        issued = create_user_session(db, user_id=user_id, now=now)
        db.commit()
        common = dict(
            db=db,
            user_id=user_id,
            secret=issued.secret,
            issued_at=issued.issued_at,
        )
        assert get_valid_user_session(**common, now=now + SESSION_ABSOLUTE_SECONDS - 1)
        assert get_valid_user_session(**common, now=now + SESSION_ABSOLUTE_SECONDS) is None
        assert get_valid_user_session(**{**common, "user_id": user_id + 1}, now=now) is None
        assert get_valid_user_session(**{**common, "secret": "x" * 43}, now=now) is None
        assert get_valid_user_session(**{**common, "issued_at": now - 1}, now=now) is None


def test_uncommitted_session_is_rolled_back(session_db):
    """La reversión de la transacción descarta la sesión sin confirmar."""
    factory, user_id = session_db
    with factory() as db:
        issued = create_user_session(db, user_id=user_id)
        db.rollback()

    with factory() as db:
        assert db.scalars(select(UserSession)).all() == []
        assert get_valid_user_session(
            db, user_id=user_id, secret=issued.secret, issued_at=issued.issued_at
        ) is None
