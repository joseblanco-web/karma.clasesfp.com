# app/scripts

Operaciones de mantenimiento ejecutables sobre el entorno del backend.

## Trazabilidad

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | BR01, BR23, CU22, RF03, RF46, RNF01, RNF04, RNF11, RNF19

Las referencias identifican la responsabilidad o el escenario relacionado. La cobertura de una regla se comprueba en el servicio y sus pruebas.

## Inventario

| Archivo | Responsabilidad | Relación con la PEC2 | Documentación de esta revisión |
|---|---|---|---|
| [__init__.py](__init__.py) | Operaciones de mantenimiento ejecutables sobre el entorno del backend. | RNF11 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [backup_database.py](backup_database.py) | Creación y verificación de una copia de SQLite desde la línea de comandos. | CU22, RF46, RNF19, BR23 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [bootstrap_admin.py](bootstrap_admin.py) | Creación de la cuenta administradora inicial del entorno. | RF03, BR01, RNF01 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [cleanup_sessions.py](cleanup_sessions.py) | Selección y limpieza de sesiones caducadas según el periodo de retención. | RNF04 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [export_openapi.py](export_openapi.py) | Exportación del contrato público generado por FastAPI para el cliente y las pruebas. | RNF11 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [restore_database.py](restore_database.py) | Previsualización y restauración controlada de una instantánea, con invalidación de sesiones. | RNF19 | Docstring de módulo, 5 nuevas de símbolo, 1 ampliadas. |

## Notas de contraste

CU22 especifica la descarga administrativa. La restauración por consola y la limpieza de sesiones son procedimientos operativos adicionales, no casos de uso numerados independientes.

## Símbolos

### [backup_database.py](backup_database.py)

- `BackupVerificationError` — La base no supera las comprobaciones requeridas.
- `verify_database` — Verifica integridad, relaciones y esquema de una copia cerrada.
- `create_backup` — Copia WAL-compatible, verifica y publica de forma atómica.
- `main` — Creación y verificación de una copia de SQLite desde la línea de comandos.

### [bootstrap_admin.py](bootstrap_admin.py)

- `main` — Creación de la cuenta administradora inicial del entorno.

### [cleanup_sessions.py](cleanup_sessions.py)

- `main` — Selección y limpieza de sesiones caducadas según el periodo de retención.

### [export_openapi.py](export_openapi.py)

- `main` — Exportación del contrato público generado por FastAPI para el cliente y las pruebas.

### [restore_database.py](restore_database.py)

- `RestoreError` — No se han cumplido las condiciones para restaurar.
- `RestorePreview` — Resultado de las comprobaciones previas que permiten confirmar la copia seleccionada.
- `RestoreResult` — Resultado de la restauración y referencias a los archivos que intervienen en la recuperación.
- `_resolve` — Resuelve la ruta de archivo para las comprobaciones de restauración.
- `_ensure_compatible` — Comprueba la compatibilidad de la copia antes de sustituir la base de destino.
- `preview_restore` — Verifica origen y destino SIN modificar ninguno.
- `_assert_database_stopped` — Rechaza WAL/SHM y conexiones reconocidas por fuser en Linux.
- `_invalidate_sessions_and_audit` — En la copia preparada: impide recuperar sesiones antiguas y audita RESTORE.
- `restore_database` — Restaura solo tras confirmar SHA, rescatar y validar la copia preparada.
- `main` — Previsualización y restauración controlada de una instantánea, con invalidación de sesiones.
