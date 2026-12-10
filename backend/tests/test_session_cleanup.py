"""Pruebas de selección y limpieza de sesiones caducadas según el periodo de retención.

Pruebas de limpieza en una base SQLite temporal con las migraciones reales.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RNF04"""

from sqlalchemy import func, select

from app.models import UserSession
from app.security.session_cookie import SESSION_ABSOLUTE_SECONDS
from app.services.session_cleanup_service import cleanup_expired_sessions
from app.services.session_service import create_user_session, revoke_user_session
from tests.test_session_service import session_db

DAY = 86_400


def test_cleanup_dry_run_and_selective_removal(session_db):
    """La simulación cuenta las sesiones y la ejecución elimina solo las seleccionadas."""
    factory, user_id = session_db
    now = 1_800_000_000
    cutoff = now - 7 * DAY

    with factory() as db:
        old = create_user_session(
            db, user_id=user_id, now=now - SESSION_ABSOLUTE_SECONDS - 8 * DAY
        )
        recent_expired = create_user_session(
            db, user_id=user_id, now=now - SESSION_ABSOLUTE_SECONDS - 6 * DAY
        )
        current = create_user_session(db, user_id=user_id, now=now)
        revoked_current = create_user_session(db, user_id=user_id, now=now - 100)
        assert revoke_user_session(
            db, user_id=user_id, secret=revoked_current.secret, now=now
        )
        db.commit()

    with factory() as db:
        assert cleanup_expired_sessions(db, cutoff=cutoff) == 1
        assert db.scalar(select(func.count(UserSession.id))) == 4
        assert cleanup_expired_sessions(db, cutoff=cutoff, apply=True) == 1
        db.commit()

    with factory() as db:
        rows = db.scalars(select(UserSession)).all()
        assert len(rows) == 3
        assert cleanup_expired_sessions(db, cutoff=cutoff) == 0
        assert all(row.created_at != old.issued_at for row in rows)
        assert any(row.created_at == recent_expired.issued_at for row in rows)
        assert any(row.created_at == current.issued_at for row in rows)
        assert any(row.created_at == revoked_current.issued_at and row.revoked_at for row in rows)


def test_cleanup_cutoff_is_inclusive_and_idempotent(session_db):
    """El límite temporal es inclusivo y repetir la limpieza es idempotente."""
    factory, user_id = session_db
    now = 1_800_000_000
    cutoff = now - 7 * DAY

    with factory() as db:
        create_user_session(
            db, user_id=user_id, now=cutoff - SESSION_ABSOLUTE_SECONDS
        )
        create_user_session(
            db, user_id=user_id, now=cutoff - SESSION_ABSOLUTE_SECONDS + 1
        )
        db.commit()

    with factory() as db:
        assert cleanup_expired_sessions(db, cutoff=cutoff, apply=True) == 1
        db.commit()
        assert cleanup_expired_sessions(db, cutoff=cutoff, apply=True) == 0
        db.commit()
        assert db.scalar(select(func.count(UserSession.id))) == 1
