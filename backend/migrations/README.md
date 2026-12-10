# migrations

Entorno de Alembic para reproducir la evolución del esquema y los datos iniciales.

## Trazabilidad

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RNF01, RNF12

Las referencias identifican la responsabilidad o el escenario relacionado. La cobertura de una regla se comprueba en el servicio y sus pruebas.

## Inventario

| Archivo | Responsabilidad | Relación con la PEC2 | Documentación de esta revisión |
|---|---|---|---|
| [README](README) | Nota de Alembic incluida con el entorno de migraciones. | Soporte técnico | Inventario |
| [env.py](env.py) | Configuración de Alembic para generar SQL o aplicar revisiones mediante una conexión. | RNF01, RNF12 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [script.py.mako](script.py.mako) | Plantilla de Alembic para generar nuevas revisiones. | RNF01 | Inventario |

## Carpetas

- [versions/](versions/README.md) — Revisiones ordenadas por down_revision. Alembic registra la revisión aplicada en cada instalación.

## Notas de contraste

La primera revisión crea el esquema inicial; las sesiones individuales y el estado de grupo se incorporan después. Para reconstruir el modelo actual se necesita la cadena completa.

## Símbolos

### [env.py](env.py)

- `run_migrations_offline` — Genera migraciones SQL sin conexión activa.
- `run_migrations_online` — Ejecuta migraciones sobre SQLite.
