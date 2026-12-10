# Herramientas de desarrollo de Karma FPGB

Esta carpeta reúne utilidades de etapas anteriores del proyecto. Los números de los nombres identifican la revisión para la que se escribieron. Para instalar y arrancar la aplicación actual, véase la [guía de despliegue](../DEPLOY.md).

Los instaladores buscan fragmentos concretos de Python o TypeScript y escriben en el árbol de trabajo. Varios aún buscan sus plantillas o un instalador auxiliar en `tools/`, aunque las copias de este catálogo están en `pre-tools/`. El instalador 37.3 requiere además un paquete externo con `patch/manifest.json` y `patch/files/`.

## Comprobaciones y diagnóstico

| Archivo | Función |
|---|---|
| [check_ranking_routes_37.py](check_ranking_routes_37.py) | Comprueba en backend/openapi.json las cuatro consultas GET de clasificación, incluida la vista de proyección. |
| [check_student_routes_36_1.py](check_student_routes_36_1.py) | Comprueba la vinculación de cuentas (PUT) y las consultas personales de saldo e historial (GET) en el contrato exportado. |
| [check_teacher_ranking_37_3.py](check_teacher_ranking_37_3.py) | Consulta en SQLite el curso, el modo de clasificación y las asignaciones del docente indicado con --teacher-id. |
| [test_ranking_positions_37.py](test_ranking_positions_37.py) | Prueba el reparto de posiciones con empates parciales o totales, puntuaciones distintas y una lista vacía. |
| [collect_admin_contracts_37_2.py](collect_admin_contracts_37_2.py) | Empaqueta código fuente seleccionado y esquemas OpenAPI en reports/karma_fpgb_contractes_37_2.zip. |

## Adaptaciones del panel de administración

| Archivo | Función |
|---|---|
| [install_admin_panel.py](install_admin_panel.py) | Integra las consultas administrativas en RoleDashboard.tsx y guarda una copia del componente anterior. |
| [install_admin_users.py](install_admin_users.py) | Genera el cliente del listado de usuarios a partir de OpenAPI e incorpora la vista AdminUsers al panel. |
| [install_admin_user_mutations.py](install_admin_user_mutations.py) | Genera las acciones de alta, edición, activación y restablecimiento de contraseñas que admite el contrato de usuarios. |
| [install_admin_academic.py](install_admin_academic.py) | Genera adminAcademicConfig.ts con las rutas y campos de grupos, alumnado, matrículas y asignaciones docentes. Integra la vista en el panel. |
| [install_admin_catalogs.py](install_admin_catalogs.py) | Genera adminCatalogConfig.ts con las operaciones de conductas y niveles e integra ambas vistas en la navegación. |
| [fix_admin_catalogs_34_6.py](fix_admin_catalogs_34_6.py) | Agrupa conductas y niveles en la sección catalogs de RoleDashboard.tsx y regenera la configuración de los catálogos. |
| [install_admin_system_34_7.py](install_admin_system_34_7.py) | Genera adminSystemConfig.ts a partir de OpenAPI y actualiza la navegación administrativa para mostrar la configuración del sistema. |

## Portal del alumnado y clasificación

| Archivo | Función |
|---|---|
| [install_student_portal_36.py](install_student_portal_36.py) | Localiza las consultas personales de karma en OpenAPI, genera studentKarmaConfig.ts e incorpora StudentKarma al panel. |
| [install_student_account_portal_36_1.py](install_student_account_portal_36_1.py) | Registra el router del portal del alumnado, integra la vinculación de cuentas en AdminAcademic y actualiza la configuración de las consultas personales. |
| [install_ranking_37.py](install_ranking_37.py) | Registra el router de clasificación en FastAPI e incorpora GroupRanking a la navegación de los tres perfiles. |
| [fix_and_diagnose_37_1.py](fix_and_diagnose_37_1.py) | Corrige el tipo RankingEntry en groupRanking.ts, inspecciona el menú y escribe diagnostic_admin_ranking_37_1.json a partir del contrato disponible. |

## Parches y mantenimiento de pruebas

| Archivo | Función |
|---|---|
| [apply_test_updates_23_5.py](apply_test_updates_23_5.py) | Añade la migración de sesiones a la preparación de pruebas y adapta los casos de caducidad al campo sid. Resuelve las rutas desde backend/. |
| [install_admin_37_3.py](install_admin_37_3.py) | Aplica los archivos de patch/files tras contrastar sus huellas SHA-256 con patch/manifest.json. Guarda los originales en backups/. |

## Plantillas TypeScript

| Archivo | Función |
|---|---|
| [admin_academic_config_base.ts.txt](admin_academic_config_base.ts.txt) | Tipos y estructura de la configuración académica que completa install_admin_academic.py. |
| [admin_user_actions_base.ts.txt](admin_user_actions_base.ts.txt) | Modelo de acciones y campos de usuario que completa install_admin_user_mutations.py. |
| [admin_users_template.ts.txt](admin_users_template.ts.txt) | Cliente para listar usuarios. install_admin_users.py sustituye __USERS_ROUTE__ por la ruta publicada. |

## Comprobaciones desde la raíz del repositorio

Los dos primeros comandos leen el contrato exportado. La prueba de posiciones utiliza el entorno Python del backend.

```bash
python3 pre-tools/check_ranking_routes_37.py
python3 pre-tools/check_student_routes_36_1.py
(cd backend && .venv/bin/python -m pytest ../pre-tools/test_ranking_positions_37.py)
```
