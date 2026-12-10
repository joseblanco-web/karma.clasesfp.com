"""Pruebas de inicio y cierre de sesión y cambio de contraseña de la cuenta autenticada.

Integración de contraseña y pruebas deterministas de caducidad.

Se reutiliza 'real_auth': SQLite temporal migrada, TestClient, credenciales
ficticias y sin dependencia de la base de datos real del proyecto.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU01, CU02, CU03, RF01, RF02, RF35, RF36, RF38, BR21"""

from time import time

import pytest
from tests.test_karma_end_to_end import environment
from sqlalchemy import func, select

from app.models import AuditLog, User
from app.security.passwords import verify_password
from app.security.session_cookie import (
    SESSION_ABSOLUTE_SECONDS,
    SESSION_COOKIE_NAME,
    SESSION_IDLE_SECONDS,
    read_session,
    signer,
)
from tests.test_auth_sessions import (
    HEADERS,
    TEST_PASSWORD,
    login,
    real_auth,
)


NEW_PASSWORD = "NuevaClaveDePrueba-2026!"


def change_password_payload(
    current=TEST_PASSWORD,
    new=NEW_PASSWORD,
    confirm=None,
):
    """Construye el cuerpo de la petición de cambio de contraseña."""
    return {
        "current_password": current,
        "new_password": new,
        "confirm_password": new if confirm is None else confirm,
    }


def test_real_password_change_rotates_cookie_revokes_old_and_audits(real_auth):
    """Cambiar la contraseña renueva la cookie, revoca la anterior y deja auditoría."""
    env = real_auth
    client = env.client
    assert login(client).status_code == 200

    old_cookie = client.cookies.get(SESSION_COOKIE_NAME)
    assert old_cookie

    response = client.post(
        "/api/auth/change-password",
        headers=HEADERS,
        json=change_password_payload(),
    )
    assert response.status_code == 200, response.text
    assert response.json()["must_change_password"] is False

    new_cookie = client.cookies.get(SESSION_COOKIE_NAME)
    assert new_cookie and new_cookie != old_cookie

    with env.session() as db:
        teacher = db.get(User, env.ids.teacher)
        assert teacher.session_version == 2
        assert teacher.must_change_password is False
        assert verify_password(NEW_PASSWORD, teacher.password_hash)
        assert not verify_password(TEST_PASSWORD, teacher.password_hash)
        audits = db.scalars(
            select(AuditLog).where(
                AuditLog.action == "UPDATE",
                AuditLog.entity_type == "User",
                AuditLog.entity_id == teacher.id,
            )
        ).all()
        assert len(audits) == 1
        assert audits[0].old_values["session_version"] == 1
        assert audits[0].new_values["session_version"] == 2
        assert "password_hash" not in str(audits[0].old_values)
        assert "password_hash" not in str(audits[0].new_values)

    client.cookies.clear()
    client.cookies.set(SESSION_COOKIE_NAME, old_cookie, path="/api")
    assert client.get("/api/auth/me").status_code == 401

    client.cookies.clear()
    client.cookies.set(SESSION_COOKIE_NAME, new_cookie, path="/api")
    assert client.get("/api/auth/me").status_code == 200

    client.cookies.clear()
    assert login(client).status_code == 401
    assert login(client, password=NEW_PASSWORD).status_code == 200


def test_wrong_current_password_does_not_change_account_or_audit(real_auth):
    """Una contraseña actual incorrecta conserva la cuenta y la auditoría."""
    env = real_auth
    client = env.client
    assert login(client).status_code == 200

    response = client.post(
        "/api/auth/change-password",
        headers=HEADERS,
        json=change_password_payload(current="OtraClaveIncorrecta-2026!"),
    )
    assert response.status_code == 400, response.text
    assert client.get("/api/auth/me").status_code == 200

    with env.session() as db:
        teacher = db.get(User, env.ids.teacher)
        assert teacher.session_version == 1
        assert verify_password(TEST_PASSWORD, teacher.password_hash)
        assert db.scalar(
            select(func.count()).select_from(AuditLog).where(
                AuditLog.entity_type == "User",
                AuditLog.action == "UPDATE",
                AuditLog.entity_id == teacher.id,
            )
        ) == 0


def test_same_password_is_rejected(real_auth):
    """Se rechaza reutilizar la contraseña actual."""
    client = real_auth.client
    assert login(client).status_code == 200
    response = client.post(
        "/api/auth/change-password",
        headers=HEADERS,
        json=change_password_payload(new=TEST_PASSWORD),
    )
    assert response.status_code == 400, response.text


def test_nonmatching_password_confirmation_is_rejected(real_auth):
    """La contraseña nueva debe coincidir con su confirmación."""
    client = real_auth.client
    assert login(client).status_code == 200
    response = client.post(
        "/api/auth/change-password",
        headers=HEADERS,
        json=change_password_payload(confirm="ConfirmacionDistinta-2026!"),
    )
    assert response.status_code == 422, response.text


def test_mandatory_password_change_unblocks_teacher_after_change(real_auth):
    """El cambio obligatorio desbloquea las operaciones docentes."""
    env = real_auth
    with env.session() as db:
        teacher = db.get(User, env.ids.teacher)
        teacher.must_change_password = True
        db.commit()

    client = env.client
    assert login(client).status_code == 200
    assert client.get("/api/teacher/groups").status_code == 403

    response = client.post(
        "/api/auth/change-password",
        headers=HEADERS,
        json=change_password_payload(),
    )
    assert response.status_code == 200, response.text
    assert client.get("/api/teacher/groups").status_code == 200

    with env.session() as db:
        teacher = db.get(User, env.ids.teacher)
        assert teacher.must_change_password is False
        assert teacher.session_version == 2
        audit = db.scalar(
            select(AuditLog).where(
                AuditLog.entity_type == "User",
                AuditLog.entity_id == env.ids.teacher,
                AuditLog.action == "UPDATE",
            )
        )
        assert audit is not None
        assert audit.old_values["must_change_password"] is True
        assert audit.new_values["must_change_password"] is False


def test_idle_session_expires_at_exact_30_minute_boundary():
    """La sesión vence al alcanzar treinta minutos de inactividad."""
    now = int(time())
    payload = {
        "uid": 123,
        "sv": 1,
        "sid": "a" * 43,
        "iat": now - 3600,
        "seen": now - SESSION_IDLE_SECONDS + 1,
    }
    token = signer.dumps(payload)

    assert read_session(token, now=now) is not None
    assert read_session(token, now=now + 1) is None


def test_absolute_session_expires_at_exact_8_hour_boundary():
    """La sesión vence al alcanzar ocho horas desde su emisión."""
    now = int(time())
    payload = {
        "uid": 123,
        "sv": 1,
        "sid": "a" * 43,
        "iat": now - SESSION_ABSOLUTE_SECONDS + 1,
        "seen": now - 1,
    }
    token_before_boundary = signer.dumps(payload)
    assert read_session(token_before_boundary, now=now) is not None

    payload["iat"] = now - SESSION_ABSOLUTE_SECONDS
    token_at_boundary = signer.dumps(payload)
    assert read_session(token_at_boundary, now=now) is None


def test_session_rejects_ill_typed_or_future_timestamps():
    """Se rechazan marcas temporales futuras o con tipos incorrectos."""
    now = int(time())
    malformed = signer.dumps({
        "uid": 123, "sv": True, "sid": "a" * 43, "iat": now, "seen": now,
    })
    assert read_session(malformed, now=now) is None

    future_seen = signer.dumps({
        "uid": 123, "sv": 1, "sid": "a" * 43, "iat": now, "seen": now + 60,
    })
    assert read_session(future_seen, now=now) is None
