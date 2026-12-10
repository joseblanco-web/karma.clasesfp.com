# app

Punto de composición de la API y paquetes que implementan las operaciones de aula.

## Trazabilidad

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8 | RNF11

Las referencias identifican la responsabilidad o el escenario relacionado. La cobertura de una regla se comprueba en el servicio y sus pruebas.

## Inventario

| Archivo | Responsabilidad | Relación con la PEC2 | Documentación de esta revisión |
|---|---|---|---|
| [__init__.py](__init__.py) | Punto de composición de la API y paquetes que implementan las operaciones de aula. | RNF11 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [main.py](main.py) | Registro de routers, contrato de errores y comprobación de disponibilidad. | RNF11 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |

## Carpetas

- [api/](api/README.md) — Adaptación HTTP. Los routers comprueban dependencias de acceso, validan peticiones y devuelven respuestas o errores HTTP.
- [core/](core/README.md) — Configuración del proceso, tratamiento de errores y descripción del contrato OpenAPI.
- [db/](db/README.md) — Base declarativa, motor SQLite y fábrica de sesiones SQLAlchemy.
- [models/](models/README.md) — Tablas, relaciones y restricciones que SQLAlchemy registra en los metadatos de la base declarativa.
- [schemas/](schemas/README.md) — Contratos Pydantic de entrada y salida. Las restricciones sobre varias filas requieren comprobaciones en la base de datos.
- [scripts/](scripts/README.md) — Operaciones de mantenimiento ejecutables sobre el entorno del backend.
- [security/](security/README.md) — Primitivas de autenticación: hash de contraseñas y firma, lectura y caducidad de la cookie.
- [services/](services/README.md) — Operaciones de dominio, consultas y transacciones que utilizan los routers.

## Notas de contraste

Algunos routers ejecutan consultas SQLAlchemy y confirman transacciones directamente. La separación entre interfaz, API y persistencia de RNF11 no implica que todos los accesos pasen por services.

## Símbolos

### [main.py](main.py)

- `root` — Consultar la versión de la aplicación.
- `health` — Comprobar el estado del servicio.
