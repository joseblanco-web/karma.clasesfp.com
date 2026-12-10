"""Pruebas de sesiones independientes por dispositivo, caducidad y revocación.

Integración real de sesiones revocables entre distintos clientes HTTP.

Reutiliza la SQLite temporal con las migraciones Alembic del proyecto.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU01, CU02, RF01, RF35, RNF04"""

from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.main import app
from app.models import UserSession
from app.security.session_cookie import SESSION_COOKIE_NAME, read_session
from tests.test_auth_sessions import HEADERS, login, real_auth
from tests.test_karma_end_to_end import environment


def test_logout_revokes_replay_but_preserves_other_device(real_auth):
    """Cerrar una sesión impide reutilizar su cookie y conserva las de otros dispositivos."""
    env = real_auth
    browser_a = env.client
    with TestClient(app) as browser_b:
        assert login(browser_a).status_code == 200
        cookie_a = browser_a.cookies.get(SESSION_COOKIE_NAME)
        assert cookie_a
        assert login(browser_b).status_code == 200
        cookie_b = browser_b.cookies.get(SESSION_COOKIE_NAME)
        assert cookie_b and cookie_b != cookie_a

        assert browser_a.get("/api/auth/me").status_code == 200
        assert browser_b.get("/api/auth/me").status_code == 200

        response = browser_a.post("/api/auth/logout", headers=HEADERS)
        assert response.status_code == 204
        assert browser_a.get("/api/auth/me").status_code == 401
        assert browser_b.get("/api/auth/me").status_code == 200

        # Aunque se robe y se vuelva a presentar la cookie original,
        # ya no tiene acceso por estar revocada la sesión en SQLite.
        browser_a.cookies.set(SESSION_COOKIE_NAME, cookie_a, path="/api")
        assert browser_a.get("/api/auth/me").status_code == 401
        assert browser_b.get("/api/auth/me").status_code == 200

        with env.session() as db:
            rows = db.scalars(select(UserSession).order_by(UserSession.id)).all()
            assert len(rows) == 2
            assert sum(row.revoked_at is not None for row in rows) == 1


def test_change_password_invalidates_second_device(real_auth):
    """Cambiar la contraseña invalida también el segundo dispositivo."""
    env = real_auth
    browser_a = env.client
    with TestClient(app) as browser_b:
        assert login(browser_a).status_code == 200
        assert login(browser_b).status_code == 200
        old_b = browser_b.cookies.get(SESSION_COOKIE_NAME)
        assert old_b

        response = browser_a.post(
            "/api/auth/change-password",
            headers=HEADERS,
            json={
                "current_password": "ClaveDePrueba-2026!",
                "new_password": "NuevaClaveDePrueba-2026!",
                "confirm_password": "NuevaClaveDePrueba-2026!",
            },
        )
        assert response.status_code == 200, response.text
        assert browser_a.get("/api/auth/me").status_code == 200
        assert browser_b.get("/api/auth/me").status_code == 401

        browser_b.cookies.clear()
        browser_b.cookies.set(SESSION_COOKIE_NAME, old_b, path="/api")
        assert browser_b.get("/api/auth/me").status_code == 401
        assert login(browser_b, password="NuevaClaveDePrueba-2026!").status_code == 200


def test_legacy_cookie_without_individual_secret_is_rejected(real_auth):
    """Se rechaza una cookie antigua sin secreto individual."""
    client = real_auth.client
    from itsdangerous import URLSafeTimedSerializer
    from app.core.config import settings
    from time import time

    now = int(time())
    legacy_signer = URLSafeTimedSerializer(
        secret_key=settings.session_secret.get_secret_value(),
        salt="karma-fpgb-session-v1",
    )
    old_cookie = legacy_signer.dumps({
        "uid": real_auth.ids.teacher,
        "sv": 1,
        "iat": now,
        "seen": now,
    })
    assert read_session(old_cookie) is None
    client.cookies.set(SESSION_COOKIE_NAME, old_cookie, path="/api")
    assert client.get("/api/auth/me").status_code == 401


def test_login_stores_hash_not_plain_secret(real_auth):
    """El inicio de sesión persiste el hash del secreto."""
    env = real_auth
    assert login(env.client).status_code == 200
    cookie = env.client.cookies.get(SESSION_COOKIE_NAME)
    assert cookie
    parsed = read_session(cookie)
    assert parsed is not None

    with env.session() as db:
        assert db.scalar(select(func.count()).select_from(UserSession)) == 1
        row = db.scalar(select(UserSession))
        assert len(row.token_hash) == 64
        assert parsed.secret != row.token_hash
        assert parsed.secret not in row.token_hash
