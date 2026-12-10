# app/services

Operaciones de dominio, consultas y transacciones que utilizan los routers.

## Trazabilidad

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | Anexo IV | BR01, BR02, BR03, BR04, BR05, BR06, BR07, BR08, BR09, BR10, BR11, BR12, BR13, BR14, BR15, BR20, BR21, BR22, BR23, CU01, CU02, CU04, CU05, CU06, CU07, CU08, CU09, CU10, CU14, CU15, CU16, CU17, CU18, CU19, CU22, RF01, RF03, RF04, RF05, RF06, RF07, RF08, RF09, RF10, RF11, RF12, RF13, RF14, RF15, RF18, RF19, RF20, RF21, RF22, RF23, RF27, RF31, RF32, RF33, RF35, RF37, RF38, RF39, RF40, RF41, RF43, RF44, RF46, RNF03, RNF04, RNF05, RNF06, RNF11, RNF19, RNF21

Las referencias identifican la responsabilidad o el escenario relacionado. La cobertura de una regla se comprueba en el servicio y sus pruebas.

## Inventario

| Archivo | Responsabilidad | Relación con la PEC2 | Documentación de esta revisión |
|---|---|---|---|
| [__init__.py](__init__.py) | Operaciones de dominio, consultas y transacciones que utilizan los routers. | RNF11 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [animal_alias_service.py](animal_alias_service.py) | Elección de un alias disponible dentro del grupo al matricular al estudiante. | CU16, RF40, BR15 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [auth_service.py](auth_service.py) | Verificación de las credenciales de una cuenta activa. | CU01, RF01, RNF03 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [classroom_credentials_service.py](classroom_credentials_service.py) | Emisión de credenciales temporales de aula y exportación del listado de un grupo autorizado. | CU10, RF43, BR22, RNF05 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |
| [database_backup_service.py](database_backup_service.py) | Generación y descarga administrativa de una instantánea consistente con registro de auditoría. | CU22, RF46, BR23, RNF19 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |
| [enrollment_management.py](enrollment_management.py) | Matrícula de un estudiante en un grupo, alias, estado y saldo inicial asignado. | CU16, RF04, RF31, RF39, RF40, RF41, BR03, BR04, BR05, BR15, BR20 | Docstring de módulo, 0 nuevas de símbolo, 3 ampliadas. |
| [enrollment_service.py](enrollment_service.py) | Matrícula de un estudiante en un grupo, alias, estado y saldo inicial asignado. | CU16, RF04, RF31, RF39, RF40, RF41, BR03, BR04, BR05, BR15, BR20 | Docstring de módulo, 0 nuevas de símbolo, 1 ampliadas. |
| [group_history_export_service.py](group_history_export_service.py) | Exportación CSV por grupo y periodo, con estado de anulación y fechas diferenciadas. | CU09, RF10, RF44, BR06, RNF05 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [group_service.py](group_service.py) | Identidad del grupo, curso académico y estado operativo. | CU15, RF04, BR02 | Docstring de módulo, 2 nuevas de símbolo, 3 ampliadas. |
| [karma_behavior_management.py](karma_behavior_management.py) | Catálogo de conductas, signo de la puntuación y estado de disponibilidad. | CU18, RF05, RF06, RF22, BR09 | Docstring de módulo, 0 nuevas de símbolo, 3 ampliadas. |
| [karma_behavior_service.py](karma_behavior_service.py) | Catálogo de conductas, signo de la puntuación y estado de disponibilidad. | CU18, RF05, RF06, RF22, BR09 | Docstring de módulo, 0 nuevas de símbolo, 1 ampliadas. |
| [karma_cancellation_service.py](karma_cancellation_service.py) | Anulación irreversible del movimiento y escritura del evento de auditoría en la misma transacción. | CU06, RF18, RF19, RF20, BR06, BR08, BR11, RNF06 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas, 1 comentarios de lógica. |
| [karma_level_service.py](karma_level_service.py) | Intervalos de nivel, límites inclusivos y privilegios aplicables al saldo vigente. | CU19, RF12, RF13, RF14, BR12, BR13, BR14 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas, 1 comentarios de lógica. |
| [karma_query_service.py](karma_query_service.py) | Saldo, nivel e historial de la matrícula dentro del ámbito docente. | CU07, RF10, RF11, RF13, RF15, BR06, BR08, BR13 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas, 1 comentarios de lógica. |
| [karma_transaction_service.py](karma_transaction_service.py) | Registro idempotente de una conducta con la puntuación y el nombre vigentes en el momento del alta. | CU05, RF07, RF08, RF09, RF22, BR05, BR06, BR09, BR10, RNF21 | Docstring de módulo, 0 nuevas de símbolo, 1 ampliadas, 3 comentarios de lógica. |
| [password_reset_service.py](password_reset_service.py) | Restablecimiento administrativo de la contraseña y revocación de sesiones anteriores. | CU14, RF37, RF38, BR21 | Docstring de módulo, 1 nuevas de símbolo, 1 ampliadas. |
| [session_cleanup_service.py](session_cleanup_service.py) | Selección y limpieza de sesiones caducadas según el periodo de retención. | RNF04 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [session_service.py](session_service.py) | Sesiones independientes por dispositivo, caducidad y revocación. | CU01, CU02, RF01, RF35, RNF04 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |
| [student_management.py](student_management.py) | Ficha académica del estudiante y vínculo opcional con una cuenta de acceso. | CU16, RF04, BR03 | Docstring de módulo, 2 nuevas de símbolo, 3 ampliadas. |
| [student_service.py](student_service.py) | Ficha académica del estudiante y vínculo opcional con una cuenta de acceso. | CU16, RF04, BR03 | Docstring de módulo, 0 nuevas de símbolo, 1 ampliadas. |
| [teacher_group_service.py](teacher_group_service.py) | Selección de grupos autorizados y listado de matrículas con su karma vigente. | CU04, RF21, RF27, RF33, BR06, BR07 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas, 1 comentarios de lógica. |
| [teacher_group_summary_service.py](teacher_group_summary_service.py) | Indicadores por grupo y periodo, distribución por nivel y conductas frecuentes. | CU08, RF21, RF23, RF27, BR06, BR07 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [teaching_assignment_service.py](teaching_assignment_service.py) | Asignaciones que delimitan en qué grupos puede operar una cuenta docente. | CU17, RF32, RF33, BR06 | Docstring de módulo, 3 nuevas de símbolo, 3 ampliadas. |
| [user_management.py](user_management.py) | Cuenta de acceso, rol, estado y operaciones de administración. | CU14, RF03, BR01, RNF04 | Docstring de módulo, 4 nuevas de símbolo, 2 ampliadas. |
| [user_service.py](user_service.py) | Cuenta de acceso, rol, estado y operaciones de administración. | CU14, RF03, BR01, RNF04 | Docstring de módulo, 0 nuevas de símbolo, 1 ampliadas. |

## Notas de contraste

Las escrituras que usan BEGIN IMMEDIATE dependen de SQLite. Un cambio de motor según RNF12 requiere adaptar también el bloqueo. RF44 y las restricciones por rol de la exportación se detallan en el inventario de la API.

## Símbolos

### [animal_alias_service.py](animal_alias_service.py)

- `next_animal_alias` — Genera un alias único por grupo, incluso si los 18 nombres ya están ocupados.

### [auth_service.py](auth_service.py)

- `authenticate_user` — Valida las credenciales de un usuario.

### [classroom_credentials_service.py](classroom_credentials_service.py)

- `ClassroomCredentialsError` — Error de dominio que interrumpe la operación de emisión de credenciales temporales de aula y exportación del listado de un grupo autorizado.
- `ClassroomCredentialsForbidden` — Error de dominio que interrumpe la operación de emisión de credenciales temporales de aula y exportación del listado de un grupo autorizado.
- `_safe_csv_cell` — Evita que las hojas de cálculo interpreten el valor como una fórmula.
- `generate_classroom_credentials` — Regenera las contraseñas en una transacción y devuelve un único CSV.

### [database_backup_service.py](database_backup_service.py)

- `BackupError` — Error de dominio que interrumpe la operación de generación y descarga administrativa de una instantánea consistente con registro de auditoría.
- `_audit` — Registra en la auditoría la operación de copia de seguridad.
- `create_database_backup` — Devuelve una instantánea validada y el directorio temporal que se debe limpiar.

### [enrollment_management.py](enrollment_management.py)

- `EnrollmentNotFoundError` — La matrícula solicitada no existe.
- `get_checked_enrollment` — Comprueba existencia, concurrencia y curso vigente.
- `audit_enrollment` — Registra una modificación sin incluir datos innecesarios.
- `update_enrollment_alias` — Modifica el alias sin alterar los datos académicos.
- `set_enrollment_active` — Activa o desactiva una matrícula.

### [enrollment_service.py](enrollment_service.py)

- `EnrollmentConflictError` — Conflicto con una matrícula existente.
- `EnrollmentValidationError` — Grupo, estudiante o curso no válido.
- `create_enrollment` — Crea una matrícula y registra su auditoría.

### [group_history_export_service.py](group_history_export_service.py)

- `safe_csv` — Evita que las hojas de cálculo interpreten como fórmulas los campos aportados por usuarios.
- `export_group_history` — Incluye movimientos anulados para garantizar la trazabilidad y se limita al grupo autorizado.

### [group_service.py](group_service.py)

- `GroupConflictError` — Error de dominio que interrumpe la operación de identidad del grupo, curso académico y estado operativo.
- `GroupConfigurationError` — Error de dominio que interrumpe la operación de identidad del grupo, curso académico y estado operativo.
- `create_group` — Crea un grupo y registra la operación.
- `update_group` — Cambia solo el nombre y conserva el ID, el curso, las matrículas y las asignaciones.
- `set_group_active` — Cambia el estado y conserva las matrículas y asignaciones.

### [karma_behavior_management.py](karma_behavior_management.py)

- `BehaviorNotFoundError` — La conducta no existe.
- `BehaviorValidationError` — El tipo y los puntos no son compatibles.
- `get_checked_behavior` — Comprueba existencia y concurrencia.
- `audit_behavior_change` — Registra la operación en AuditLog.
- `update_behavior` — Modifica una conducta sin alterar movimientos históricos.
- `set_behavior_active` — Activa o desactiva una conducta.

### [karma_behavior_service.py](karma_behavior_service.py)

- `BehaviorConflictError` — Ya existe una conducta o se incumple una restricción.
- `create_behavior` — Crea una conducta y registra su auditoría.

### [karma_cancellation_service.py](karma_cancellation_service.py)

- `CancellationNotFoundError` — Movimiento inexistente o no autorizado.
- `CancellationConflictError` — El movimiento ya está anulado o no puede anularse.
- `cancel_karma_transaction` — Anula un movimiento autorizado sin eliminarlo.

### [karma_level_service.py](karma_level_service.py)

- `HasLevelRange` — Interfaz de lectura de los límites inferior y superior de un nivel.
- `KarmaLevelConfigurationError` — Los intervalos de niveles no cubren todos los enteros exactamente una vez.
- `validate_level_coverage` — Devuelve los niveles ordenados o rechaza huecos, solapamientos y extremos cerrados.
- `find_karma_level` — Identifica un único nivel vigente para cualquier saldo entero.
- `find_next_karma_level` — Devuelve el nivel siguiente al saldo actual, si lo hay.

### [karma_query_service.py](karma_query_service.py)

- `KarmaEnrollmentAccessError` — La matrícula no existe o no es accesible.
- `get_authorized_enrollment` — Obtiene una matrícula únicamente si el profesor
- `get_karma_summary` — Calcula el saldo sin almacenar valores derivados.
- `get_karma_history` — Devuelve un historial completo y paginado.

### [karma_transaction_service.py](karma_transaction_service.py)

- `TransactionAccessError` — El profesor no está autorizado.
- `TransactionConflictError` — Existe un conflicto con los datos.
- `TransactionValidationError` — La conducta no es válida.
- `utc_timestamp` — Fecha UTC con precisión de microsegundos.
- `register_karma_transaction` — Registra Karma con autorización e idempotencia.

### [password_reset_service.py](password_reset_service.py)

- `PasswordResetResult` — Respuesta del restablecimiento con el identificador de cuenta y la contraseña temporal de entrega.
- `reset_user_password` — Devuelve el secreto únicamente en esta respuesta, sin guardarlo ni auditarlo.

### [session_cleanup_service.py](session_cleanup_service.py)

- `cleanup_expired_sessions` — Cuenta por defecto las sesiones con expires_at <= cutoff o las elimina si se solicita.

### [session_service.py](session_service.py)

- `IssuedSession` — Secreto e instante de emisión necesarios para firmar la cookie de una sesión recién creada.
- `_token_hash` — Deriva el hash SHA-256 del secreto individual que permite localizar la sesión persistida.
- `create_user_session` — Crea una sesión sin confirmarla; devuelve el secreto y el instante inicial.
- `get_valid_user_session` — Verifica que el identificador sigue activo, pertenece al usuario y no expiró.
- `revoke_user_session` — Revoca solo la sesión indicada. La revocación se confirma con el commit externo.

### [student_management.py](student_management.py)

- `StudentNotFoundError` — Error de dominio que interrumpe la operación de ficha académica del estudiante y vínculo opcional con una cuenta de acceso.
- `get_checked_student` — Comprueba existencia y concurrencia optimista.
- `audit_student_change` — Añade a la sesión el evento de auditoría con los valores anteriores y posteriores de la ficha.
- `update_student` — Modifica datos personales con control de concurrencia.
- `link_student_account` — Vincula una cuenta STUDENT no vinculada previamente.
- `unlink_student_account` — Desvincula una cuenta sin eliminar ningún registro.

### [student_service.py](student_service.py)

- `StudentConflictError` — Conflicto con datos existentes.
- `StudentValidationError` — Datos académicos o vinculación inválidos.
- `create_student` — Registra un estudiante y audita la creación.

### [teacher_group_service.py](teacher_group_service.py)

- `TeacherGroupNotAvailableError` — El grupo no existe o el profesor no tiene acceso.
- `authorized_groups_query` — Consulta base de grupos accesibles para un profesor.
- `get_teacher_groups` — Lista los grupos del profesor y su alumnado activo.
- `get_teacher_group_students` — Devuelve estudiantes activos y saldo de Karma.

### [teacher_group_summary_service.py](teacher_group_summary_service.py)

- `get_teacher_group_summary` — Usa los mismos saldos que el listado y excluye los movimientos anulados.

### [teaching_assignment_service.py](teaching_assignment_service.py)

- `AssignmentNotFoundError` — Error de dominio que interrumpe la operación de asignaciones que delimitan en qué grupos puede operar una cuenta docente.
- `AssignmentValidationError` — Error de dominio que interrumpe la operación de asignaciones que delimitan en qué grupos puede operar una cuenta docente.
- `AssignmentConflictError` — Error de dominio que interrumpe la operación de asignaciones que delimitan en qué grupos puede operar una cuenta docente.
- `audit_assignment` — Registra una operación sobre la asignación.
- `create_assignment` — Asigna un profesor a un grupo.
- `set_assignment_active` — Activa o desactiva una asignación docente.

### [user_management.py](user_management.py)

- `UserNotFoundError` — Error de dominio que interrumpe la operación de cuenta de acceso, rol, estado y operaciones de administración.
- `UserConflictError` — Error de dominio que interrumpe la operación de cuenta de acceso, rol, estado y operaciones de administración.
- `UserValidationError` — Error de dominio que interrumpe la operación de cuenta de acceso, rol, estado y operaciones de administración.
- `audit_change` — Añade a la sesión el evento de auditoría de la cuenta modificada.
- `update_user` — Modifica una cuenta con control de concurrencia.
- `set_user_active` — Activa o desactiva una cuenta sin eliminarla.

### [user_service.py](user_service.py)

- `DuplicateEmailError` — El correo ya pertenece a otra cuenta.
- `UserCreationError` — La base de datos ha rechazado la creación.
- `create_user` — Crea una cuenta y registra su auditoría.
