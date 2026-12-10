# app/core

Configuración del proceso, tratamiento de errores y descripción del contrato OpenAPI.

## Trazabilidad

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RNF01, RNF04, RNF11

Las referencias identifican la responsabilidad o el escenario relacionado. La cobertura de una regla se comprueba en el servicio y sus pruebas.

## Inventario

| Archivo | Responsabilidad | Relación con la PEC2 | Documentación de esta revisión |
|---|---|---|---|
| [__init__.py](__init__.py) | Configuración del proceso, tratamiento de errores y descripción del contrato OpenAPI. | RNF11 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [config.py](config.py) | Carga de parámetros de ejecución y secretos del entorno. | RNF01, RNF04 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [error_handlers.py](error_handlers.py) | Representación de errores HTTP y de validación que consume el cliente. | RNF11 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |
| [openapi_errors.py](openapi_errors.py) | Representación de errores HTTP y de validación que consume el cliente. | RNF11 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |

## Notas de contraste

El formato de error con detail y error es un contrato propio de esta implementación. La PEC2 no asigna un caso de uso independiente a su representación JSON.

## Símbolos

### [config.py](config.py)

- `Settings` — Parámetros que el proceso carga y valida al iniciar el backend.

### [error_handlers.py](error_handlers.py)

- `register_error_handlers` — Registra controladores sin modificar los códigos HTTP existentes.
- `handle_http_error` — Devuelve una respuesta JSON con el estado, las cabeceras y el detalle del error HTTP.
- `handle_validation_error` — Devuelve HTTP 422 con los campos que fallaron. Omite las entradas originales para evitar exponer secretos.

### [openapi_errors.py](openapi_errors.py)

- `_error_document` — Construye la descripción OpenAPI de un error a partir de su código HTTP.
- `install_openapi_error_documentation` — Añade documentación a rutas /api sin redefinir los endpoints.
- `generate_openapi` — Completa el contrato con los esquemas de error de Karma y conserva el resultado en la caché de FastAPI.
