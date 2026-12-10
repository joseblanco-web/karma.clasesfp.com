# tests

Pruebas de contratos HTTP, reglas de dominio, persistencia, permisos y recuperación.

## Trazabilidad

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | Anexo IV | BR01, BR02, BR05, BR06, BR07, BR08, BR09, BR10, BR11, BR12, BR13, BR14, BR15, BR16, BR18, BR20, BR21, BR22, BR23, CU01, CU02, CU03, CU05, CU06, CU07, CU08, CU09, CU10, CU11, CU12, CU14, CU15, CU16, CU17, CU19, CU20, CU21, CU22, RF01, RF02, RF03, RF04, RF05, RF07, RF08, RF09, RF10, RF11, RF12, RF13, RF14, RF15, RF16, RF17, RF18, RF19, RF20, RF21, RF22, RF23, RF27, RF28, RF29, RF30, RF32, RF33, RF34, RF35, RF36, RF37, RF38, RF40, RF42, RF43, RF44, RF45, RF46, RNF04, RNF05, RNF06, RNF11, RNF16, RNF19, RNF21

Las referencias identifican la responsabilidad o el escenario relacionado. La cobertura de una regla se comprueba en el servicio y sus pruebas.

## Inventario

| Archivo | Responsabilidad | Relación con la PEC2 | Documentación de esta revisión |
|---|---|---|---|
| [__init__.py](__init__.py) | Pruebas de contratos HTTP, reglas de dominio, persistencia, permisos y recuperación. | RNF11 | Docstring de módulo, 0 nuevas de símbolo, 0 ampliadas. |
| [test_admin_permissions.py](test_admin_permissions.py) | Pruebas de obtención de la cuenta autenticada y control de rol y cambio obligatorio de contraseña. | CU01, CU03, RF02, RF38, RNF04, BR21 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [test_api_error_contract.py](test_api_error_contract.py) | Pruebas de representación de errores HTTP y de validación que consume el cliente. | RNF11 | Docstring de módulo, 13 nuevas de símbolo, 0 ampliadas. |
| [test_api_read_contract.py](test_api_read_contract.py) | Pruebas de consultas administrativas de movimientos, saldos y eventos de auditoría. | CU21, RF20, RF45, RNF06, BR11 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |
| [test_assignment_cu17.py](test_assignment_cu17.py) | Pruebas de asignaciones que delimitan en qué grupos puede operar una cuenta docente. | CU17, RF32, RF33, BR06 | Docstring de módulo, 1 nuevas de símbolo, 0 ampliadas. |
| [test_auth_password_expiry.py](test_auth_password_expiry.py) | Pruebas de inicio y cierre de sesión y cambio de contraseña de la cuenta autenticada. | CU01, CU02, CU03, RF01, RF02, RF35, RF36, RF38, BR21 | Docstring de módulo, 9 nuevas de símbolo, 0 ampliadas. |
| [test_auth_revocation.py](test_auth_revocation.py) | Pruebas de sesiones independientes por dispositivo, caducidad y revocación. | CU01, CU02, RF01, RF35, RNF04 | Docstring de módulo, 4 nuevas de símbolo, 0 ampliadas. |
| [test_auth_sessions.py](test_auth_sessions.py) | Pruebas de firma de la cookie y validación de su estructura, antigüedad e inactividad. | CU01, CU02, RF01, RF35, RNF04 | Docstring de módulo, 7 nuevas de símbolo, 0 ampliadas. |
| [test_auto_animal_alias_cu16.py](test_auto_animal_alias_cu16.py) | Pruebas de elección de un alias disponible dentro del grupo al matricular al estudiante. | CU16, RF40, BR15 | Docstring de módulo, 4 nuevas de símbolo, 0 ampliadas. |
| [test_backup_database.py](test_backup_database.py) | Pruebas de creación y verificación de una copia de SQLite desde la línea de comandos. | CU22, RF46, RNF19, BR23 | Docstring de módulo, 5 nuevas de símbolo, 0 ampliadas. |
| [test_cancellation_audit_cu21.py](test_cancellation_audit_cu21.py) | Pruebas de consultas administrativas de movimientos, saldos y eventos de auditoría. | CU21, RF20, RF45, RNF06, BR11 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |
| [test_classroom_credentials_cu10.py](test_classroom_credentials_cu10.py) | Pruebas de emisión de credenciales temporales de aula y exportación del listado de un grupo autorizado. | CU10, RF43, BR22, RNF05 | Docstring de módulo, 5 nuevas de símbolo, 0 ampliadas. |
| [test_database_backup_cu22.py](test_database_backup_cu22.py) | Pruebas de generación y descarga administrativa de una instantánea consistente con registro de auditoría. | CU22, RF46, BR23, RNF19 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |
| [test_group_activation_cu15.py](test_group_activation_cu15.py) | Pruebas de identidad del grupo, curso académico y estado operativo. | CU15, RF04, BR02 | Docstring de módulo, 3 nuevas de símbolo, 0 ampliadas. |
| [test_group_edit_cu15.py](test_group_edit_cu15.py) | Pruebas de identidad del grupo, curso académico y estado operativo. | CU15, RF04, BR02 | Docstring de módulo, 3 nuevas de símbolo, 0 ampliadas. |
| [test_group_history_export_cu09.py](test_group_history_export_cu09.py) | Pruebas de exportación CSV por grupo y periodo, con estado de anulación y fechas diferenciadas. | CU09, RF10, RF44, BR06, RNF05 | Docstring de módulo, 7 nuevas de símbolo, 0 ampliadas. |
| [test_group_summary_cu08.py](test_group_summary_cu08.py) | Pruebas de indicadores por grupo y periodo, distribución por nivel y conductas frecuentes. | CU08, RF21, RF23, RF27, BR06, BR07 | Docstring de módulo, 9 nuevas de símbolo, 0 ampliadas. |
| [test_karma_end_to_end.py](test_karma_end_to_end.py) | Pruebas de registro y anulación de movimientos con autoría, fechas y puntuación histórica. | CU05, CU06, RF07, RF08, RF09, RF18, RF19, RF20, BR09, BR10, BR11 | Docstring de módulo, 12 nuevas de símbolo, 0 ampliadas. |
| [test_karma_levels_cu19.py](test_karma_levels_cu19.py) | Pruebas de intervalos de nivel, límites inclusivos y privilegios aplicables al saldo vigente. | CU19, RF12, RF13, RF14, BR12, BR13, BR14 | Docstring de módulo, 6 nuevas de símbolo, 0 ampliadas. |
| [test_openapi_contract.py](test_openapi_contract.py) | Pruebas de exportación del contrato público generado por FastAPI para el cliente y las pruebas. | RNF11 | Docstring de módulo, 8 nuevas de símbolo, 0 ampliadas. |
| [test_openapi_errors.py](test_openapi_errors.py) | Pruebas de representación de errores HTTP y de validación que consume el cliente. | RNF11 | Docstring de módulo, 18 nuevas de símbolo, 0 ampliadas. |
| [test_password_reset_cu14.py](test_password_reset_cu14.py) | Pruebas de restablecimiento administrativo de la contraseña y revocación de sesiones anteriores. | CU14, RF37, RF38, BR21 | Docstring de módulo, 4 nuevas de símbolo, 0 ampliadas. |
| [test_restore_database.py](test_restore_database.py) | Pruebas de previsualización y restauración controlada de una instantánea, con invalidación de sesiones. | RNF19 | Docstring de módulo, 5 nuevas de símbolo, 0 ampliadas. |
| [test_retroactive_karma_cu05.py](test_retroactive_karma_cu05.py) | Pruebas de registro idempotente de una conducta con la puntuación y el nombre vigentes en el momento del alta. | CU05, RF07, RF08, RF09, RF22, BR05, BR06, BR09, BR10, RNF21 | Docstring de módulo, 4 nuevas de símbolo, 0 ampliadas. |
| [test_session_cleanup.py](test_session_cleanup.py) | Pruebas de selección y limpieza de sesiones caducadas según el periodo de retención. | RNF04 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |
| [test_session_service.py](test_session_service.py) | Pruebas de sesiones independientes por dispositivo, caducidad y revocación. | CU01, CU02, RF01, RF35, RNF04 | Docstring de módulo, 5 nuevas de símbolo, 0 ampliadas. |
| [test_student_alias_cu12.py](test_student_alias_cu12.py) | Pruebas de vinculación de cuenta, consulta del karma propio y modificación del alias de la matrícula activa. | CU11, CU12, CU16, RF16, RF17, RF28, RF29, RF30, BR08, BR15, BR16 | Docstring de módulo, 13 nuevas de símbolo, 0 ampliadas. |
| [test_student_detail_cu07.py](test_student_detail_cu07.py) | Pruebas de saldo, nivel e historial de la matrícula dentro del ámbito docente. | CU07, RF10, RF11, RF13, RF15, BR06, BR08, BR13 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |
| [test_system_settings_concurrency_cu20.py](test_system_settings_concurrency_cu20.py) | Pruebas de curso actual, saldo inicial de nuevas matrículas y modalidad de clasificación. | CU20, RF34, RF42, BR07, BR18, BR20, RNF16 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |
| [test_teacher_behavior_catalog.py](test_teacher_behavior_catalog.py) | Pruebas de consulta docente del catálogo activo para seleccionar la conducta de un movimiento. | CU05, RF07, RF05, BR09 | Docstring de módulo, 4 nuevas de símbolo, 0 ampliadas. |
| [test_teacher_multiple_karma.py](test_teacher_multiple_karma.py) | Pruebas de registro idempotente de una conducta con la puntuación y el nombre vigentes en el momento del alta. | CU05, RF07, RF08, RF09, RF22, BR05, BR06, BR09, BR10, RNF21 | Docstring de módulo, 5 nuevas de símbolo, 0 ampliadas. |
| [test_user_management.py](test_user_management.py) | Pruebas de cuenta de acceso, rol, estado y operaciones de administración. | CU14, RF03, BR01, RNF04 | Docstring de módulo, 2 nuevas de símbolo, 0 ampliadas. |

## Notas de contraste

La prueba de copia activa WAL expresamente en su base de prueba. Acredita la copia de datos en WAL; no verifica el modo que se activa al instalar una base nueva. Las pruebas funcionales tampoco miden el objetivo de latencia de RNF10.

## Símbolos

### [test_admin_permissions.py](test_admin_permissions.py)

- `client` — Cliente HTTP aislado para cada prueba.
- `simulate_user` — Simula un usuario autenticado.
- `test_admin_can_access` — El administrador puede acceder.
- `test_non_admin_cannot_access` — Profesores y estudiantes no pueden administrar.
- `test_password_change_required` — Se bloquea una cuenta con cambio pendiente.
- `test_unauthenticated_user_cannot_access` — No se permite acceder sin sesión.
- `override` — Devuelve la cuenta simulada que sustituye a la dependencia de autenticación en la prueba.

### [test_api_error_contract.py](test_api_error_contract.py)

- `InputPayload` — Modelo de entrada del servidor de prueba para comprobar errores de validación.
- `client` — Construye el cliente HTTP utilizado en este escenario.
- `test_http_error_preserves_detail` — El detalle HTTP se conserva en el cuerpo JSON.
- `test_business_error_is_preserved` — El código de negocio sobrevive a la conversión del error.
- `test_validation_error_has_field_information` — Los errores de validación identifican el campo rechazado.
- `test_validation_never_echoes_input` — Los datos recibidos no se reproducen en la respuesta de error.
- `test_method_not_allowed_retains_allow_header` — El error de método conserva la cabecera Allow.
- `test_http_exception_custom_headers_are_preserved` — Las cabeceras explícitas de la excepción se propagan a la respuesta.
- `test_real_application_registers_handlers` — La aplicación principal registra los manejadores.
- `raise_http` — Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP.
- `special` — Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP.
- `payload` — Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP.
- `challenge` — Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP.

### [test_api_read_contract.py](test_api_read_contract.py)

- `register_movement` — Da de alta un movimiento mediante la API docente.
- `test_teacher_history_pagination_and_order` — La paginacion no duplica movimientos y conserva un total global.
- `test_teacher_history_invalid_pagination_returns_422` — La paginación inválida se rechaza con HTTP 422.
- `test_admin_movement_filters_are_combined` — Supervision de todos los grupos con filtros acumulativos.
- `test_admin_audit_filter_pagination_and_order` — El auditor puede filtrar y paginar eventos sin alterar la base.
- `test_admin_reads_inactive_enrollment_teacher_cannot` — La supervision administrativa incluye historicos/inactivos.
- `test_non_admin_cannot_read_global_reports` — Supervision global y auditoria exclusivas de administracion.
- `test_disabling_assignment_revokes_group_reads` — Un profesor pierde acceso al desactivarse su asignacion docente.
- `test_admin_invalid_report_filters_return_422` — La consulta administrativa rechaza filtros inválidos con HTTP 422.

### [test_assignment_cu17.py](test_assignment_cu17.py)

- `test_reactivation_requires_active_group` — Una asignación solo puede reactivarse cuando el grupo vuelve a estar activo.

### [test_auth_password_expiry.py](test_auth_password_expiry.py)

- `change_password_payload` — Construye el cuerpo de la petición de cambio de contraseña.
- `test_real_password_change_rotates_cookie_revokes_old_and_audits` — Cambiar la contraseña renueva la cookie, revoca la anterior y deja auditoría.
- `test_wrong_current_password_does_not_change_account_or_audit` — Una contraseña actual incorrecta conserva la cuenta y la auditoría.
- `test_same_password_is_rejected` — Se rechaza reutilizar la contraseña actual.
- `test_nonmatching_password_confirmation_is_rejected` — La contraseña nueva debe coincidir con su confirmación.
- `test_mandatory_password_change_unblocks_teacher_after_change` — El cambio obligatorio desbloquea las operaciones docentes.
- `test_idle_session_expires_at_exact_30_minute_boundary` — La sesión vence al alcanzar treinta minutos de inactividad.
- `test_absolute_session_expires_at_exact_8_hour_boundary` — La sesión vence al alcanzar ocho horas desde su emisión.
- `test_session_rejects_ill_typed_or_future_timestamps` — Se rechazan marcas temporales futuras o con tipos incorrectos.

### [test_auth_revocation.py](test_auth_revocation.py)

- `test_logout_revokes_replay_but_preserves_other_device` — Cerrar una sesión impide reutilizar su cookie y conserva las de otros dispositivos.
- `test_change_password_invalidates_second_device` — Cambiar la contraseña invalida también el segundo dispositivo.
- `test_legacy_cookie_without_individual_secret_is_rejected` — Se rechaza una cookie antigua sin secreto individual.
- `test_login_stores_hash_not_plain_secret` — El inicio de sesión persiste el hash del secreto.

### [test_auth_sessions.py](test_auth_sessions.py)

- `real_auth` — Configura identidad y sesiones reales sobre la BD efímera.
- `login` — Prepara la petición de autenticación del escenario.
- `test_login_and_me_use_real_signed_cookie` — Preparación del escenario de firma de la cookie y validación de su estructura, antigüedad e inactividad.
- `test_invalid_password_does_not_authenticate` — Preparación del escenario de firma de la cookie y validación de su estructura, antigüedad e inactividad.
- `test_tampered_cookie_is_rejected` — Preparación del escenario de firma de la cookie y validación de su estructura, antigüedad e inactividad.
- `test_logout_removes_authenticated_session` — Preparación del escenario de firma de la cookie y validación de su estructura, antigüedad e inactividad.
- `test_session_version_invalidates_existing_cookie` — Preparación del escenario de firma de la cookie y validación de su estructura, antigüedad e inactividad.
- `test_mandatory_password_change_blocks_teacher_operations` — Preparación del escenario de firma de la cookie y validación de su estructura, antigüedad e inactividad.
- `test_inactive_user_loses_real_session` — Una cuenta desactivada pierde el acceso inmediatamente.
- `test_login_rejects_cross_site_requests` — El inicio de sesión debe rechazar orígenes externos.

### [test_auto_animal_alias_cu16.py](test_auto_animal_alias_cu16.py)

- `seeded` — Prepara el escenario de elección de un alias disponible dentro del grupo al matricular al estudiante.
- `test_aliases_generated_unique_per_group_and_suffix` — El generador evita duplicados en el grupo y añade un sufijo si se agotan los nombres.
- `test_manual_alias_backward_compatible` — El alta sigue admitiendo un alias manual.
- `fk` — Activa claves foráneas en la conexión de prueba.

### [test_backup_database.py](test_backup_database.py)

- `_apply_migration` — Ejecuta la revisión de Alembic sobre la conexión de prueba.
- `production_schema` — No toca karma_fpgb.db ni necesita levantar el servidor.
- `test_backup_uses_wal_and_preserves_records` — La copia recoge los registros de una base con WAL activo.
- `test_corrupt_file_is_rejected` — Se rechaza un archivo corrupto.
- `test_invalid_source_does_not_create_a_backup` — Un origen inválido no produce una copia.
- `_foreign_keys` — Habilita las claves foráneas en la conexión SQLite de prueba.

### [test_cancellation_audit_cu21.py](test_cancellation_audit_cu21.py)

- `test_admin_cancellation_query_excludes_valid_movements_and_paginates` — La consulta administrativa pagina únicamente movimientos anulados.
- `test_cancellation_query_rejects_non_admin_roles` — La consulta de anulaciones exige el rol administrativo.

### [test_classroom_credentials_cu10.py](test_classroom_credentials_cu10.py)

- `seeded` — Prepara el escenario de emisión de credenciales temporales de aula y exportación del listado de un grupo autorizado.
- `test_csv_rotates_secret_and_marks_change_required` — La exportación renueva el secreto y obliga a cambiar la contraseña.
- `test_teacher_cannot_export_unassigned_group` — Un docente no puede exportar credenciales de un grupo ajeno.
- `test_export_fails_without_valid_student_account_and_does_not_rotate` — Una cuenta de estudiante inválida impide la exportación y la rotación.
- `configure` — Configura la conexión SQLite utilizada por el escenario.

### [test_database_backup_cu22.py](test_database_backup_cu22.py)

- `test_backup_integrity_and_audit` — La copia conserva la integridad y su generación queda auditada.
- `set_fk` — Habilita las claves foráneas en la conexión SQLite de prueba.

### [test_group_activation_cu15.py](test_group_activation_cu15.py)

- `group_db` — Prepara el escenario de identidad del grupo, curso académico y estado operativo.
- `test_disable_and_enable_preserve_enrollments_and_teaching_assignments` — Desactivar y reactivar un grupo conserva sus matrículas y asignaciones.
- `test_inactive_group_is_hidden_from_teacher` — Un grupo inactivo queda fuera de las consultas docentes.

### [test_group_edit_cu15.py](test_group_edit_cu15.py)

- `test_group_update_schema_normalizes_and_rejects_invalid_names` — El esquema normaliza el nombre del grupo y rechaza valores inválidos.
- `test_rename_group_preserves_relationships_and_audits` — Cambiar el nombre conserva relaciones y registra la operación.
- `test_rename_group_rejects_duplicate` — Se rechaza duplicar el nombre de grupo.

### [test_group_history_export_cu09.py](test_group_history_export_cu09.py)

- `configured_group` — Prepara el escenario de exportación CSV por grupo y periodo, con estado de anulación y fechas diferenciadas.
- `test_csv_contains_group_history_and_cancelled_movements` — El CSV incluye el historial del grupo y sus movimientos anulados.
- `test_foreign_group_export_forbidden` — Se rechaza la exportación de grupos ajenos.
- `test_csv_formula_sanitization` — Las celdas que podrían interpretarse como fórmulas se neutralizan.
- `test_csv_dates_distinguish_occurrence_and_registration` — El CSV distingue la fecha de la conducta de la fecha de registro.
- `test_csv_filters_on_occurrence_date_and_includes_cancelled` — El filtro utiliza la fecha de la conducta e incluye anulaciones.
- `test_csv_open_date_ranges` — La consulta admite periodos abiertos por cualquiera de los extremos.

### [test_group_summary_cu08.py](test_group_summary_cu08.py)

- `test_empty_group_summary_has_no_misleading_average` — Un grupo vacío no presenta una media ficticia.
- `test_group_summary_schema_serializes_expected_indicators` — El esquema serializa los indicadores del resumen.
- `populated_group` — Base SQLite real con dos alumnos activos, uno inactivo y un grupo ajeno.
- `test_real_totals_exclude_cancelled_and_inactive` — Los totales excluyen anulaciones y matrículas inactivas.
- `test_empty_authorized_group` — Se puede consultar un grupo autorizado sin alumnado.
- `test_teacher_cannot_read_foreign_group` — Un docente no puede consultar el resumen de otro grupo.
- `test_period_filters_use_occurrence_date_not_registration_date` — El filtro de periodo utiliza la fecha de la conducta.
- `test_summary_open_date_ranges_and_empty_period` — Se admiten periodos abiertos y periodos sin movimientos.
- `enable_foreign_keys` — Habilita las claves foráneas en la conexión SQLite de prueba.
- `create_transaction` — Prepara un movimiento con las fechas y estado que necesita el resumen.

### [test_karma_end_to_end.py](test_karma_end_to_end.py)

- `apply_migration` — Aplica una revisión al motor de la prueba.
- `environment` — No abre ni modifica la base de datos real del proyecto.
- `movement_payload` — Construye el cuerpo de alta de un movimiento para la matrícula del escenario.
- `test_teacher_sees_only_own_group` — Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica.
- `test_register_retries_do_not_duplicate_movements` — Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica.
- `test_balance_snapshot_and_history` — Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica.
- `test_cancellation_updates_balance_only_once` — Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica.
- `test_teacher_cannot_register_in_other_group` — Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica.
- `test_admin_sees_reports_but_cannot_register_karma` — Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica.
- `test_inactive_teacher_blocked_even_if_session_is_mocked` — Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica.
- `test_karma_write_requires_request_protection` — La API rechaza escrituras sin protección de origen.
- `test_other_teacher_cannot_cancel_transaction` — Un profesor de otro grupo no puede anular.
- `test_database_protects_original_karma_transaction` — SQLite impide alterar o borrar movimientos.
- `test_audit_log_is_append_only` — SQLite impide modificar y eliminar auditorías.
- `sqlite_settings` — Preparación del escenario de registro y anulación de movimientos con autoría, fechas y puntuación histórica.
- `override_db` — Proporciona la sesión de base de datos del escenario.
- `login_as` — Autentica la cuenta seleccionada en el cliente de prueba.

### [test_karma_levels_cu19.py](test_karma_levels_cu19.py)

- `four_levels` — Construye cuatro niveles de prueba para comprobar límites e intervalos abiertos.
- `test_levels_at_inclusive_boundaries` — Los límites del intervalo son inclusivos.
- `test_next_level_is_dynamic` — El nivel siguiente se determina usando los intervalos vigentes.
- `test_gap_overlap_and_invalid_extremes_are_rejected` — Se rechazan huecos, solapamientos y extremos inválidos.
- `test_teacher_student_and_ranking_share_level_and_cancel_update` — Las vistas docente, personal y de clasificación reflejan el nivel después de anular.
- `test_atomic_level_intervals_and_failed_gap_do_not_change_database` — Un cambio de intervalos inválido no deja escrituras parciales.

### [test_openapi_contract.py](test_openapi_contract.py)

- `spec` — Obtiene el contrato OpenAPI de la aplicación para las aserciones.
- `test_openapi_is_valid_basic_structure` — El contrato contiene la estructura básica de OpenAPI.
- `test_core_endpoints_are_in_contract` — Las operaciones principales figuran en el contrato.
- `test_operation_ids_are_unique` — Cada operación tiene un identificador único.
- `test_get_operations_do_not_declare_request_body` — Las consultas GET no declaran cuerpo de petición.
- `test_sensitive_fields_not_exposed_in_userread` — El esquema público de cuenta excluye secretos.
- `test_cookie_security_is_documented_for_protected_operations` — Las operaciones protegidas documentan la cookie de sesión.
- `test_write_header_is_described` — El contrato describe la cabecera de las escrituras.

### [test_openapi_errors.py](test_openapi_errors.py)

- `Payload` — Modelo de entrada del servidor de prueba para comprobar errores de validación.
- `_app` — Preparación del escenario de representación de errores HTTP y de validación que consume el cliente.
- `test_error_schemas_are_described` — Los esquemas de errores están documentados.
- `test_documented_422_matches_karmas_error_body` — La respuesta 422 documentada coincide con el cuerpo del backend.
- `test_write_route_has_conflict_not_found_only_when_relevant` — Los errores de conflicto y ausencia se documentan donde corresponden.
- `test_resource_route_documentation` — Se documentan las respuestas del recurso.
- `test_login_does_not_claim_conflict` — El inicio de sesión no anuncia un conflicto de estado.
- `test_change_password_has_400` — El cambio de contraseña documenta HTTP 400.
- `test_logout_retains_204_no_body` — Cerrar sesión conserva HTTP 204 sin cuerpo.
- `test_unrelated_paths_not_modified` — Las rutas ajenas al prefijo de la API conservan su contrato.
- `test_openapi_is_cached_and_install_is_idempotent` — El contrato se almacena en caché y el instalador es idempotente.
- `test_real_app_registers_error_schemas` — La aplicación principal publica los esquemas de error.
- `get_group` — Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP.
- `add_movement` — Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP.
- `login` — Prepara la petición de autenticación del escenario.
- `change_password` — Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP.
- `logout` — Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP.
- `health` — Ruta del servidor de prueba para verificar la respuesta y su documentación HTTP.

### [test_password_reset_cu14.py](test_password_reset_cu14.py)

- `db_setup` — Prepara el escenario de restablecimiento administrativo de la contraseña y revocación de sesiones anteriores.
- `test_reset_rotates_secret_and_audits_without_leak` — El restablecimiento rota el secreto y audita la operación sin exponerlo.
- `test_reset_rejects_self_inactive_stale_and_missing` — Se rechazan el restablecimiento propio, la cuenta inactiva, el estado obsoleto y el destino inexistente.
- `foreign_keys` — Habilita las claves foráneas en la conexión SQLite de prueba.

### [test_restore_database.py](test_restore_database.py)

- `scenario` — Prepara el escenario de previsualización y restauración controlada de una instantánea, con invalidación de sesiones.
- `test_preview_does_not_change_database` — La vista previa conserva la base de destino.
- `test_real_restore_rescues_old_data_and_revokes_all_sessions` — La restauración conserva una copia de rescate y revoca las sesiones.
- `test_wrong_confirmation_or_corrupt_source_preserves_original` — Una confirmación errónea o una copia corrupta preservan el original.
- `test_wal_sidecar_blocks_restore` — Los archivos auxiliares de WAL impiden restaurar encima de una base en uso.
- `test_open_sqlite_connection_blocks_restore` — Nunca reemplazar el archivo si otro proceso mantiene una conexión abierta.

### [test_retroactive_karma_cu05.py](test_retroactive_karma_cu05.py)

- `test_retroactive_timestamp_preserves_occurrence_and_creation` — El registro retroactivo conserva tanto la fecha de conducta como la de creación.
- `test_retry_same_date_is_idempotent_but_different_date_conflicts` — Una repetición con la misma fecha es idempotente y una fecha distinta entra en conflicto.
- `test_future_or_timezone_naive_date_is_rejected` — Se rechazan fechas futuras o sin zona horaria.
- `test_default_registration_remains_current_and_retryable` — El registro sin fecha expresa usa el momento actual y admite reintentos.

### [test_session_cleanup.py](test_session_cleanup.py)

- `test_cleanup_dry_run_and_selective_removal` — La simulación cuenta las sesiones y la ejecución elimina solo las seleccionadas.
- `test_cleanup_cutoff_is_inclusive_and_idempotent` — El límite temporal es inclusivo y repetir la limpieza es idempotente.

### [test_session_service.py](test_session_service.py)

- `session_db` — Prepara el escenario de sesiones independientes por dispositivo, caducidad y revocación.
- `test_two_independent_sessions_selective_revocation` — Dos sesiones admiten revocación independiente.
- `test_expiry_ownership_and_false_secrets` — La validación comprueba caducidad, titularidad y secreto.
- `test_uncommitted_session_is_rolled_back` — La reversión de la transacción descarta la sesión sin confirmar.
- `enable_sqlite_constraints` — Preparación del escenario de sesiones independientes por dispositivo, caducidad y revocación.

### [test_student_alias_cu12.py](test_student_alias_cu12.py)

- `context` — Prepara el escenario de vinculación de cuenta, consulta del karma propio y modificación del alias de la matrícula activa.
- `submit` — Envía la petición de cambio de alias del escenario.
- `test_change_alias_keeps_history_and_audits` — Cambiar el alias conserva el historial y registra auditoría.
- `test_duplicate_alias_is_rejected_without_audit` — Se rechaza un alias duplicado sin crear auditoría.
- `test_invalid_alias_is_rejected` — Se rechazan los alias con formato inválido.
- `test_outdated_snapshot_rejected` — Una instantánea desactualizada impide sobrescribir el alias.
- `test_same_alias_does_not_create_audit` — Enviar el mismo alias no genera auditoría.
- `test_teacher_forbidden` — La operación personal de cambio de alias rechaza al profesorado.
- `test_requires_csrf_header` — La petición exige la cabecera de protección de origen.
- `test_inactive_enrollment_rejected` — Una matrícula inactiva no admite el cambio.
- `config` — Preparación del escenario de vinculación de cuenta, consulta del karma propio y modificación del alias de la matrícula activa.
- `get_test_db` — Preparación del escenario de vinculación de cuenta, consulta del karma propio y modificación del alias de la matrícula activa.
- `assume_role` — Preparación del escenario de vinculación de cuenta, consulta del karma propio y modificación del alias de la matrícula activa.

### [test_student_detail_cu07.py](test_student_detail_cu07.py)

- `test_retroactive_history_shows_both_timestamps_and_correct_balance` — El historial retroactivo muestra ambas fechas y el saldo correcto.
- `test_student_detail_pagination_10_25_50_keeps_stable_total` — El total permanece estable al cambiar el tamaño de página.

### [test_system_settings_concurrency_cu20.py](test_system_settings_concurrency_cu20.py)

- `test_settings_atomic_update_and_stale_rejection` — La actualización es atómica y rechaza una configuración previa obsoleta.
- `test_settings_expected_snapshot_is_required` — La escritura requiere la instantánea esperada.

### [test_teacher_behavior_catalog.py](test_teacher_behavior_catalog.py)

- `test_teacher_sees_only_active_positive_and_negative_behaviors` — El docente ve las conductas activas de ambos signos.
- `test_teacher_does_not_see_deactivated_behaviors` — Una conducta desactivada queda fuera del catálogo docente.
- `test_only_teacher_can_read_teacher_catalog` — La consulta del catálogo docente comprueba el rol.
- `test_teacher_catalog_is_listed_in_openapi` — El catálogo docente está publicado en OpenAPI.

### [test_teacher_multiple_karma.py](test_teacher_multiple_karma.py)

- `add_second_enrollment` — Añade una segunda matrícula para comparar operaciones independientes.
- `post_karma` — Envía al cliente HTTP el registro de karma del escenario.
- `test_two_enrollments_are_independent_and_retries_are_safe` — Los registros de dos matrículas son independientes y admiten reintentos.
- `test_unauthorized_enrollment_does_not_block_valid_ones` — Una matrícula no autorizada no bloquea registros independientes válidos.
- `test_same_key_cannot_be_reused_for_another_student` — Una clave de idempotencia no puede reutilizarse para otro estudiante.

### [test_user_management.py](test_user_management.py)

- `isolated_db` — Crea una base de datos SQLite temporal.
- `original_snapshot` — Preparación del escenario de cuenta de acceso, rol, estado y operaciones de administración.
- `test_update_user_and_audit` — Una modificación debe generar una auditoría.
- `test_deactivate_and_activate` — Cambiar el estado invalida sesiones anteriores.
- `test_admin_cannot_deactivate_self` — El administrador no puede desactivarse a sí mismo.
- `test_noop_does_not_create_audit` — Guardar sin cambios no genera auditoría.
- `enable_foreign_keys` — Habilita las claves foráneas en la conexión SQLite de prueba.
