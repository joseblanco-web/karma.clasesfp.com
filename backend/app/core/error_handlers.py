"""Representación de errores HTTP y de validación que consume el cliente.

Respuestas de error estables para la API de Karma FPGB.

Se conserva `detail` para compatibilidad con clientes y pruebas existentes.
`error` proporciona un contrato uniforme para el frontend React.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RNF11"""

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class LocalizedError(Exception):
    """Error de dominio con un código estable y un mensaje compatible."""

    def __init__(self, message: str, *, code: str | None = None):
        super().__init__(message)
        self.code = code


class LocalizedHTTPError(StarletteHTTPException):
    """Conserva el detail anterior y añade el código de negocio al contrato."""

    def __init__(self, status_code: int, error: LocalizedError):
        super().__init__(status_code=status_code, detail=str(error))
        self.business_code = error.code


HTTP_ERROR_CODES = {
    400: "BAD_REQUEST",
    401: "AUTHENTICATION_REQUIRED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    422: "VALIDATION_ERROR",
    429: "TOO_MANY_REQUESTS",
}


def register_error_handlers(app: FastAPI) -> None:
    """Registra controladores sin modificar los códigos HTTP existentes."""

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_error(
        request: Request,
        exc: StarletteHTTPException,
    ) -> JSONResponse:
        """Devuelve una respuesta JSON con el estado, las cabeceras y el detalle del error HTTP."""
        detail = exc.detail
        code = (exc.business_code if isinstance(exc, LocalizedHTTPError) else None) or HTTP_ERROR_CODES.get(exc.status_code, "HTTP_ERROR")
        message = detail if isinstance(detail, str) else "La solicitud no se pudo completar."

        # Preservamos códigos de negocio existentes, por ejemplo
        # PASSWORD_CHANGE_REQUIRED, sin cambiar el formato anterior.
        if isinstance(detail, dict):
            business_code = detail.get("code")
            business_message = detail.get("message")
            if isinstance(business_code, str) and business_code:
                code = business_code
            if isinstance(business_message, str) and business_message:
                message = business_message

        headers = dict(exc.headers or {})
        headers.setdefault("Cache-Control", "no-store")

        return JSONResponse(
            status_code=exc.status_code,
            headers=headers,
            content=jsonable_encoder({
                "detail": detail,
                "error": {"code": code, "message": message},
            }),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        # No devolvemos `input` ni `ctx`: podrían contener contraseñas,
        # tokens u otros datos suministrados en la petición.
        """Devuelve HTTP 422 con los campos que fallaron. Omite las entradas originales para evitar exponer secretos."""
        safe_errors = []
        fields = []
        for item in exc.errors():
            safe = {
                key: item[key]
                for key in ("type", "loc", "msg")
                if key in item
            }
            safe_errors.append(safe)
            fields.append({
                "field": ".".join(str(x) for x in item.get("loc", ())),
                "code": str(item.get("type", "invalid")),
                "message": str(item.get("msg", "Valor no válido")),
            })

        return JSONResponse(
            status_code=422,
            headers={"Cache-Control": "no-store"},
            content=jsonable_encoder({
                "detail": safe_errors,
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "La solicitud contiene datos no válidos.",
                    "fields": fields,
                },
            }),
        )
