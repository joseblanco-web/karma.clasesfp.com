# app/models

Tablas, relaciones y restricciones que SQLAlchemy registra en los metadatos de la base declarativa.

## Trazabilidad

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.6, 2.7 | Anexo IV | Anexo III | BR01, BR02, BR03, BR04, BR05, BR06, BR07, BR09, BR10, BR11, BR12, BR13, BR14, BR15, BR18, BR20, CU01, CU02, CU05, CU06, CU14, CU15, CU16, CU17, CU18, CU19, CU20, CU21, RF01, RF03, RF04, RF05, RF06, RF07, RF08, RF09, RF12, RF13, RF14, RF18, RF19, RF20, RF22, RF31, RF32, RF33, RF34, RF35, RF39, RF40, RF41, RF42, RF45, RNF04, RNF06, RNF12, RNF16

Las referencias identifican la responsabilidad o el escenario relacionado. La cobertura de una regla se comprueba en el servicio y sus pruebas.

## Inventario

| Archivo | Responsabilidad | Relación con la PEC2 | Documentación de esta revisión |
|---|---|---|---|
| [__init__.py](__init__.py) | Tablas, relaciones y restricciones que SQLAlchemy registra en los metadatos de la base declarativa. | RNF12 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [audit_log.py](audit_log.py) | Historial de operaciones con actor, entidad, identificador y cambios registrados. | CU21, RF20, RF45, RNF06, BR11 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [enrollment.py](enrollment.py) | Matrícula de un estudiante en un grupo, alias, estado y saldo inicial asignado. | CU16, RF04, RF31, RF39, RF40, RF41, BR03, BR04, BR05, BR15, BR20 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [group.py](group.py) | Identidad del grupo, curso académico y estado operativo. | CU15, RF04, BR02 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [karma_behavior.py](karma_behavior.py) | Catálogo de conductas, signo de la puntuación y estado de disponibilidad. | CU18, RF05, RF06, RF22, BR09 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [karma_level.py](karma_level.py) | Intervalos de nivel, límites inclusivos y privilegios aplicables al saldo vigente. | CU19, RF12, RF13, RF14, BR12, BR13, BR14 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [karma_transaction.py](karma_transaction.py) | Registro y anulación de movimientos con autoría, fechas y puntuación histórica. | CU05, CU06, RF07, RF08, RF09, RF18, RF19, RF20, BR09, BR10, BR11 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [student.py](student.py) | Ficha académica del estudiante y vínculo opcional con una cuenta de acceso. | CU16, RF04, BR03 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [system_settings.py](system_settings.py) | Curso actual, saldo inicial de nuevas matrículas y modalidad de clasificación. | CU20, RF34, RF42, BR07, BR18, BR20, RNF16 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [teaching_assignment.py](teaching_assignment.py) | Asignaciones que delimitan en qué grupos puede operar una cuenta docente. | CU17, RF32, RF33, BR06 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [user.py](user.py) | Cuenta de acceso, rol, estado y operaciones de administración. | CU14, RF03, BR01, RNF04 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [user_session.py](user_session.py) | Sesiones independientes por dispositivo, caducidad y revocación. | CU01, CU02, RF01, RF35, RNF04 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |

El Anexo III (sec. 7.3) contiene el diccionario de datos. Cada módulo ORM siguiente declara la tabla homónima; las clases se registran en los metadatos de Base al importar el paquete.

## Notas de contraste

La unicidad de la matrícula activa por curso (BR04) cruza student, enrollment y group. El modelo por sí solo no demuestra el cumplimiento; véanse los servicios de alta y reactivación.

## Símbolos

### [audit_log.py](audit_log.py)

- `AuditLog` — Modelo SQLAlchemy. Historial de operaciones con actor, entidad, identificador y cambios registrados.

### [enrollment.py](enrollment.py)

- `Enrollment` — Modelo SQLAlchemy. Matrícula de un estudiante en un grupo, alias, estado y saldo inicial asignado.

### [group.py](group.py)

- `Group` — Modelo SQLAlchemy. Identidad del grupo, curso académico y estado operativo.

### [karma_behavior.py](karma_behavior.py)

- `KarmaBehavior` — Modelo SQLAlchemy. Catálogo de conductas, signo de la puntuación y estado de disponibilidad.

### [karma_level.py](karma_level.py)

- `KarmaLevel` — Modelo SQLAlchemy. Intervalos de nivel, límites inclusivos y privilegios aplicables al saldo vigente.

### [karma_transaction.py](karma_transaction.py)

- `KarmaTransaction` — Modelo SQLAlchemy. Registro y anulación de movimientos con autoría, fechas y puntuación histórica.

### [student.py](student.py)

- `Student` — Modelo SQLAlchemy. Ficha académica del estudiante y vínculo opcional con una cuenta de acceso.

### [system_settings.py](system_settings.py)

- `SystemSettings` — Modelo SQLAlchemy. Curso actual, saldo inicial de nuevas matrículas y modalidad de clasificación.

### [teaching_assignment.py](teaching_assignment.py)

- `TeachingAssignment` — Modelo SQLAlchemy. Asignaciones que delimitan en qué grupos puede operar una cuenta docente.

### [user.py](user.py)

- `User` — Modelo SQLAlchemy. Cuenta de acceso, rol, estado y operaciones de administración.

### [user_session.py](user_session.py)

- `UserSession` — Modelo SQLAlchemy. Sesiones independientes por dispositivo, caducidad y revocación.
