# Componentes de Karma FPGB

[App.tsx](../App.tsx) resuelve la sesión y monta el panel del usuario. [RoleDashboard](RoleDashboard.tsx) selecciona la vista correspondiente al perfil. La autorización de cada operación se comprueba en el backend.

## Cómo seguir una interacción

Por ejemplo, **Ver ficha** en el listado docente selecciona una matrícula en `TeacherGroups`. La ficha `TeacherStudentDetail` consulta su saldo e historial y puede abrir `TeacherKarmaCancellation` sobre ella. Al confirmar la anulación, la ficha vuelve a consultar los datos. Al cancelar, el usuario regresa al mismo contexto.

Los formularios comparten el diálogo nativo de [AppDialog](AppDialog.tsx). El componente que lo abre conserva la selección; el formulario controla su petición, sus errores y el momento en que comunica el éxito. Escape actúa sobre el diálogo superior. Durante un guardado se bloquea el cierre por teclado.

## Navegación, sesión y elementos compartidos

| Componente | Dónde se utiliza | Responsabilidad |
|---|---|---|
| [RoleDashboard](RoleDashboard.tsx) | App | Navegación y página de inicio de cada perfil. |
| [AppDialog](AppDialog.tsx) | AdminAcademic, AdminAcademicEditor, AdminCatalogs, AdminStudentAccount, AdminSystem, AdminUserEditor, AdminUsers, ChangePasswordForm, ClassroomCredentialsExport, GroupHistoryExport, LevelIntervalsEditor, StudentAliasDialog, TeacherKarmaBulkForm, TeacherKarmaCancellation, TeacherKarmaForm, TeacherStudentDetail | Contenedor de fichas, formularios y confirmaciones modales. |
| [ChangePasswordForm](ChangePasswordForm.tsx) | App | Cambio de contraseña voluntario u obligatorio. |
| [GroupRanking](GroupRanking.tsx) | RoleDashboard | Clasificación del grupo y proyección en el aula. |

## Administración

| Componente | Dónde se utiliza | Responsabilidad |
|---|---|---|
| [AdminAcademic](AdminAcademic.tsx) | RoleDashboard | Consulta de grupos, alumnado, matrículas y asignaciones docentes. |
| [AdminAcademicEditor](AdminAcademicEditor.tsx) | AdminAcademic | Alta o modificación de un registro académico. |
| [AdminStudentAccount](AdminStudentAccount.tsx) | AdminAcademic | Vinculación de una ficha académica con una cuenta de estudiante. |
| [AdminUsers](AdminUsers.tsx) | RoleDashboard | Listado, filtros y ficha de cuentas de acceso. |
| [AdminUserEditor](AdminUserEditor.tsx) | AdminUsers | Formulario para una acción administrativa sobre una cuenta. |
| [AdminCatalogs](AdminCatalogs.tsx) | RoleDashboard | Gestión del catálogo de conductas y de los niveles de karma. |
| [CatalogEditor](AdminCatalogs.tsx) | AdminCatalogs | Editor interno de una conducta o de los atributos de un nivel. |
| [LevelIntervalsEditor](LevelIntervalsEditor.tsx) | AdminCatalogs | Edición conjunta de intervalos y alta de niveles dentro del mismo cambio. |
| [AdminSystem](AdminSystem.tsx) | RoleDashboard | Configuración global y descarga de la copia de seguridad. |
| [AdminReports](AdminReports.tsx) | RoleDashboard | Resumen administrativo, consulta de movimientos y registro de auditoría. |
| [AdminCancellations](AdminCancellations.tsx) | RoleDashboard | Auditoría paginada de anulaciones de karma. |

## Profesorado

| Componente | Dónde se utiliza | Responsabilidad |
|---|---|---|
| [TeacherGroups](TeacherGroups.tsx) | RoleDashboard | Selección de grupo y punto de entrada al trabajo de aula. |
| [TeacherStudentDetail](TeacherStudentDetail.tsx) | TeacherGroups | Ficha de la matrícula con saldo, nivel e historial paginado. |
| [TeacherGroupSummary](TeacherGroupSummary.tsx) | TeacherGroups | Indicadores de karma y distribución por niveles del grupo docente. |
| [TeacherKarmaForm](TeacherKarmaForm.tsx) | TeacherGroups, TeacherStudentDetail | Registro de una conducta para una matrícula. |
| [TeacherKarmaBulkForm](TeacherKarmaBulkForm.tsx) | TeacherGroups | Registro de una conducta para varias matrículas del grupo. |
| [TeacherKarmaCancellation](TeacherKarmaCancellation.tsx) | TeacherStudentDetail | Confirmación de la anulación de un movimiento del historial. |
| [ClassroomCredentialsExport](ClassroomCredentialsExport.tsx) | TeacherGroups | Emisión y descarga de credenciales temporales de un grupo. |
| [GroupHistoryExport](GroupHistoryExport.tsx) | TeacherGroups | Descarga del historial del grupo en CSV con filtro de fechas. |

## Alumnado

| Componente | Dónde se utiliza | Responsabilidad |
|---|---|---|
| [StudentKarma](StudentKarma.tsx) | RoleDashboard | Panel personal con saldo, nivel, alias y evolución del karma. |
| [HistoryGraph](StudentKarma.tsx) | StudentKarma | Gráfica interna de evolución del saldo personal. |
| [StudentAliasDialog](StudentAliasDialog.tsx) | StudentKarma | Modificación del alias de la matrícula propia. |

## Estilos

Los módulos importan estas hojas de estilos. Vite las incorpora al CSS de la aplicación. Los estilos comunes de aula y autenticación están en [App.css](../App.css).

| Hoja | Importada desde |
|---|---|
| [AdminAcademic.css](AdminAcademic.css) | [AdminAcademic](AdminAcademic.tsx) |
| [AdminCatalogs.css](AdminCatalogs.css) | [AdminCatalogs](AdminCatalogs.tsx) |
| [AdminReports.css](AdminReports.css) | [AdminCancellations](AdminCancellations.tsx), [AdminReports](AdminReports.tsx) |
| [AdminSystem.css](AdminSystem.css) | [AdminSystem](AdminSystem.tsx) |
| [AdminUsers.css](AdminUsers.css) | [AdminUsers](AdminUsers.tsx) |
| [AppDialog.css](AppDialog.css) | [AppDialog](AppDialog.tsx) |
| [GroupRanking.css](GroupRanking.css) | [GroupRanking](GroupRanking.tsx) |
| [StudentAliasDialog.css](StudentAliasDialog.css) | [StudentAliasDialog](StudentAliasDialog.tsx) |
| [StudentKarma.css](StudentKarma.css) | [StudentKarma](StudentKarma.tsx) |
