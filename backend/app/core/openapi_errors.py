"""Representación de errores HTTP y de validación que consume el cliente.

Documenta en OpenAPI los errores JSON emitidos por error_handlers.py.

No cambia el comportamiento HTTP ni la autenticación: solo corrige el contrato
para los generadores de clientes y para Swagger.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RNF11"""

from fastapi import FastAPI


_FIELD_ISSUE = {
    "type": "object",
    "required": ["field", "code", "message"],
    "properties": {
        "field": {"type": "string", "description": "Ubicación del campo, p. ej. body.student_id"},
        "code": {"type": "string"},
        "message": {"type": "string"},
    },
}

_ERROR = {
    "type": "object",
    "required": ["code", "message"],
    "properties": {
        "code": {"type": "string", "description": "Código estable: NOT_FOUND, CONFLICT, VALIDATION_ERROR…"},
        "message": {"type": "string"},
        "fields": {
            "type": "array",
            "description": "Errores por campo; presente en errores de validación (422)",
            "items": {"$ref": "#/components/schemas/KarmaValidationField"},
        },
    },
}

_ERROR_RESPONSE = {
    "type": "object",
    "required": ["detail", "error"],
    "properties": {
        "detail": {
            "description": "Campo heredado, mantenido por compatibilidad",
            "oneOf": [
                {"type": "string"},
                {"type": "object", "additionalProperties": True},
                {"type": "array", "items": {}},
            ],
        },
        "error": {"$ref": "#/components/schemas/KarmaApiError"},
    },
}

_DESCRIPTIONS = {
    "400": "Petición incorrecta",
    "401": "Autenticación necesaria o sesión inválida",
    "403": "Permisos insuficientes o protección de origen",
    "404": "Recurso inexistente o no disponible",
    "409": "Conflicto de estado o concurrencia",
    "422": "Datos o parámetros inválidos",
}


def _error_document(code: str) -> dict:
    """Construye la descripción OpenAPI de un error a partir de su código HTTP."""
    return {
        "description": _DESCRIPTIONS[code],
        "content": {
            "application/json": {
                "schema": {"$ref": "#/components/schemas/KarmaApiErrorResponse"}
            }
        },
    }


def install_openapi_error_documentation(app: FastAPI) -> None:
    """Añade documentación a rutas /api sin redefinir los endpoints.

    Debe llamarse una sola vez, tras registrar todos los routers.
    """

    if getattr(app.state, "_karma_errors_openapi_installed", False):
        return

    original_openapi = app.openapi

    def generate_openapi() -> dict:
        """Completa el contrato con los esquemas de error de Karma y conserva el resultado en la caché de FastAPI."""
        if app.openapi_schema is not None:
            return app.openapi_schema

        spec = original_openapi()
        schemas = spec.setdefault("components", {}).setdefault("schemas", {})
        schemas.setdefault("KarmaValidationField", _FIELD_ISSUE)
        schemas.setdefault("KarmaApiError", _ERROR)
        schemas.setdefault("KarmaApiErrorResponse", _ERROR_RESPONSE)

        for path, path_item in spec.get("paths", {}).items():
            if not path.startswith("/api/"):
                continue
            for method, operation in path_item.items():
                if method not in {"get", "post", "put", "patch", "delete"}:
                    continue

                errors = operation.setdefault("responses", {})
                # Logout no exige sesión activa; /me no exige permisos
                # adicionales a tener una sesión válida.
                if path == "/api/auth/logout":
                    codes = {"403"}
                elif path == "/api/auth/me":
                    codes = {"401"}
                else:
                    codes = {"401", "403"}

                if "{" in path:
                    codes.add("404")
                if method in {"post", "patch", "put", "delete"}:
                    if path.startswith("/api/admin/") or path.startswith(
                        "/api/teacher/karma-transactions"
                    ):
                        codes.add("409")
                if path == "/api/auth/change-password":
                    codes.add("400")

                if ("422" in errors
                    or operation.get("parameters")
                    or operation.get("requestBody")):
                    codes.add("422")

                for code in codes:
                    if code == "422":
                        # El validador de Karma devuelve un formato distinto
                        # del HTTPValidationError estándar de FastAPI.
                        errors[code] = _error_document(code)
                    else:
                        errors.setdefault(code, _error_document(code))

        app.openapi_schema = spec
        return spec

    app.openapi = generate_openapi
    app.openapi_schema = None
    app.state._karma_errors_openapi_installed = True
