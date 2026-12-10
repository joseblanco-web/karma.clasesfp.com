"""Pruebas de representación de errores HTTP y de validación que consume el cliente.

Pruebas del contrato de errores OpenAPI. No requieren SQLite.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RNF11"""

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from app.core.error_handlers import register_error_handlers
from app.core.openapi_errors import install_openapi_error_documentation


class Payload(BaseModel):
    """Modelo de entrada del servidor de prueba para comprobar errores de validación."""
    amount: int = Field(gt=0)


def _app():
    """Preparación del escenario de representación de errores HTTP y de validación que consume el cliente."""
    app = FastAPI()
    register_error_handlers(app)

    @app.get("/api/teacher/groups/{group_id}/students")
    def get_group(group_id: int):
        """Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP."""
        raise HTTPException(404, "No existe")

    @app.post("/api/teacher/karma-transactions", status_code=201)
    def add_movement(payload: Payload):
        """Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP."""
        return payload

    @app.post("/api/auth/login")
    def login(payload: Payload, x_karma_request: str = Header()):
        """Prepara la petición de autenticación del escenario."""
        return payload

    @app.post("/api/auth/change-password")
    def change_password(payload: Payload):
        """Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP."""
        return payload

    @app.post("/api/auth/logout", status_code=204)
    def logout():
        """Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP."""
        return None

    @app.get("/health")
    def health():
        """Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP."""
        return {"ok": True}

    install_openapi_error_documentation(app)
    return app


def test_error_schemas_are_described():
    """Los esquemas de errores están documentados."""
    spec = _app().openapi()
    schemas = spec["components"]["schemas"]
    for name in ("KarmaValidationField", "KarmaApiError", "KarmaApiErrorResponse"):
        assert name in schemas
    assert set(schemas["KarmaApiErrorResponse"]["required"]) == {"detail", "error"}
    assert {"code", "message"}.issubset(schemas["KarmaApiError"]["required"])


def test_documented_422_matches_karmas_error_body():
    """La respuesta 422 documentada coincide con el cuerpo del backend."""
    spec = _app().openapi()
    response = spec["paths"]["/api/teacher/karma-transactions"]["post"]["responses"]["422"]
    assert response["content"]["application/json"]["schema"]["$ref"] == (
        "#/components/schemas/KarmaApiErrorResponse"
    )


def test_write_route_has_conflict_not_found_only_when_relevant():
    """Los errores de conflicto y ausencia se documentan donde corresponden."""
    spec = _app().openapi()
    responses = spec["paths"]["/api/teacher/karma-transactions"]["post"]["responses"]
    assert {"201", "401", "403", "409", "422"}.issubset(responses)
    assert "404" not in responses


def test_resource_route_documentation():
    """Se documentan las respuestas del recurso."""
    spec = _app().openapi()
    responses = spec["paths"]["/api/teacher/groups/{group_id}/students"]["get"]["responses"]
    assert {"200", "401", "403", "404", "422"}.issubset(responses)
    assert "409" not in responses


def test_login_does_not_claim_conflict():
    """El inicio de sesión no anuncia un conflicto de estado."""
    spec = _app().openapi()
    responses = spec["paths"]["/api/auth/login"]["post"]["responses"]
    assert {"401", "403", "422"}.issubset(responses)
    assert "409" not in responses


def test_change_password_has_400():
    """El cambio de contraseña documenta HTTP 400."""
    spec = _app().openapi()
    responses = spec["paths"]["/api/auth/change-password"]["post"]["responses"]
    assert "400" in responses


def test_logout_retains_204_no_body():
    """Cerrar sesión conserva HTTP 204 sin cuerpo."""
    spec = _app().openapi()
    response = spec["paths"]["/api/auth/logout"]["post"]["responses"]["204"]
    assert "content" not in response
    assert "401" not in spec["paths"]["/api/auth/logout"]["post"]["responses"]


def test_unrelated_paths_not_modified():
    """Las rutas ajenas al prefijo de la API conservan su contrato."""
    spec = _app().openapi()
    responses = spec["paths"]["/health"]["get"]["responses"]
    assert "401" not in responses


def test_openapi_is_cached_and_install_is_idempotent():
    """El contrato se almacena en caché y el instalador es idempotente."""
    app = _app()
    one = app.openapi()
    two = app.openapi()
    assert one is two
    install_openapi_error_documentation(app)
    assert app.openapi() is one


def test_real_app_registers_error_schemas():
    """La aplicación principal publica los esquemas de error."""
    from app.main import app
    spec = app.openapi()
    assert "KarmaApiErrorResponse" in spec["components"]["schemas"]
    assert (spec["paths"]["/api/admin/karma-transactions"]["get"]["responses"]["403"]
            ["content"]["application/json"]["schema"]["$ref"]
            == "#/components/schemas/KarmaApiErrorResponse")
