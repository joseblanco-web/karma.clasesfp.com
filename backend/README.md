# Backend de Karma FPGB

Backend de Karma FPGB. FastAPI recibe las peticiones del cliente React, Pydantic valida los contratos y SQLAlchemy accede a SQLite.

## Trazabilidad

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RNF01, RNF02, RNF11

Las referencias identifican la responsabilidad o el escenario relacionado. La cobertura de una regla se comprueba en el servicio y sus pruebas.

## Inventario

| Archivo | Responsabilidad | Relación con la PEC2 | Documentación de esta revisión |
|---|---|---|---|
| [alembic.ini](alembic.ini) | Configuración de rutas y registro de actividad de Alembic. | RNF01 | Inventario |
| [openapi.json](openapi.json) | Contrato exportado de la API: rutas, operaciones, cuerpos y esquemas de respuesta. | RNF11 | Inventario |
| [requirements.txt](requirements.txt) | Versiones de las dependencias Python del backend. | RNF01, RNF02 | Inventario |

## Carpetas

- [app/](app/README.md) — Punto de composición de la API y paquetes que implementan las operaciones de aula.
- [migrations/](migrations/README.md) — Entorno de Alembic para reproducir la evolución del esquema y los datos iniciales.
- [templates/](templates/README.md) — Plantilla local de carga inicial del entorno. El importador asociado está en tools/reset_and_import.py.
- [tests/](tests/README.md) — Pruebas de contratos HTTP, reglas de dominio, persistencia, permisos y recuperación.

## De la memoria al código

La tabla 6 de la sección 2.4 establece las relaciones entre casos, requisitos y reglas. El módulo enlazado es un punto de entrada para seguir el caso; los inventarios de cada carpeta detallan los demás participantes. Los cinco casos desarrollados en el Anexo IV son CU05, CU06, CU11, CU13 y CU16. El Anexo III contiene el diccionario de datos.

| Caso | Operación | Requisitos y reglas de la tabla 6 | Módulo de referencia |
|---|---|---|---|
| CU01 | Iniciar sesión | RF01, RF02, BR01, BR21 | [api/auth.py](app/api/auth.py) |
| CU02 | Cerrar sesión | RF35 | [api/auth.py](app/api/auth.py) |
| CU03 | Cambiar contraseña | RF36, RF38, BR21 | [api/auth.py](app/api/auth.py) |
| CU04 | Seleccionar grupo de trabajo | RF21, RF27, RF33, BR06, BR07 | [services/teacher_group_service.py](app/services/teacher_group_service.py) |
| CU05 | Registrar movimiento de karma | RF07, RF08, RF09, RF11, RNF21, BR05, BR06, BR08, BR09, BR10 | [services/karma_transaction_service.py](app/services/karma_transaction_service.py) |
| CU06 | Anular movimiento de karma | RF18, RF19, RF20, BR06, BR08, BR11 | [services/karma_cancellation_service.py](app/services/karma_cancellation_service.py) |
| CU07 | Consultar ficha e historial | RF10, RF15, BR06, BR11 | [services/karma_query_service.py](app/services/karma_query_service.py) |
| CU08 | Consultar métricas del grupo | RF21, RF23, RF27, BR06, BR07 | [services/teacher_group_summary_service.py](app/services/teacher_group_summary_service.py) |
| CU09 | Exportar el historial del grupo | RF10, RF44, RNF05, BR06 | [services/group_history_export_service.py](app/services/group_history_export_service.py) |
| CU10 | Exportar credenciales de aula | RF43, BR22 | [services/classroom_credentials_service.py](app/services/classroom_credentials_service.py) |
| CU11 | Consultar mi karma e historial | RF11, RF13, RF16, RF17, BR08, BR12, BR13, BR14, BR20 | [api/student_account_portal.py](app/api/student_account_portal.py) |
| CU12 | Cambiar alias de matrícula | RF28, RF29, RF30, BR15, BR16 | [api/student_account_portal.py](app/api/student_account_portal.py) |
| CU13 | Consultar la clasificación | RF24, RF25, RF26, RF27, RF42, BR17, BR18, BR19 | [api/group_ranking.py](app/api/group_ranking.py) |
| CU14 | Administrar cuentas y restablecer contraseñas | RF03, RF37, RF38, BR01, BR21 | [api/admin.py](app/api/admin.py) |
| CU15 | Administrar grupos | RF04, BR02 | [api/admin_groups.py](app/api/admin_groups.py) |
| CU16 | Administrar estudiantes y matrículas | RF04, RF31, RF39, RF40, RF41, BR03, BR04, BR05, BR15, BR16, BR20 | [api/admin_enrollments.py](app/api/admin_enrollments.py) |
| CU17 | Administrar asignaciones docentes | RF32, BR06 | [api/admin_teaching_assignments.py](app/api/admin_teaching_assignments.py) |
| CU18 | Administrar el catálogo de conductas | RF05, RF06, RF22, BR09 | [api/admin_behaviors.py](app/api/admin_behaviors.py) |
| CU19 | Configurar niveles y privilegios | RF12, RF13, RF14, BR12, BR13, BR14 | [api/admin_levels_37_3.py](app/api/admin_levels_37_3.py) |
| CU20 | Gestionar la configuración global | RF34, RF42, BR07, BR18, BR19, BR20 | [api/admin_system_37_3.py](app/api/admin_system_37_3.py) |
| CU21 | Consultar auditoría de anulaciones | RF20, RF45, RNF06, BR11 | [api/admin_reports.py](app/api/admin_reports.py) |
| CU22 | Exportar copia de seguridad | RF46, RNF19, BR23 | [api/admin_backup.py](app/api/admin_backup.py) |

### Requisitos transversales

| Requisitos de la sección 2.3 | Evidencia y límite de la revisión |
|---|---|
| RNF01, RNF02, RNF14 | Dependencias, migraciones y guía de despliegue. La instalación en otra máquina y el proxy requieren verificación en el entorno de destino. |
| RNF03, RNF04, RNF05, RNF17 | Hash Argon2id, dependencias de autenticación y ámbito, selección de campos de clasificación y exportaciones. |
| RNF06, RNF15, RNF18, RNF21 | Auditoría, claves foráneas, filtro de curso y escrituras transaccionales. Las pruebas ejercitan escenarios concretos. |
| RNF07, RNF08, RNF09, RNF13 | Usabilidad, lenguaje de interfaz, adaptación y compatibilidad con navegadores. Su aceptación corresponde al cliente y a pruebas de uso. |
| RNF10 | El objetivo temporal exige medir bajo carga de aula. Las pruebas funcionales no acreditan el umbral. |
| RNF11, RNF12 | Contrato HTTP y ORM. El adaptador de persistencia contiene dependencias explícitas de SQLite. |
| RNF16, RNF19, RNF20 | Configuración persistida, copias y restauración; la garantía de HTTPS depende del proxy y del despliegue. |

## Recorrido de una petición

En CU05, `app/api/teacher_karma.py` recibe un cuerpo validado por Pydantic. La dependencia resuelve la cuenta y el servicio verifica su asignación docente. El servicio registra el movimiento y su auditoría y confirma ambos juntos. CU07 reconstruye el saldo desde la matrícula y sus movimientos activos.

## Alcance del inventario

Se incluyen el código versionado, las migraciones, las pruebas y la carpeta de plantillas locales. `.venv/`, las cachés, `.env`, las bases SQLite y sus archivos auxiliares, `backups/` y `private_backups/` pertenecen al entorno de ejecución.

## Árbol de archivos documentados

```text
backend/
  alembic.ini
  openapi.json
  requirements.txt
  README.md
  app/
    __init__.py
    main.py
    README.md
    api/
      __init__.py
      admin.py
      admin_backup.py
      admin_behaviors.py
      admin_enrollments.py
      admin_groups.py
      admin_levels_37_3.py
      admin_reports.py
      admin_students.py
      admin_system_37_3.py
      admin_teaching_assignments.py
      auth.py
      classroom_credentials.py
      dependencies.py
      group_ranking.py
      student_account_portal.py
      teacher_behavior_catalog.py
      teacher_enrollments.py
      teacher_groups.py
      teacher_karma.py
      README.md
    core/
      __init__.py
      config.py
      error_handlers.py
      openapi_errors.py
      README.md
    db/
      __init__.py
      base.py
      session.py
      README.md
    models/
      __init__.py
      audit_log.py
      enrollment.py
      group.py
      karma_behavior.py
      karma_level.py
      karma_transaction.py
      student.py
      system_settings.py
      teaching_assignment.py
      user.py
      user_session.py
      README.md
    schemas/
      __init__.py
      admin_levels_37_3.py
      admin_reports.py
      auth.py
      enrollment.py
      group.py
      karma_behavior.py
      karma_query.py
      karma_transaction.py
      student.py
      teacher_group.py
      teaching_assignment.py
      user.py
      README.md
    scripts/
      __init__.py
      backup_database.py
      bootstrap_admin.py
      cleanup_sessions.py
      export_openapi.py
      restore_database.py
      README.md
    security/
      __init__.py
      passwords.py
      session_cookie.py
      README.md
    services/
      __init__.py
      animal_alias_service.py
      auth_service.py
      classroom_credentials_service.py
      database_backup_service.py
      enrollment_management.py
      enrollment_service.py
      group_history_export_service.py
      group_service.py
      karma_behavior_management.py
      karma_behavior_service.py
      karma_cancellation_service.py
      karma_level_service.py
      karma_query_service.py
      karma_transaction_service.py
      password_reset_service.py
      session_cleanup_service.py
      session_service.py
      student_management.py
      student_service.py
      teacher_group_service.py
      teacher_group_summary_service.py
      teaching_assignment_service.py
      user_management.py
      user_service.py
      README.md
  migrations/
    README
    env.py
    script.py.mako
    README.md
    versions/
      0ad20e0575ab_initial_configuration.py
      2e82fc9e090f_initial_schema.py
      8a9b2c3d4e5f_group_active.py
      c41e1b2a93d7_user_sessions.py
      README.md
  templates/
    README.md
    karma_dades_inicials_plantilla.xlsx (local)
  tests/
    __init__.py
    test_admin_permissions.py
    test_api_error_contract.py
    test_api_read_contract.py
    test_assignment_cu17.py
    test_auth_password_expiry.py
    test_auth_revocation.py
    test_auth_sessions.py
    test_auto_animal_alias_cu16.py
    test_backup_database.py
    test_cancellation_audit_cu21.py
    test_classroom_credentials_cu10.py
    test_database_backup_cu22.py
    test_group_activation_cu15.py
    test_group_edit_cu15.py
    test_group_history_export_cu09.py
    test_group_summary_cu08.py
    test_karma_end_to_end.py
    test_karma_levels_cu19.py
    test_openapi_contract.py
    test_openapi_errors.py
    test_password_reset_cu14.py
    test_restore_database.py
    test_retroactive_karma_cu05.py
    test_session_cleanup.py
    test_session_service.py
    test_student_alias_cu12.py
    test_student_detail_cu07.py
    test_system_settings_concurrency_cu20.py
    test_teacher_behavior_catalog.py
    test_teacher_multiple_karma.py
    test_user_management.py
    README.md
```

## Notas de contraste

WAL y portabilidad se revisan en [db](app/db/README.md); las diferencias de alcance HTTP, en [api](app/api/README.md). RNF07–RNF09 y RNF13 requieren pruebas de interfaz o navegador. RNF10 requiere mediciones bajo carga y RNF20 depende del despliegue HTTPS.
