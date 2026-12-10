"""Pruebas de obtención de la cuenta autenticada y control de rol y cambio obligatorio de contraseña.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU01, CU03, RF02, RF38, RNF04, BR21"""


from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.dependencies import get_authenticated_user


@pytest.fixture
def client():
    """Cliente HTTP aislado para cada prueba."""

    app.dependency_overrides.clear()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def simulate_user(role, must_change_password=False):
    """Simula un usuario autenticado."""

    def override():
        """Devuelve la cuenta simulada que sustituye a la dependencia de autenticación en la prueba."""
        return SimpleNamespace(
            id=999,
            role=role,
            is_active=True,
            must_change_password=must_change_password,
        )

    app.dependency_overrides[get_authenticated_user] = override


def test_admin_can_access(client):
    """El administrador puede acceder."""

    simulate_user("ADMINISTRATOR")

    response = client.get("/api/admin/access-check")

    assert response.status_code == 200
    assert response.json()["role"] == "ADMINISTRATOR"


@pytest.mark.parametrize(
    "role",
    ["TEACHER", "STUDENT"],
)
def test_non_admin_cannot_access(client, role):
    """Profesores y estudiantes no pueden administrar."""

    simulate_user(role)

    response = client.get("/api/admin/access-check")

    assert response.status_code == 403


def test_password_change_required(client):
    """Se bloquea una cuenta con cambio pendiente."""

    simulate_user(
        "ADMINISTRATOR",
        must_change_password=True,
    )

    response = client.get("/api/admin/access-check")

    assert response.status_code == 403
    assert (
        response.json()["detail"]["code"]
        == "PASSWORD_CHANGE_REQUIRED"
    )


def test_unauthenticated_user_cannot_access(client):
    """No se permite acceder sin sesión."""

    response = client.get("/api/admin/access-check")

    assert response.status_code == 401
