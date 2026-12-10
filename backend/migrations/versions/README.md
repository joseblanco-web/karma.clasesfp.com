# migrations/versions

Revisiones ordenadas por down_revision. Alembic registra la revisión aplicada en cada instalación.

## Trazabilidad

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.6, 2.7 | Anexo III | BR12, CU02, CU15, CU19, CU20, RF04, RF12, RF34, RF35, RNF04, RNF15

Las referencias identifican la responsabilidad o el escenario relacionado. La cobertura de una regla se comprueba en el servicio y sus pruebas.

## Inventario

| Archivo | Responsabilidad | Relación con la PEC2 | Documentación de esta revisión |
|---|---|---|---|
| [0ad20e0575ab_initial_configuration.py](0ad20e0575ab_initial_configuration.py) | Datos iniciales de configuración y nivel universal. | CU19, CU20, RF12, RF34, BR12 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [2e82fc9e090f_initial_schema.py](2e82fc9e090f_initial_schema.py) | Creación del esquema relacional inicial y sus restricciones. | RNF15 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [8a9b2c3d4e5f_group_active.py](8a9b2c3d4e5f_group_active.py) | Incorporación del estado operativo a los grupos escolares. | CU15, RF04 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |
| [c41e1b2a93d7_user_sessions.py](c41e1b2a93d7_user_sessions.py) | Creación de la tabla de sesiones individuales revocables. | CU02, RF35, RNF04 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |

## Notas de contraste

La configuración inicial usa constantes de esta entrega para el curso y el saldo. La PEC2 atribuye los valores vigentes a system_settings (CU20); las constantes solo intervienen en la inicialización.

## Símbolos

### [0ad20e0575ab_initial_configuration.py](0ad20e0575ab_initial_configuration.py)

- `upgrade` — Inserta los datos iniciales sin sobrescribir configuraciones existentes.
- `downgrade` — Evita borrar los registros protegidos por las reglas del dominio.

### [2e82fc9e090f_initial_schema.py](2e82fc9e090f_initial_schema.py)

- `upgrade` — Upgrade schema.
- `downgrade` — Downgrade schema.

### [8a9b2c3d4e5f_group_active.py](8a9b2c3d4e5f_group_active.py)

- `upgrade` — Aplica la revisión de Alembic de este módulo.
- `downgrade` — Revierte la revisión de Alembic de este módulo.

### [c41e1b2a93d7_user_sessions.py](c41e1b2a93d7_user_sessions.py)

- `upgrade` — Aplica la revisión de Alembic de este módulo.
- `downgrade` — Revierte la revisión de Alembic de este módulo.
