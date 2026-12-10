# app/db

Base declarativa, motor SQLite y fábrica de sesiones SQLAlchemy.

## Trazabilidad

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.6, 2.7 | RNF12, RNF15

Las referencias identifican la responsabilidad o el escenario relacionado. La cobertura de una regla se comprueba en el servicio y sus pruebas.

## Inventario

| Archivo | Responsabilidad | Relación con la PEC2 | Documentación de esta revisión |
|---|---|---|---|
| [__init__.py](__init__.py) | Base declarativa, motor SQLite y fábrica de sesiones SQLAlchemy. | RNF12 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [base.py](base.py) | Base declarativa común de los modelos SQLAlchemy. | RNF12 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [session.py](session.py) | Motor SQLAlchemy, sesiones de trabajo y ajustes SQLite por conexión. | RNF12, RNF15 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas, 1 comentarios de lógica. |

## Notas de contraste

TODO(PEC2): session.py activa foreign_keys y busy_timeout, pero no establece ni comprueba journal_mode=WAL (sec. 2.8, figura 8). Una base existente puede conservar WAL de una inicialización anterior. RNF12 contempla otro motor mediante cambio de URL; aquí la URL y los PRAGMA son específicos de SQLite.

## Símbolos

### [base.py](base.py)

- `Base` — Registro declarativo común utilizado por los modelos y los metadatos de Alembic.

### [session.py](session.py)

- `configure_sqlite` — Activa las claves foráneas y fija una espera de cinco segundos para bloqueos en cada conexión DBAPI.
