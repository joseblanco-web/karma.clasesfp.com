# app/schemas

Contratos Pydantic de entrada y salida. Las restricciones sobre varias filas requieren comprobaciones en la base de datos.

## Trazabilidad

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | Anexo IV | BR01, BR02, BR03, BR04, BR05, BR06, BR07, BR08, BR09, BR10, BR11, BR12, BR13, BR14, BR15, BR20, BR21, CU01, CU02, CU03, CU04, CU05, CU06, CU07, CU08, CU09, CU14, CU15, CU16, CU17, CU18, CU19, CU21, RF01, RF02, RF03, RF04, RF05, RF06, RF07, RF08, RF09, RF10, RF11, RF12, RF13, RF14, RF15, RF18, RF19, RF20, RF21, RF22, RF23, RF27, RF31, RF32, RF33, RF35, RF36, RF38, RF39, RF40, RF41, RF44, RF45, RNF04, RNF06, RNF11

Las referencias identifican la responsabilidad o el escenario relacionado. La cobertura de una regla se comprueba en el servicio y sus pruebas.

## Inventario

| Archivo | Responsabilidad | Relación con la PEC2 | Documentación de esta revisión |
|---|---|---|---|
| [__init__.py](__init__.py) | Contratos Pydantic de entrada y salida. Las restricciones sobre varias filas requieren comprobaciones en la base de datos. | RNF11 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [admin_levels_37_3.py](admin_levels_37_3.py) | Intervalos de nivel, límites inclusivos y privilegios aplicables al saldo vigente. | CU19, RF12, RF13, RF14, BR12, BR13, BR14 | Docstring de módulo, 9 nuevas de símbolo, 0 ampliadas. |
| [admin_reports.py](admin_reports.py) | Consultas administrativas de movimientos, saldos y eventos de auditoría. | CU21, RF20, RF45, RNF06, BR11 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [auth.py](auth.py) | Inicio y cierre de sesión y cambio de contraseña de la cuenta autenticada. | CU01, CU02, CU03, RF01, RF02, RF35, RF36, RF38, BR21 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |
| [enrollment.py](enrollment.py) | Matrícula de un estudiante en un grupo, alias, estado y saldo inicial asignado. | CU16, RF04, RF31, RF39, RF40, RF41, BR03, BR04, BR05, BR15, BR20 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |
| [group.py](group.py) | Identidad del grupo, curso académico y estado operativo. | CU15, RF04, BR02 | Docstring de módulo, 3 nuevas de símbolo, 0 ampliadas. |
| [karma_behavior.py](karma_behavior.py) | Catálogo de conductas, signo de la puntuación y estado de disponibilidad. | CU18, RF05, RF06, RF22, BR09 | Docstring de módulo, 4 nuevas de símbolo, 0 ampliadas. |
| [karma_query.py](karma_query.py) | Saldo, nivel e historial de la matrícula dentro del ámbito docente. | CU07, RF10, RF11, RF13, RF15, BR06, BR08, BR13 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [karma_transaction.py](karma_transaction.py) | Registro y anulación de movimientos con autoría, fechas y puntuación histórica. | CU05, CU06, RF07, RF08, RF09, RF18, RF19, RF20, BR09, BR10, BR11 | Docstring de módulo, 3 nuevas de símbolo, 0 ampliadas. |
| [student.py](student.py) | Ficha académica del estudiante y vínculo opcional con una cuenta de acceso. | CU16, RF04, BR03 | Docstring de módulo, 6 nuevas de símbolo, 0 ampliadas. |
| [teacher_group.py](teacher_group.py) | Selección de grupos, alumnado, resumen de karma e historial exportable. | CU04, CU08, CU09, RF21, RF23, RF27, RF44, BR06, BR07 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |
| [teaching_assignment.py](teaching_assignment.py) | Asignaciones que delimitan en qué grupos puede operar una cuenta docente. | CU17, RF32, RF33, BR06 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [user.py](user.py) | Cuenta de acceso, rol, estado y operaciones de administración. | CU14, RF03, BR01, RNF04 | Docstring de módulo, 11 nuevas de símbolo, 0 ampliadas. |

## Notas de contraste

La validación de un cuerpo JSON no puede acreditar que un alias esté libre en su grupo (BR15) ni que una asignación esté activa (BR06). Estas condiciones se resuelven con datos persistidos.

## Símbolos

### [admin_levels_37_3.py](admin_levels_37_3.py)

- `LevelValues` — Nombre, privilegios, indicador y límites de puntos admitidos para el alta de un nivel.
- `LevelRead` — Valores del nivel persistido junto con su identificador.
- `LevelChanges` — Campos del nivel que se pueden modificar en una actualización parcial.
- `LevelUpdate` — Cambios solicitados y estado previo utilizado para detectar modificaciones concurrentes.
- `LevelInterval` — Identidad y límites exactos. NULL representa un extremo abierto.
- `LevelIntervalsUpdate` — Reasigna todos los límites en una sola transacción atómica.
- `trim` — Elimina espacios al principio y al final de los valores de texto.
- `validate_range` — Rechaza un intervalo cuyo mínimo sea mayor que su máximo.
- `trim` — Elimina espacios al principio y al final de los valores de texto.
- `nonempty` — Exige al menos un cambio y comprueba los campos que no admiten valores nulos.
- `valid_interval` — Comprueba el orden de los extremos cuando ambos están definidos.

### [admin_reports.py](admin_reports.py)

- `AdminKarmaPage` — Listado paginado de movimientos de Karma.
- `AuditLogRead` — Registro de auditoría para el administrador.
- `AuditLogPage` — Listado paginado de eventos de auditoría.

### [auth.py](auth.py)

- `LoginRequest` — Datos necesarios para iniciar sesión.
- `ChangePasswordRequest` — Datos necesarios para cambiar la contraseña.
- `normalize_email` — Normaliza el correo de entrada antes de validar el modelo.
- `validate_passwords` — Comprueba que la nueva contraseña y su confirmación coincidan.

### [enrollment.py](enrollment.py)

- `EnrollmentCreate` — Datos para matricular un estudiante.
- `EnrollmentRead` — Datos de una matrícula.
- `EnrollmentAliasChanges` — Modificación permitida sobre una matrícula.
- `EnrollmentUpdateRequest` — Modifica el alias con control de concurrencia.
- `EnrollmentStatusRequest` — Solicita un cambio de estado.
- `normalize_alias` — Normaliza el alias antes de validar el formato admitido.
- `normalize_alias` — Normaliza el alias antes de validar el formato admitido.

### [group.py](group.py)

- `GroupCreate` — Datos necesarios para crear un grupo.
- `GroupUpdate` — Cambia el nombre del grupo y conserva el curso y sus relaciones.
- `GroupRead` — Datos públicos de un grupo académico.
- `normalize_name` — Normaliza el nombre recibido antes de validar sus restricciones.
- `validate_academic_year` — Comprueba el formato de curso académico que acepta el esquema.
- `normalize_name` — Normaliza el nombre recibido antes de validar sus restricciones.

### [karma_behavior.py](karma_behavior.py)

- `KarmaBehaviorCreate` — Datos necesarios para crear una conducta.
- `KarmaBehaviorRead` — Datos de una conducta devueltos por la API.
- `KarmaBehaviorChanges` — Campos modificables de una conducta.
- `KarmaBehaviorUpdateRequest` — Edición con comprobación del estado original.
- `KarmaBehaviorStatusRequest` — Activación o desactivación con control de concurrencia.
- `normalize_name` — Normaliza el nombre recibido antes de validar sus restricciones.
- `validate_points` — Comprueba que el signo de la puntuación sea compatible con el tipo de conducta.
- `normalize_name` — Normaliza el nombre recibido antes de validar sus restricciones.
- `validate_changes` — Comprueba que la petición incluya cambios admitidos antes de aplicar la actualización.

### [karma_query.py](karma_query.py)

- `KarmaSummaryRead` — Resumen del Karma de una matrícula.
- `KarmaMovementRead` — Movimiento mostrado en el historial.
- `KarmaHistoryPage` — Página de movimientos de una matrícula.

### [karma_transaction.py](karma_transaction.py)

- `KarmaTransactionCreate` — Datos necesarios para registrar Karma.
- `KarmaTransactionRead` — Datos de un movimiento de Karma.
- `KarmaTransactionCancelRequest` — Solicitud de anulación de un movimiento.
- `validate_occurrence_timezone` — Exige una fecha con zona horaria y la convierte a UTC para comparar instantes.
- `normalize_observation` — Elimina espacios exteriores de la observación antes de validar el campo.
- `normalize_reason` — Elimina espacios exteriores del motivo de anulación antes de validar el campo.

### [student.py](student.py)

- `StudentCreate` — Datos necesarios para registrar un estudiante.
- `StudentRead` — Datos del estudiante devueltos por la API.
- `StudentChanges` — Campos académicos modificables.
- `StudentUpdateRequest` — Datos de la modificación y estado previo de la ficha académica.
- `StudentLinkAccountRequest` — Cuenta que se vinculará al estudiante y estado esperado de la ficha.
- `StudentUnlinkAccountRequest` — Estado esperado de la ficha antes de desvincular su cuenta.
- `normalize_text` — Normaliza los campos de texto antes de aplicar las restricciones del esquema.
- `normalize_text` — Normaliza los campos de texto antes de aplicar las restricciones del esquema.
- `validate_changes` — Comprueba que la petición incluya cambios admitidos antes de aplicar la actualización.

### [teacher_group.py](teacher_group.py)

- `TeacherGroupRead` — Grupo asignado al profesor.
- `TeacherGroupStudentRead` — Estudiante matriculado en un grupo docente.
- `LevelDistributionRead` — Número de matrículas que pertenecen a un nivel en el grupo consultado.
- `FrequentBehaviorRead` — Conducta y frecuencia en el periodo del resumen.
- `TeacherGroupSummaryRead` — Indicadores agregados del grupo para las matrículas activas.

### [teaching_assignment.py](teaching_assignment.py)

- `TeachingAssignmentCreate` — Datos para asignar un profesor a un grupo.
- `TeachingAssignmentRead` — Datos públicos de una asignación docente.
- `TeachingAssignmentStatusRequest` — Cambio de estado con control de concurrencia.

### [user.py](user.py)

- `UserRead` — Datos públicos de una cuenta de usuario.
- `AdminBootstrap` — Datos para crear el primer administrador.
- `UserCreate` — Datos para crear una cuenta desde administración.
- `UserEditSnapshot` — Estado de la cuenta cuando se abrió el formulario.
- `UserChanges` — Campos que el administrador puede modificar.
- `UserUpdateRequest` — Cambios solicitados en la cuenta y estado previo conocido por el administrador.
- `UserStatusRequest` — Estado de activación que se espera encontrar al modificar la cuenta.
- `normalize_email` — Normaliza el correo de entrada antes de validar el modelo.
- `normalize_name` — Normaliza el nombre recibido antes de validar sus restricciones.
- `strip_email` — Elimina espacios exteriores del correo antes de comprobar su formato.
- `lowercase_email` — Convierte la dirección validada a minúsculas.
- `normalize_name` — Normaliza el nombre recibido antes de validar sus restricciones.
- `validate_data` — Valida conjuntamente los campos de creación de cuenta antes de enviarlos al servicio.
- `normalize_email` — Normaliza el correo de entrada antes de validar el modelo.
- `normalize_names` — Elimina los espacios exteriores de los campos de nombre y apellidos.
- `validate_changes` — Comprueba que la petición incluya cambios admitidos antes de aplicar la actualización.
