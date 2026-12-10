"""Pruebas de firma de la cookie y validación de su estructura, antigüedad e inactividad.

Pruebas de autenticación REAL con SQLite temporal migrada.

Reutiliza la fixture 'environment' del módulo end-to-end, pero retira
la simulación de identidad y utiliza cookies firmadas y Argon2id reales.
No abre ni modifica la base de datos de trabajo.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU01, CU02, RF01, RF35, RNF04"""

import pytest

import app.api.auth as auth_api
import app.api.dependencies as dependencies
import app.db.session as database_session
import app.services.auth_service as auth_service
from app.api.dependencies import get_authenticated_user
from app.main import app
from app.models import User
from app.security.passwords import hash_password
from app.security.session_cookie import SESSION_COOKIE_NAME
from tests.test_karma_end_to_end import environment


TEST_EMAIL = "teacher-test@example.com"
TEST_PASSWORD = "ClaveDePrueba-2026!"
HEADERS = {"X-Karma-Request": "1"}


@pytest.fixture
def real_auth(environment, monkeypatch):
    """Configura identidad y sesiones reales sobre la BD efímera."""
    env = environment

    # La fixture base simula el usuario: desactivar solo esa simulación.
    # La inyección de get_db continúa apuntando a la SQLite temporal.
    app.dependency_overrides.pop(get_authenticated_user, None)

    # Cubrir tanto el uso de get_db como posibles imports directos de
    # SessionLocal en los servicios de autenticación.
    for module in (
        auth_api,
        dependencies,
        auth_service,
        database_session,
    ):
        if hasattr(module, "SessionLocal"):
            monkeypatch.setattr(module, "SessionLocal", env.session)

    with env.session() as db:
        teacher = db.get(User, env.ids.teacher)
        assert teacher is not None
        teacher.password_hash = hash_password(TEST_PASSWORD)
        teacher.must_change_password = False
        teacher.is_active = True
        db.commit()

    return env


def login(client, password=TEST_PASSWORD):
    """Prepara la petición de autenticación del escenario."""
    return client.post(
        "/api/auth/login",
        json={"email": TEST_EMAIL, "password": password},
        headers=HEADERS,
    )


def test_login_and_me_use_real_signed_cookie(real_auth):
    """Preparación del escenario de firma de la cookie y validación de su estructura, antigüedad e inactividad."""
    client = real_auth.client
    assert client.get("/api/auth/me").status_code == 401

    response = login(client)
    assert response.status_code == 200, response.text

    cookie = response.headers.get("set-cookie", "").lower()
    assert SESSION_COOKIE_NAME.lower() in cookie
    assert "httponly" in cookie
    assert "samesite=lax" in cookie
    assert client.cookies.get(SESSION_COOKIE_NAME)

    me = client.get("/api/auth/me")
    assert me.status_code == 200, me.text


def test_invalid_password_does_not_authenticate(real_auth):
    """Preparación del escenario de firma de la cookie y validación de su estructura, antigüedad e inactividad."""
    client = real_auth.client
    response = login(client, password="ContrasenaIncorrecta-2026!")
    assert response.status_code == 401, response.text
    assert client.get("/api/auth/me").status_code == 401


def test_tampered_cookie_is_rejected(real_auth):
    """Preparación del escenario de firma de la cookie y validación de su estructura, antigüedad e inactividad."""
    client = real_auth.client
    assert login(client).status_code == 200

    signed_cookie = client.cookies.get(SESSION_COOKIE_NAME)
    assert signed_cookie
    client.cookies.clear()
    client.cookies.set(
        SESSION_COOKIE_NAME,
        signed_cookie + "manipulada",
        path="/api",
    )

    assert client.get("/api/auth/me").status_code == 401


def test_logout_removes_authenticated_session(real_auth):
    """Preparación del escenario de firma de la cookie y validación de su estructura, antigüedad e inactividad."""
    client = real_auth.client
    assert login(client).status_code == 200
    assert client.get("/api/auth/me").status_code == 200

    logout = client.post("/api/auth/logout", headers=HEADERS)
    assert logout.status_code in (200, 204), logout.text
    assert client.get("/api/auth/me").status_code == 401


def test_session_version_invalidates_existing_cookie(real_auth):
    """Preparación del escenario de firma de la cookie y validación de su estructura, antigüedad e inactividad."""
    env = real_auth
    client = env.client
    assert login(client).status_code == 200
    assert client.get("/api/auth/me").status_code == 200

    # Simula un cambio de credenciales o revocación de sesiones.
    with env.session() as db:
        teacher = db.get(User, env.ids.teacher)
        teacher.session_version += 1
        db.commit()

    assert client.get("/api/auth/me").status_code == 401


def test_mandatory_password_change_blocks_teacher_operations(real_auth):
    """Preparación del escenario de firma de la cookie y validación de su estructura, antigüedad e inactividad."""
    env = real_auth
    with env.session() as db:
        teacher = db.get(User, env.ids.teacher)
        teacher.must_change_password = True
        db.commit()

    assert login(env.client).status_code == 200
    assert env.client.get("/api/auth/me").status_code == 200

    protected = env.client.get("/api/teacher/groups")
    assert protected.status_code == 403, protected.text


def test_inactive_user_loses_real_session(real_auth):
    """Una cuenta desactivada pierde el acceso inmediatamente."""

    env = real_auth
    client = env.client

    assert login(client).status_code == 200
    assert client.get("/api/auth/me").status_code == 200

    # Desactivar el usuario en la SQLite temporal.
    with env.session() as db:
        teacher = db.get(User, env.ids.teacher)
        teacher.is_active = False
        db.commit()

    # La cookie sigue existiendo, pero no es válida.
    assert client.get("/api/auth/me").status_code == 401

    # Tampoco puede iniciar una nueva sesión.
    assert login(client).status_code == 401


def test_login_rejects_cross_site_requests(real_auth):
    """El inicio de sesión debe rechazar orígenes externos."""

    client = real_auth.client

    payload = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD,
    }

    response = client.post(
        "/api/auth/login",
        json=payload,
        headers={
            "X-Karma-Request": "1",
            "Origin": "https://sitio-externo.example",
        },
    )

    assert response.status_code == 403

    response = client.post(
        "/api/auth/login",
        json=payload,
        headers={
            "X-Karma-Request": "1",
            "Sec-Fetch-Site": "cross-site",
        },
    )

    assert response.status_code == 403
    assert client.get("/api/auth/me").status_code == 401
