"""Pruebas de representación de errores HTTP y de validación que consume el cliente.

Pruebas de los errores API: sin dependencias de SQLite.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RNF11"""

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.error_handlers import register_error_handlers


class InputPayload(BaseModel):
    """Modelo de entrada del servidor de prueba para comprobar errores de validación."""
    amount: int = Field(gt=0)


@pytest.fixture
def client():
    """Construye el cliente HTTP utilizado en este escenario."""
    app = FastAPI()
    register_error_handlers(app)

    @app.get("/raise/{code}")
    def raise_http(code: int):
        """Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP."""
        raise HTTPException(status_code=code, detail="Operación rechazada")

    @app.get("/special")
    def special():
        """Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP."""
        raise HTTPException(
            status_code=403,
            detail={
                "code": "PASSWORD_CHANGE_REQUIRED",
                "message": "Debes cambiar tu contraseña",
            },
        )

    @app.post("/payload")
    def payload(data: InputPayload):
        """Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP."""
        return data

    @app.get("/challenge")
    def challenge():
        """Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP."""
        raise HTTPException(
            status_code=401,
            detail="No autenticado",
            headers={"WWW-Authenticate": "Bearer"},
        )

    with TestClient(app) as test_client:
        yield test_client


@pytest.mark.parametrize(
    ("status_code", "error_code"),
    [
        (400, "BAD_REQUEST"),
        (401, "AUTHENTICATION_REQUIRED"),
        (403, "FORBIDDEN"),
        (404, "NOT_FOUND"),
        (409, "CONFLICT"),
        (429, "TOO_MANY_REQUESTS"),
    ],
)
def test_http_error_preserves_detail(client, status_code, error_code):
    """El detalle HTTP se conserva en el cuerpo JSON."""
    response = client.get(f"/raise/{status_code}")
    assert response.status_code == status_code
    assert response.json()["detail"] == "Operación rechazada"
    assert response.json()["error"] == {
        "code": error_code,
        "message": "Operación rechazada",
    }
    assert response.headers["cache-control"] == "no-store"


def test_business_error_is_preserved(client):
    """El código de negocio sobrevive a la conversión del error."""
    response = client.get("/special")
    assert response.status_code == 403
    assert response.json()["detail"]["code"] == "PASSWORD_CHANGE_REQUIRED"
    assert response.json()["error"]["code"] == "PASSWORD_CHANGE_REQUIRED"


def test_validation_error_has_field_information(client):
    """Los errores de validación identifican el campo rechazado."""
    response = client.post("/payload", json={"amount": -1})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "amount"]
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert response.json()["error"]["fields"][0]["field"] == "body.amount"


def test_validation_never_echoes_input(client):
    """Los datos recibidos no se reproducen en la respuesta de error."""
    secret = "MI_CLAVE_SECRETA_NO_DEVOLVER"
    response = client.post("/payload", json={"amount": secret})
    assert response.status_code == 422
    assert secret not in response.text
    assert "input" not in response.json()["detail"][0]


def test_method_not_allowed_retains_allow_header(client):
    """El error de método conserva la cabecera Allow."""
    response = client.get("/payload")
    assert response.status_code == 405
    assert "POST" in response.headers["allow"]
    assert response.json()["error"]["code"] == "METHOD_NOT_ALLOWED"


def test_http_exception_custom_headers_are_preserved(client):
    """Las cabeceras explícitas de la excepción se propagan a la respuesta."""
    response = client.get("/challenge")
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_real_application_registers_handlers():
    """La aplicación principal registra los manejadores."""
    from app.main import app

    assert StarletteHTTPException in app.exception_handlers
    assert RequestValidationError in app.exception_handlers

    with TestClient(app) as client:
        response = client.get("/api/esta-ruta-no-existe")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"
