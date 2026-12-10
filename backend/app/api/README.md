# app/api

Adaptación HTTP. Los routers comprueban dependencias de acceso, validan peticiones y devuelven respuestas o errores HTTP.

## Trazabilidad

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | Anexo IV | BR01, BR02, BR03, BR04, BR05, BR06, BR07, BR08, BR09, BR10, BR11, BR12, BR13, BR14, BR15, BR16, BR17, BR18, BR19, BR20, BR21, BR22, BR23, CU01, CU02, CU03, CU04, CU05, CU06, CU07, CU08, CU09, CU10, CU11, CU12, CU13, CU14, CU15, CU16, CU17, CU18, CU19, CU20, CU21, CU22, RF01, RF02, RF03, RF04, RF05, RF06, RF07, RF08, RF09, RF10, RF11, RF12, RF13, RF14, RF15, RF16, RF17, RF18, RF19, RF20, RF21, RF22, RF23, RF24, RF25, RF26, RF27, RF28, RF29, RF30, RF31, RF32, RF33, RF34, RF35, RF36, RF37, RF38, RF39, RF40, RF41, RF42, RF43, RF44, RF45, RF46, RNF04, RNF05, RNF06, RNF11, RNF16, RNF17, RNF19

Las referencias identifican la responsabilidad o el escenario relacionado. La cobertura de una regla se comprueba en el servicio y sus pruebas.

## Inventario

| Archivo | Responsabilidad | Relación con la PEC2 | Documentación de esta revisión |
|---|---|---|---|
| [__init__.py](__init__.py) | Adaptación HTTP. Los routers comprueban dependencias de acceso, validan peticiones y devuelven respuestas o errores HTTP. | RNF11 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [admin.py](admin.py) | Administración de cuentas, estados, permisos y restablecimiento de contraseñas. | CU14, RF03, RF37, RF38, BR01, BR21, RNF04 | Docstring de módulo, 6 nuevas de símbolo, 3 ampliadas. |
| [admin_backup.py](admin_backup.py) | Generación y descarga administrativa de una instantánea consistente con registro de auditoría. | CU22, RF46, BR23, RNF19 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [admin_behaviors.py](admin_behaviors.py) | Catálogo de conductas, signo de la puntuación y estado de disponibilidad. | CU18, RF05, RF06, RF22, BR09 | Docstring de módulo, 4 nuevas de símbolo, 3 ampliadas. |
| [admin_enrollments.py](admin_enrollments.py) | Matrícula de un estudiante en un grupo, alias, estado y saldo inicial asignado. | CU16, RF04, RF31, RF39, RF40, RF41, BR03, BR04, BR05, BR15, BR20 | Docstring de módulo, 4 nuevas de símbolo, 3 ampliadas. |
| [admin_groups.py](admin_groups.py) | Identidad del grupo, curso académico y estado operativo. | CU15, RF04, BR02 | Docstring de módulo, 3 nuevas de símbolo, 3 ampliadas. |
| [admin_levels_37_3.py](admin_levels_37_3.py) | Intervalos de nivel, límites inclusivos y privilegios aplicables al saldo vigente. | CU19, RF12, RF13, RF14, BR12, BR13, BR14 | Docstring de módulo, 10 nuevas de símbolo, 1 ampliadas, 1 comentarios de lógica. |
| [admin_reports.py](admin_reports.py) | Consultas administrativas de movimientos, saldos y eventos de auditoría. | CU21, RF20, RF45, RNF06, BR11 | Docstring de módulo, 0 nuevas de símbolo, 4 ampliadas. |
| [admin_students.py](admin_students.py) | Ficha académica del estudiante y vínculo opcional con una cuenta de acceso. | CU16, RF04, BR03 | Docstring de módulo, 4 nuevas de símbolo, 3 ampliadas. |
| [admin_system_37_3.py](admin_system_37_3.py) | Curso actual, saldo inicial de nuevas matrículas y modalidad de clasificación. | CU20, RF34, RF42, BR07, BR18, BR20, RNF16 | Docstring de módulo, 6 nuevas de símbolo, 0 ampliadas. |
| [admin_teaching_assignments.py](admin_teaching_assignments.py) | Asignaciones que delimitan en qué grupos puede operar una cuenta docente. | CU17, RF32, RF33, BR06 | Docstring de módulo, 4 nuevas de símbolo, 2 ampliadas. |
| [auth.py](auth.py) | Inicio y cierre de sesión y cambio de contraseña de la cuenta autenticada. | CU01, CU02, CU03, RF01, RF02, RF35, RF36, RF38, BR21 | Docstring de módulo, 2 nuevas de símbolo, 4 ampliadas. |
| [classroom_credentials.py](classroom_credentials.py) | Emisión de credenciales temporales de aula y exportación del listado de un grupo autorizado. | CU10, RF43, BR22, RNF05 | Docstring de módulo, 0 nuevas de símbolo, 1 ampliadas. |
| [dependencies.py](dependencies.py) | Obtención de la cuenta autenticada y control de rol y cambio obligatorio de contraseña. | CU01, CU03, RF02, RF38, RNF04, BR21 | Docstring de módulo, 3 nuevas de símbolo, 1 ampliadas. |
| [group_ranking.py](group_ranking.py) | Clasificación del grupo, posiciones compartidas y visibilidad según rol y modo proyector. | CU13, RF24, RF25, RF26, RF27, RF42, BR17, BR18, BR19, RNF17 | Docstring de módulo, 14 nuevas de símbolo, 1 ampliadas, 1 comentarios de lógica. |
| [student_account_portal.py](student_account_portal.py) | Vinculación de cuenta, consulta del karma propio y modificación del alias de la matrícula activa. | CU11, CU12, CU16, RF16, RF17, RF28, RF29, RF30, BR08, BR15, BR16 | Docstring de módulo, 12 nuevas de símbolo, 0 ampliadas. |
| [teacher_behavior_catalog.py](teacher_behavior_catalog.py) | Consulta docente del catálogo activo para seleccionar la conducta de un movimiento. | CU05, RF07, RF05, BR09 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |
| [teacher_enrollments.py](teacher_enrollments.py) | Saldo, nivel e historial de la matrícula dentro del ámbito docente. | CU07, RF10, RF11, RF13, RF15, BR06, BR08, BR13 | Docstring de módulo, 0 nuevas de símbolo, 2 ampliadas. |
| [teacher_groups.py](teacher_groups.py) | Selección de grupos, alumnado, resumen de karma e historial exportable. | CU04, CU08, CU09, RF21, RF23, RF27, RF44, BR06, BR07 | Docstring de módulo, 0 nuevas de símbolo, 4 ampliadas. |
| [teacher_karma.py](teacher_karma.py) | Registro y anulación de movimientos con autoría, fechas y puntuación histórica. | CU05, CU06, RF07, RF08, RF09, RF18, RF19, RF20, BR09, BR10, BR11 | Docstring de módulo, 0 nuevas de símbolo, 2 ampliadas. |

## Notas de contraste

RF44 contempla exportaciones administrativas dentro del ámbito autorizado. La ruta CSV de teacher_groups.py exige TEACHER; admin_reports.py ofrece consultas JSON. BR23 requiere transporte seguro para la copia: la ruta comprueba el rol y envía cabeceras de caché, pero la terminación TLS depende del despliegue.

## Símbolos

### [admin.py](admin.py)

- `check_admin_access` — Comprueba que el usuario tiene permisos de administración.
- `create_user_endpoint` — Crea una cuenta de profesor o estudiante.
- `list_users` — Consulta las cuentas de usuario.
- `user_management_http_error` — Convierte errores del dominio en respuestas HTTP.
- `get_user_endpoint` — Consultar un usuario.
- `update_user_endpoint` — Modificar un usuario.
- `activate_user` — Activar un usuario.
- `deactivate_user` — Desactivar un usuario.
- `AdminPasswordResetRequest` — Datos que la ruta administrativa exige antes de restablecer la contraseña.
- `reset_password_endpoint` — Restablecer la contraseña de un usuario.

### [admin_backup.py](admin_backup.py)

- `download_backup` — Descargar la copia de seguridad.

### [admin_behaviors.py](admin_behaviors.py)

- `list_behaviors` — Consulta el catálogo de conductas.
- `get_behavior` — Consulta una conducta por su identificador.
- `create_behavior_endpoint` — Crea una conducta positiva o negativa.
- `behavior_management_error` — Traduce el error de dominio al estado HTTP que devuelve la ruta.
- `update_behavior_endpoint` — Modificar una conducta.
- `activate_behavior` — Activar una conducta.
- `deactivate_behavior` — Desactivar una conducta.

### [admin_enrollments.py](admin_enrollments.py)

- `list_enrollments` — Lista matrículas con filtros opcionales.
- `get_enrollment` — Consulta una matrícula por su identificador.
- `create_enrollment_endpoint` — Matricula un estudiante en un grupo.
- `enrollment_management_error` — Traduce el error de dominio al estado HTTP que devuelve la ruta.
- `update_enrollment_endpoint` — Modificar una matrícula.
- `activate_enrollment` — Activar una matrícula.
- `deactivate_enrollment` — Desactivar una matrícula.

### [admin_groups.py](admin_groups.py)

- `list_groups` — Consulta los grupos académicos.
- `create_group_endpoint` — Crea un grupo académico.
- `update_group_endpoint` — Cambia el nombre del grupo y conserva el curso y sus relaciones.
- `GroupStateRequest` — Estado de grupo que el administrador espera encontrar al activar o desactivar.
- `activate_group_endpoint` — Activar un grupo.
- `deactivate_group_endpoint` — Desactivar un grupo.

### [admin_levels_37_3.py](admin_levels_37_3.py)

- `snapshot` — Devuelve los campos auditables del nivel antes de aplicar cambios.
- `utc_now` — Devuelve la hora UTC con microsegundos en el formato utilizado por SQLite.
- `add_log` — Añade a la sesión el estado anterior y posterior del nivel. La operación que lo modifica confirma la transacción.
- `check_no_overlap` — Compara los límites inclusivos con los niveles existentes, salvo exclude_id. Rechaza un intervalo invertido o solapado.
- `get_one` — Recupera el nivel por su identificador o responde con HTTP 404.
- `check_expected` — Compara la instantánea del cliente con el nivel vigente. Devuelve el estado previo o rechaza el cambio con HTTP 409.
- `list_levels` — Listar niveles.
- `read_level` — Consultar un nivel.
- `create_level` — Crear un nivel.
- `update_level` — Modificar un nivel.
- `update_all_level_intervals` — Reasigna límites adyacentes y permite incorporar nuevos niveles. BEGIN IMMEDIATE evita intercalar cambios concurrentes que parten de los mismos datos.

### [admin_reports.py](admin_reports.py)

- `list_admin_karma_transactions` — Consulta movimientos de todos los grupos y cursos.
- `get_admin_karma_transaction` — Consulta los detalles de un movimiento.
- `get_admin_karma_summary` — Consulta el saldo de cualquier matrícula,
- `list_admin_audit_logs` — Consulta el historial de auditoría.

### [admin_students.py](admin_students.py)

- `list_students` — Consulta y filtra estudiantes.
- `get_student` — Obtiene un estudiante por su identificador.
- `create_student_endpoint` — Registra un estudiante.
- `student_management_error` — Traduce el error de dominio al estado HTTP que devuelve la ruta.
- `update_student_endpoint` — Modificar un estudiante.
- `link_account_endpoint` — Vincular una cuenta.
- `unlink_account_endpoint` — Desvincular una cuenta.

### [admin_system_37_3.py](admin_system_37_3.py)

- `SystemRead` — Valores de la configuración global que devuelve la API.
- `SystemChanges` — Cambios parciales de configuración y estado previo que debe seguir vigente al guardar.
- `current` — Obtiene el registro único de configuración global.
- `read_system` — Consultar la configuración del sistema.
- `patch_system` — Modificar la configuración del sistema.
- `validate_update` — Valida los cambios de configuración enviados junto al estado esperado.

### [admin_teaching_assignments.py](admin_teaching_assignments.py)

- `assignment_http_error` — Traduce el error de dominio al estado HTTP que devuelve la ruta.
- `list_assignments` — Consulta las asignaciones docentes.
- `get_assignment` — Consulta una asignación concreta.
- `create_assignment_endpoint` — Crear una asignación docente.
- `activate_assignment` — Activar una asignación docente.
- `deactivate_assignment` — Desactivar una asignación docente.

### [auth.py](auth.py)

- `check_request_origin` — Comprueba la cabecera de petición y el origen del navegador.
- `set_session_cookie` — Adjunta a la respuesta la cookie que contiene el identificador de sesión firmado.
- `login` — Autentica y crea una fila UserSession por inicio de sesión.
- `me` — Devuelve la cuenta resuelta por la dependencia de autenticación.
- `logout` — Revoca solo la cookie actual; es idempotente.
- `change_password` — Cambia credenciales e invalida todas las sesiones anteriores.

### [classroom_credentials.py](classroom_credentials.py)

- `export_classroom_credentials` — ATENCIÓN: invalida las contraseñas anteriores de todo el grupo.

### [dependencies.py](dependencies.py)

- `get_db` — Proporciona una sesión de base de datos.
- `get_authenticated_user` — Verifica cookie, usuario, versión y revocación individual.
- `require_ready_user` — Exige que la cuenta autenticada haya completado el cambio obligatorio de contraseña.
- `require_roles` — Construye la dependencia de FastAPI que comprueba los roles permitidos en la ruta.
- `check_role` — Devuelve la cuenta si su rol está autorizado o interrumpe la petición.

### [group_ranking.py](group_ranking.py)

- `RankingGroup` — Identificación pública de un grupo disponible para la clasificación.
- `RankingEntry` — Fila de clasificación con posición, saldo, nivel e identidad según la visibilidad autorizada.
- `RankingData` — Clasificación de un grupo con el modo de visibilidad y las entradas ordenadas.
- `_error` — Interrumpe la operación con el estado HTTP y el mensaje indicados.
- `_settings` — Lee la configuración global y rechaza una clasificación desactivada o con un modo desconocido.
- `competition_positions` — Para puntuaciones en orden descendente: 1, 2, 2, 4.
- `_authorized_group` — Resuelve el grupo del curso indicado y verifica el ámbito de la cuenta que lo solicita.
- `_current_student_group` — Resuelve el grupo actual mediante la cuenta vinculada y su matrícula activa.
- `_level_for` — Selecciona el nivel cuyo intervalo contiene la puntuación.
- `_ranking` — Ordena las matrículas por puntuación, asigna posiciones compartidas y selecciona los campos visibles.
- `_no_cache` — Marca la respuesta de clasificación para impedir que se almacenen datos personales en caché.
- `available_groups` — Consultar los grupos disponibles.
- `student_ranking` — Consultar la clasificación del grupo del alumno.
- `projector_ranking` — Consultar la clasificación en modo proyector.
- `group_ranking` — Consultar la clasificación del grupo.

### [student_account_portal.py](student_account_portal.py)

- `StudentAccountLink` — Identificador de la cuenta que se desea vincular. Un valor nulo solicita la desvinculación.
- `api_error` — Interrumpe la operación con el estado HTTP y el mensaje indicados.
- `utc_now` — Devuelve la hora UTC con microsegundos en el formato utilizado por SQLite.
- `link_account` — Vincular, sustituir o desvincular la cuenta de un alumno.
- `own_enrollment` — Resuelve la matrícula activa de la cuenta en el curso actual y rechaza resultados ausentes o ambiguos.
- `current_balance` — Suma al saldo inicial los puntos aplicados de los movimientos que siguen activos.
- `level_dict` — Convierte un nivel en los campos públicos que consume la ficha del alumno.
- `my_karma_summary` — Consultar el karma del alumno autenticado.
- `my_karma_transactions` — Consultar el historial de karma del alumno autenticado.
- `StudentAliasUpdate` — CU12 — Alias propuesto y alias que vio el alumno antes del cambio.
- `StudentAliasResult` — Alias que queda en la matrícula e indicador de si se modificó.
- `change_own_alias` — CU12 — Cambiar el alias de la matrícula activa del alumno autenticado.
- `strip_alias` — Elimina espacios exteriores antes de comprobar el formato del alias.

### [teacher_behavior_catalog.py](teacher_behavior_catalog.py)

- `TeacherBehaviorRead` — Datos de una conducta activa que el docente puede seleccionar al registrar karma.
- `list_teacher_behaviors` — Listar las conductas activas disponibles para registrar Karma.

### [teacher_enrollments.py](teacher_enrollments.py)

- `karma_summary_endpoint` — Consulta el saldo de una matrícula autorizada.
- `karma_history_endpoint` — Consulta el historial paginado del estudiante.

### [teacher_groups.py](teacher_groups.py)

- `list_my_groups` — Grupos asignados al profesor autenticado.
- `list_my_group_students` — Alumnado y saldo de un grupo autorizado.
- `group_summary_endpoint` — Consulta el resumen de karma del grupo docente.
- `export_group_karma_history_endpoint` — Descarga el historial completo o filtrado, incluidos los movimientos anulados.

### [teacher_karma.py](teacher_karma.py)

- `register_transaction_endpoint` — Registra un movimiento o recupera un reintento.
- `cancel_transaction_endpoint` — Anula un movimiento de Karma autorizado.
