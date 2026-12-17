# Inventario de traducciones al castellano

Cada tabla recoge los textos originales y sus traducciones por archivo. En los mensajes dinámicos, las variables se insertan entre los fragmentos de texto.

## `backend/app/api/admin.py`

| Original | Castellano |
|---|---|
| Activate User | Activar un usuario |
| Check Admin Access | Comprobar el acceso administrativo |
| Create User Endpoint | Crear un usuario |
| Deactivate User | Desactivar un usuario |
| Get User Endpoint | Consultar un usuario |
| List Users | Listar usuarios |
| Reset Password Endpoint | Restablecer la contraseña de un usuario |
| Update User Endpoint | Modificar un usuario |

## `backend/app/api/admin_backup.py`

| Original | Castellano |
|---|---|
| Administració - Còpies | Administración - Copias de seguridad |
| Download Backup | Descargar la copia de seguridad |
| No s'ha pogut preparar la còpia | No se ha podido preparar la copia |

## `backend/app/api/admin_behaviors.py`

| Original | Castellano |
|---|---|
| Activate Behavior | Activar una conducta |
| Create Behavior Endpoint | Crear una conducta |
| Deactivate Behavior | Desactivar una conducta |
| Get Behavior | Consultar una conducta |
| List Behaviors | Listar conductas |
| Update Behavior Endpoint | Modificar una conducta |

## `backend/app/api/admin_enrollments.py`

| Original | Castellano |
|---|---|
| Activate Enrollment | Activar una matrícula |
| Create Enrollment Endpoint | Crear una matrícula |
| Deactivate Enrollment | Desactivar una matrícula |
| Get Enrollment | Consultar una matrícula |
| List Enrollments | Listar matrículas |
| Update Enrollment Endpoint | Modificar una matrícula |

## `backend/app/api/admin_groups.py`

| Original | Castellano |
|---|---|
| Activate Group Endpoint | Activar un grupo |
| Canvia el nom del grup, sense modificar el curs ni les relacions. | Cambia el nombre del grupo y conserva el curso y sus relaciones. |
| Create Group Endpoint | Crear un grupo |
| Deactivate Group Endpoint | Desactivar un grupo |
| List Groups | Listar grupos |
| Update Group Endpoint | Modificar un grupo |

## `backend/app/api/admin_levels_37_3.py`

| Original | Castellano |
|---|---|
| Administració - Nivells | Administración - Niveles |
| Create Level | Crear un nivel |
| El mínim no pot superar el màxim. | El mínimo no puede superar el máximo. |
| El nivell s’ha modificat; actualitza el llistat abans de continuar. | El nivel ha cambiado. Actualiza la lista antes de continuar. |
| El rang solapa el nivell « | El intervalo se solapa con el nivel « |
| Ja existix un nivell amb este nom. | Ya existe un nivel con ese nombre. |
| L'operació ha d'incloure exactament una vegada tots els nivells existents. | La operación debe incluir exactamente una vez cada nivel existente. |
| La base de dades ha rebutjat el canvi; verifica els noms i intervals. | La base de datos ha rechazado el cambio. Revisa los nombres y los intervalos. |
| List Levels | Listar niveles |
| Nivell no trobat. | Nivel no encontrado. |
| No hi ha canvis. | No hay cambios. |
| No hi ha cap canvi. | No hay cambios. |
| Nom de nivell duplicat. | Nombre de nivel duplicado. |
| Per a modificar límits, utilitza l'edició conjunta i atòmica d'intervals. | Para modificar los límites, utiliza la edición conjunta de intervalos. |
| Read Level | Consultar un nivel |
| Reassigna límits adjacents i, opcionalment, incorpora nous nivells. BEGIN IMMEDIATE evita que dues reconfiguracions comproven una mateixa fotografia de dades i després s'intercalen. | Reasigna límites adyacentes y permite incorporar nuevos niveles. BEGIN IMMEDIATE evita intercalar cambios concurrentes que parten de los mismos datos. |
| Un altre usuari ha modificat els intervals. Actualitza el catàleg. | Otro usuario ha modificado los intervalos. Actualiza el catálogo. |
| Update All Level Intervals | Actualizar los intervalos de todos los niveles |
| Update Level | Modificar un nivel |

## `backend/app/api/admin_reports.py`

| Original | Castellano |
|---|---|
| Configuració de nivells incorrecta: | Configuración de niveles incorrecta: |
| Get Admin Karma Summary | Consultar el resumen de karma de una matrícula |
| Get Admin Karma Transaction | Consultar un movimiento de karma |
| List Admin Audit Logs | Consultar el registro de auditoría |
| List Admin Karma Transactions | Listar movimientos de karma |

## `backend/app/api/admin_students.py`

| Original | Castellano |
|---|---|
| Create Student Endpoint | Crear un estudiante |
| Get Student | Consultar un estudiante |
| Link Account Endpoint | Vincular una cuenta |
| List Students | Listar estudiantes |
| Unlink Account Endpoint | Desvincular una cuenta |
| Update Student Endpoint | Modificar un estudiante |

## `backend/app/api/admin_system_37_3.py`

| Original | Castellano |
|---|---|
| Administració - Configuració | Administración - Configuración |
| Cal indicar almenys un canvi. | Indica al menos un cambio. |
| Falta la configuració global. Executa la inicialització del sistema. | Falta la configuración global. Ejecuta la inicialización del sistema. |
| La configuració ha canviat. Actualitza la pàgina abans de guardar. | La configuración ha cambiado. Actualiza la página antes de guardar. |
| No es permeten valors nuls. | No se admiten valores nulos. |
| No hi ha canvis. | No hay cambios. |
| Patch System | Modificar la configuración del sistema |
| Read System | Consultar la configuración del sistema |

## `backend/app/api/admin_teaching_assignments.py`

| Original | Castellano |
|---|---|
| Activate Assignment | Activar una asignación docente |
| Create Assignment Endpoint | Crear una asignación docente |
| Deactivate Assignment | Desactivar una asignación docente |
| Get Assignment | Consultar una asignación docente |
| List Assignments | Listar asignaciones docentes |

## `backend/app/api/auth.py`

| Original | Castellano |
|---|---|
| Change Password | Cambiar la contraseña |
| Login | Iniciar sesión |
| Logout | Cerrar sesión |
| Me | Consultar la cuenta autenticada |

## `backend/app/api/classroom_credentials.py`

| Original | Castellano |
|---|---|
| ATENCIÓ: invalida les contrasenyes anteriors de tot el grup. | ATENCIÓN: invalida las contraseñas anteriores de todo el grupo. |
| Credencials d'aula | Credenciales de aula |
| Export Classroom Credentials | Exportar las credenciales de aula |
| attachment; filename="credencials-grup- | attachment; filename="credenciales-grupo- |

## `backend/app/api/group_ranking.py`

| Original | Castellano |
|---|---|
| Available Groups | Consultar los grupos disponibles |
| Cal revisar els nivells de Karma: | Revisa los niveles de karma: |
| El grup actual no està disponible. | El grupo actual no está disponible. |
| El grup no està disponible en el curs actual. | El grupo no está disponible en el curso actual. |
| El mode global del rànquing no és vàlid. | El modo global de clasificación no es válido. |
| El rànquing està desactivat per l'administració. | Administración ha desactivado la clasificación. |
| El teu compte no està vinculat a un alumne. | Tu cuenta no está vinculada a un alumno. |
| Group Ranking | Consultar la clasificación del grupo |
| Hi ha més d'una matrícula activa. Contacta amb l'administració. | Hay varias matrículas activas. Contacta con administración. |
| No s'ha configurat el curs acadèmic actual. | No se ha configurado el curso académico actual. |
| No tens assignació docent activa en este grup. | No tienes una asignación docente activa en este grupo. |
| No tens una matrícula activa en el curs actual. | No tienes una matrícula activa en el curso actual. |
| Projector Ranking | Consultar la clasificación en modo proyector |
| Rànquing de grup | Clasificación del grupo |
| Student Ranking | Consultar la clasificación del grupo del alumno |

## `backend/app/api/student_account_portal.py`

| Original | Castellano |
|---|---|
| Activa primer el compte de l’estudiant. | Activa primero la cuenta del estudiante. |
| Cal revisar la configuració dels nivells: | Revisa la configuración de los niveles: |
| El teu compte encara no està vinculat a cap alumne. Contacta amb l'administració. | Tu cuenta aún no está vinculada a ningún alumno. Contacta con administración. |
| Este compte ja està associat a un altre alumne. | Esta cuenta ya está asociada a otro alumno. |
| Este àlies ja està utilitzat en el grup. Tria'n un altre. | Este alias ya está en uso en el grupo. Elige otro. |
| Falta configurar el curs acadèmic actual. | Falta configurar el curso académico actual. |
| L'àlies ha canviat. Actualitza la fitxa i torna-ho a intentar. | El alias ha cambiado. Actualiza la ficha y vuelve a intentarlo. |
| La matrícula o l'àlies han canviat. Actualitza la fitxa. | La matrícula o el alias han cambiado. Actualiza la ficha. |
| No existix este alumne. | Este alumno no existe. |
| No s'ha pogut vincular el compte: ja està utilitzat o hi ha un conflicte de dades. | No se ha podido vincular la cuenta. Ya está en uso o hay un conflicto de datos. |
| No tens una matrícula activa en el curs acadèmic actual. | No tienes una matrícula activa en el curso académico actual. |
| Selecciona un compte amb rol STUDENT. | Selecciona una cuenta con el rol de estudiante. |
| Tens diverses matrícules actives en este curs. Cal revisar-les en Administració. | Tienes varias matrículas activas en este curso. Contacta con administración para revisarlas. |

## `backend/app/api/teacher_enrollments.py`

| Original | Castellano |
|---|---|
| Configuració de nivells incorrecta: | Configuración de niveles incorrecta: |
| Karma History Endpoint | Consultar el historial de karma del alumno |
| Karma Summary Endpoint | Consultar el resumen de karma del alumno |

## `backend/app/api/teacher_groups.py`

| Original | Castellano |
|---|---|
| Configuració de nivells incorrecta: | Configuración de niveles incorrecta: |
| Descarrega l'historial complet o filtrat, inclosos els anul·lats. | Descarga el historial completo o filtrado, incluidos los movimientos anulados. |
| El grup no existix o no està disponible | El grupo no existe o no está disponible |
| Export Group Karma History Endpoint | Exportar el historial de karma del grupo |
| Group Summary Endpoint | Consultar el resumen del grupo |
| La data inicial no pot ser posterior a la final. | La fecha inicial no puede ser posterior a la final. |
| List My Group Students | Consultar el alumnado de mi grupo |
| List My Groups | Consultar mis grupos |
| Resum agregat del Karma del grup docent. | Consulta el resumen de karma del grupo docente. |
| attachment; filename="karma-grup- | attachment; filename="karma-grupo- |

## `backend/app/api/teacher_karma.py`

| Original | Castellano |
|---|---|
| Cancel Transaction Endpoint | Anular un movimiento de karma |
| Register Transaction Endpoint | Registrar un movimiento de karma |

## `backend/app/main.py`

| Original | Castellano |
|---|---|
| Health | Comprobar el estado del servicio |
| Root | Consultar la versión de la aplicación |

## `backend/app/schemas/admin_levels_37_3.py`

| Original | Castellano |
|---|---|
| Cal indicar almenys un canvi. | Indica al menos un cambio. |
| El mínim no pot superar el màxim. | El mínimo no puede superar el máximo. |
| Identitat i límits exactes, amb NULL com a extrem obert. | Identidad y límites exactos. NULL representa un extremo abierto. |
| Nom i indicador no poden ser nuls. | El nombre y el indicador no pueden ser nulos. |
| Reassigna tots els límits en una sola transacció atòmica. | Reasigna todos los límites en una sola transacción atómica. |

## `backend/app/schemas/group.py`

| Original | Castellano |
|---|---|
| Canvi segur del nom d'un grup sense alterar el curs ni les relacions. | Cambia el nombre del grupo y conserva el curso y sus relaciones. |

## `backend/app/schemas/karma_transaction.py`

| Original | Castellano |
|---|---|
| La data de la conducta ha d'incloure la zona horària. | La fecha de la conducta debe incluir la zona horaria. |

## `backend/app/schemas/teacher_group.py`

| Original | Castellano |
|---|---|
| Indicadors agregats del grup, només sobre matrícules actives. | Indicadores agregados del grupo para las matrículas activas. |

## `backend/app/scripts/cleanup_sessions.py`

| Original | Castellano |
|---|---|
| Conservació després de caducar: | Conservación tras la caducidad: |
| Dies de conservació després de la caducitat (per defecte: 7) | Días de conservación tras la caducidad (por defecto: 7) |
| Elimina les files seleccionades; sense aquest argument només es compten | Elimina las filas seleccionadas. Si se omite este argumento, solo se cuentan. |
| Neteja segura de sessions caducades de Karma FPGB | Limpieza de sesiones caducadas de Karma FPGB |
| Sessions candidates (simulació) | Sesiones candidatas (simulación) |
| Sessions eliminades | Sesiones eliminadas |
| Tall UTC: | Fecha de corte UTC: |
| ha d'estar entre 0 i 365 | debe estar entre 0 y 365 |
| } dies | } días |

## `backend/app/services/classroom_credentials_service.py`

| Original | Castellano |
|---|---|
| Alies | Alias |
| Alumne | Alumno |
| Cognoms | Apellidos |
| Contrasenya temporal | Contraseña temporal |
| Correu | Correo |
| El grup no existix | El grupo no existe |
| El grup no té matrícules actives | El grupo no tiene matrículas activas |
| Hi ha alumnes sense compte STUDENT actiu: revisa les matrícules | Hay alumnos sin una cuenta de estudiante activa. Revisa las matrículas |
| Hi ha comptes d'alumne duplicats | Hay cuentas de alumno duplicadas |
| No tens assignat este grup | No tienes asignado este grupo |
| Usuari sense permisos | Usuario sin permisos |

## `backend/app/services/database_backup_service.py`

| Original | Castellano |
|---|---|
| La còpia no supera la verificació d'integritat | La copia no supera la comprobación de integridad |
| No s'ha pogut generar la còpia de seguretat | No se ha podido generar la copia de seguridad |

## `backend/app/services/enrollment_service.py`

| Original | Castellano |
|---|---|
| No es pot matricular alumnat en un grup desactivat. | No se puede matricular alumnado en un grupo desactivado. |

## `backend/app/services/group_history_export_service.py`

| Original | Castellano |
|---|---|
| Alumne | Alumno |
| Anul·lat | Anulado |
| Cognoms | Apellidos |
| Data anul·lació | Fecha de anulación |
| Data conducta | Fecha de la conducta |
| Data registre | Fecha del registro |
| El grup no existix o no està disponible | El grupo no existe o no está disponible |
| ID moviment | ID del movimiento |
| Motiu anul·lació | Motivo de anulación |
| Observació | Observación |
| Punts aplicats | Puntos aplicados |
| Àlies | Alias |

## `backend/app/services/group_service.py`

| Original | Castellano |
|---|---|
| El grup no existix. | El grupo no existe. |
| Ja existix un grup amb este nom en el mateix curs. | Ya existe un grupo con ese nombre en el mismo curso. |
| L'estat del grup ha canviat. Actualitza la llista. | El estado del grupo ha cambiado. Actualiza la lista. |

## `backend/app/services/karma_level_service.py`

| Original | Castellano |
|---|---|
| Cal definir almenys un nivell de Karma. | Define al menos un nivel de karma. |
| El mínim d'un nivell supera el màxim. | El mínimo de un nivel supera el máximo. |
| El primer nivell ha de tindre mínim obert (NULL). | El primer nivel debe tener el mínimo abierto (NULL). |
| Els intervals de Karma han de ser consecutius, sense buits ni solapaments. | Los intervalos de karma deben ser consecutivos, sin huecos ni solapamientos. |
| Hi ha nivells amb intervals solapats. | Hay niveles con intervalos solapados. |
| L'últim nivell ha de tindre màxim obert (NULL). | El último nivel debe tener el máximo abierto (NULL). |
| La puntuació no correspon a cap nivell. | La puntuación no corresponde a ningún nivel. |

## `backend/app/services/karma_transaction_service.py`

| Original | Castellano |
|---|---|
| La data de la conducta no pot ser futura. | La fecha de la conducta no puede ser futura. |

## `backend/app/services/password_reset_service.py`

| Original | Castellano |
|---|---|
| El compte no existix. | La cuenta no existe. |
| L'estat del compte ha canviat. Actualitza la fitxa. | El estado de la cuenta ha cambiado. Actualiza la ficha. |
| No es pot restablir un compte inactiu. | No se puede restablecer una cuenta inactiva. |
| No pots restablir la teua pròpia contrasenya. | No puedes restablecer tu propia contraseña. |

## `backend/app/services/session_cleanup_service.py`

| Original | Castellano |
|---|---|
| cutoff ha de ser un enter Unix UTC no negatiu | cutoff debe ser un entero Unix UTC no negativo |

## `backend/app/services/teacher_group_summary_service.py`

| Original | Castellano |
|---|---|
| Grup no disponible | Grupo no disponible |

## `backend/app/services/teaching_assignment_service.py`

| Original | Castellano |
|---|---|
| No es pot assignar professorat a un grup desactivat. | No se puede asignar profesorado a un grupo desactivado. |
| No es pot reactivar una assignació d'un grup desactivat | No se puede reactivar una asignación de un grupo desactivado |

## `backend/tests/test_assignment_cu17.py`

| Original | Castellano |
|---|---|
| grup desactivat | grupo desactivado |

## `backend/tests/test_auto_animal_alias_cu16.py`

| Original | Castellano |
|---|---|
| Alumne | Alumno |

## `backend/tests/test_classroom_credentials_cu10.py`

| Original | Castellano |
|---|---|
| Alies | Alias |
| Contrasenya temporal | Contraseña temporal |
| Correu | Correo |

## `backend/tests/test_group_history_export_cu09.py`

| Original | Castellano |
|---|---|
| Anul·lat | Anulado |
| Data conducta | Fecha de la conducta |
| Data registre | Fecha del registro |
| ID moviment | ID del movimiento |
| Àlies | Alias |

## `backend/tests/test_group_summary_cu08.py`

| Original | Castellano |
|---|---|
| Alumne | Alumno |

## `backend/tests/test_karma_levels_cu19.py`

| Original | Castellano |
|---|---|
| Alumne | Alumno |

## `backend/tests/test_student_alias_cu12.py`

| Original | Castellano |
|---|---|
| Alumne | Alumno |

## `backend/tests/test_teacher_multiple_karma.py`

| Original | Castellano |
|---|---|
| Alumne | Alumno |

## `frontend/index.html`

| Original | Castellano |
|---|---|
| &lt;title>frontend&lt;/title> | &lt;title>Karma FPGB&lt;/title> |
| lang="en" | lang="es" |

## `frontend/src/App.tsx`

| Original | Castellano |
|---|---|
| Comprovant la sessió... | Comprobando la sesión... |
| Contrasenya | Contraseña |
| Correu electrònic | Correo electrónico |
| Error inesperat. | Error inesperado. |
| Iniciar sessió | Iniciar sesión |
| La sessió ha caducat. Torna a iniciar sessió. | La sesión ha caducado. Vuelve a iniciar sesión. |
| No es pot contactar amb el servidor. | No se puede contactar con el servidor. |
| No s’ha pogut tancar la sessió. | No se ha podido cerrar la sesión. |
| Plataforma de gestió de Karma | Plataforma de gestión de Karma |
| Tancar sessió | Cerrar sesión |
| Validant... | Validando... |

## `frontend/src/api/academicAnimals.ts`

| Original | Castellano |
|---|---|
| Camaleó Verd | Camaleón verde |
| Cangur Roig | Canguro rojo |
| Cavall Alat | Caballo alado |
| Coala Daurat | Koala dorado |
| Dofí Mular | Delfín mular |
| Eriçó Blau | Erizo azul |
| Falcó Pelegrí | Halcón peregrino |
| Flamenc Rosa | Flamenco rosa |
| Guineu Àrtica | Zorro ártico |
| Lleó Valent | León valiente |
| Llop Ibèric | Lobo ibérico |
| Panda Gegant | Panda gigante |
| Tauró Blau | Tiburón azul |
| Teixó Coratjós | Tejón valiente |
| Àguila Reial | Águila real |
| Ós Bru | Oso pardo |

## `frontend/src/api/admin.ts`

| Original | Castellano |
|---|---|
| No s’ha pogut consultar l’auditoria. | No se ha podido consultar la auditoría. |
| No s’han pogut consultar les anotacions. | No se han podido consultar las anotaciones. |
| No s’han pogut consultar les anul·lacions. | No se han podido consultar las anulaciones. |

## `frontend/src/api/adminAcademic.ts`

| Original | Castellano |
|---|---|
| Falta el camp original « | Falta el campo original « |
| Falta l’estat original del registre. | Falta el estado original del registro. |
| Grup incorrecte. | Grupo incorrecto. |
| Identificador invàlid per a editar el registre. | Identificador de registro no válido. |
| L’API ha retornat un format de llista no reconegut. | La API ha devuelto un formato de lista desconocido. |
| L’API no disposa d’esta consulta administrativa. | La API no ofrece esta consulta administrativa. |
| Operació no completada (HTTP | Operación incompleta (HTTP |
| Registre incorrecte. | Registro incorrecto. |
| Ruta amb paràmetres sense resoldre. | La ruta contiene parámetros pendientes. |
| Ruta no autoritzada per al client acadèmic. | Ruta no autorizada para el cliente académico. |
| ». Actualitza la pàgina. | ». Actualiza la página. |

## `frontend/src/api/adminAcademicConfig.ts`

| Original | Castellano |
|---|---|
| Alumnat | Alumnado |
| Alumne/a | Alumno/a |
| Assignacions docents | Asignaciones docentes |
| Cognoms | Apellidos |
| Compte associat | Cuenta asociada |
| Curs acadèmic | Curso académico |
| Grup | Grupo |
| Grups | Grupos |
| Matrícules | Matrículas |
| Nom | Nombre |
| Nom del grup | Nombre del grupo |
| Professor/a | Profesor/a |
| Àlies | Alias |

## `frontend/src/api/adminCatalog.ts`

| Original | Castellano |
|---|---|
| El llistat no aporta el camp original « | La lista no incluye el campo original « |
| Falta l’estat original per a verificar el canvi. | Falta el estado original para verificar el cambio. |
| Identificador de registre incorrecte. | Identificador de registro incorrecto. |
| La resposta del servidor no és un llistat reconegut. | El formato de la lista recibida es desconocido. |
| No s’ha confirmat la consulta en OpenAPI. | No se ha confirmado la consulta en OpenAPI. |
| Operació no completada (HTTP | Operación incompleta (HTTP |
| Ruta amb paràmetres sense resoldre. | La ruta contiene parámetros pendientes. |
| Ruta no reconeguda per al mòdul de catàlegs. | Ruta desconocida para el módulo de catálogos. |
| ». Actualitza les dades. | ». Actualiza los datos. |

## `frontend/src/api/adminCatalogConfig.ts`

| Original | Castellano |
|---|---|
| Conductes | Conductas |
| Descripció | Descripción |
| Màxim de punts | Máximo de puntos |
| Mínim de punts | Mínimo de puntos |
| Nivells de Karma | Niveles de Karma |
| Nom | Nombre |
| Privilegis | Privilegios |
| Punts | Puntos |
| Tipus | Tipo |

## `frontend/src/api/adminSystem.ts`

| Original | Castellano |
|---|---|
| El Karma inicial ha de ser un enter no negatiu. | El karma inicial debe ser un entero no negativo. |
| El backend no exposa una operació compatible de configuració. | El servidor no ofrece una operación de configuración compatible. |
| El servidor ha retornat una còpia buida. | El servidor ha devuelto una copia vacía. |
| Error en guardar (HTTP | Error al guardar (HTTP |
| La configuració rebuda no té els camps esperats. No s’han inventat valors. | La configuración recibida no contiene los campos esperados. |
| La consulta de configuració no apareix en OpenAPI. | La consulta de configuración no aparece en OpenAPI. |
| La resposta no conté un arxiu de còpia de seguretat reconegut. | La respuesta no contiene un archivo de copia de seguridad reconocido. |
| Mode de classificació invàlid. | Modo de clasificación no válido. |
| No es pot completar el camp obligatori « | No se puede completar el campo obligatorio « |
| No hi ha canvis per guardar. | No hay cambios que guardar. |
| No hi ha cap descàrrega de còpia de seguretat disponible. | No hay ninguna copia de seguridad disponible para descargar. |
| No s’ha pogut consultar la configuració (HTTP | No se ha podido consultar la configuración (HTTP |
| No s’ha pogut descarregar la còpia (HTTP | No se ha podido descargar la copia (HTTP |
| Ruta administrativa no autoritzada per este mòdul. | Ruta administrativa no autorizada para este módulo. |

## `frontend/src/api/adminUserActions.ts`

| Original | Castellano |
|---|---|
| Cognoms | Apellidos |
| Confirma la contrasenya | Confirma la contraseña |
| Contrasenya inicial | Contraseña inicial |
| Correu electrònic | Correo electrónico |
| Identificador de compte no vàlid. | Identificador de cuenta no válido. |
| Nom | Nombre |
| Operació no completada (HTTP | Operación incompleta (HTTP |
| Ruta administrativa no admesa. | Ruta administrativa no admitida. |

## `frontend/src/api/adminUsers.ts`

| Original | Castellano |
|---|---|
| No s’ha pogut carregar la relació d’usuaris. | No se ha podido cargar la lista de usuarios. |

## `frontend/src/api/auth.ts`

| Original | Castellano |
|---|---|
| Correu electrònic o contrasenya incorrectes. | Correo electrónico o contraseña incorrectos. |
| No s’ha pogut canviar la contrasenya. | No se ha podido cambiar la contraseña. |
| No s’ha pogut comprovar la sessió. | No se ha podido comprobar la sesión. |
| No s’ha pogut iniciar la sessió. | No se ha podido iniciar sesión. |
| No s’ha pogut tancar la sessió. | No se ha podido cerrar la sesión. |

## `frontend/src/api/groupRanking.ts`

| Original | Castellano |
|---|---|
| El grup té un format desconegut. | El grupo tiene un formato desconocido. |
| El llistat de grups no té un format vàlid. | La lista de grupos tiene un formato no válido. |
| El mode projector està reservat al professorat. | El modo proyector está reservado al profesorado. |
| La resposta del rànquing no utilitza els àlies. | La respuesta de la clasificación no utiliza los alias. |
| La resposta del rànquing no és vàlida. | La respuesta de la clasificación no es válida. |
| La resposta no respecta la pseudonimització requerida. | La respuesta no cumple la seudonimización requerida. |
| No es pot consultar el rànquing (HTTP | No se puede consultar la clasificación (HTTP |
| Selecciona un grup. | Selecciona un grupo. |
| Un registre del rànquing no té el format esperat. | Un registro de la clasificación tiene un formato inesperado. |

## `frontend/src/api/studentAccountLink.ts`

| Original | Castellano |
|---|---|
| Format de comptes no reconegut. | Formato de cuentas desconocido. |
| Identificador invàlid. | Identificador no válido. |
| L'operació no s'ha completat (HTTP | No se ha completado la operación (HTTP |

## `frontend/src/api/studentAlias.ts`

| Original | Castellano |
|---|---|
| La resposta del servidor no té el format esperat. | La respuesta del servidor tiene un formato inesperado. |
| No s’ha pogut canviar l’àlies. | No se ha podido cambiar el alias. |

## `frontend/src/api/studentKarma.ts`

| Original | Castellano |
|---|---|
| El backend encara no exposa una consulta personal de Karma compatible. | El servidor aún no ofrece una consulta personal de karma compatible. |
| El servidor ha retornat un historial no reconegut. | El servidor ha devuelto un historial con un formato desconocido. |
| La consulta de l’historial personal no està publicada en OpenAPI. | La consulta del historial personal no está publicada en OpenAPI. |
| La resposta del Karma personal no té un format reconegut. | El resumen personal de karma tiene un formato desconocido. |
| No es pot consultar el teu Karma (HTTP | No se puede consultar tu karma (HTTP |
| Ruta de consulta personal no autoritzada pel client. | Ruta de consulta personal no autorizada para el cliente. |

## `frontend/src/api/teacher.ts`

| Original | Castellano |
|---|---|
| No s’ha pogut anul·lar el moviment de Karma. | No se ha podido anular el movimiento de karma. |
| No s’ha pogut carregar el catàleg de conductes. | No se ha podido cargar el catálogo de conductas. |
| No s’ha pogut carregar el resum de Karma. | No se ha podido cargar el resumen de karma. |
| No s’ha pogut carregar l’alumnat. | No se ha podido cargar el alumnado. |
| No s’ha pogut carregar l’historial de Karma. | No se ha podido cargar el historial de karma. |
| No s’ha pogut registrar el moviment de Karma. | No se ha podido registrar el movimiento de karma. |
| No s’han pogut carregar els grups. | No se han podido cargar los grupos. |

## `frontend/src/components/AdminAcademic.tsx`

| Original | Castellano |
|---|---|
| + Nou registre | + Nuevo registro |
| . La secció està preparada, però no mostràrem dades inventades. | . Esta sección estará disponible cuando se publique la consulta. |
| ? Es conservaran les seues dades i l'historial. | ? Se conservarán sus datos y su historial. |
| Accions | Acciones |
| Actiu | Activo |
| Actius | Activos |
| Actualitzar | Actualizar |
| Alumne # | Alumno # |
| Alumne/a (ID) | Alumno/a (ID) |
| Assignar professorat | Asignar profesorado |
| Cancel·lar | Cancelar |
| Carregant dades... | Cargando datos... |
| Cognoms | Apellidos |
| Compte | Cuenta |
| Confirmació del canvi d'estat | Confirmación del cambio de estado |
| Confirmar canvi | Confirmar cambio |
| Curs acadèmic | Curso académico |
| El backend encara no oferix GET per a | El servidor aún no ofrece GET para |
| El servidor ha retornat una pàgina de dades. | El servidor ha devuelto una página de datos. |
| Els filtres s'apliquen únicament a la pàgina de registres carregada. | Los filtros solo se aplican a la página de registros cargada. |
| Estat | Estado |
| Estat actualitzat correctament. La modificació s’ha enviat al servidor. | Estado actualizado correctamente. |
| Estudiant # | Estudiante # |
| Fitxa del registre # | Ficha del registro # |
| Gestió acadèmica | Gestión académica |
| Grup # | Grupo # |
| Grup (ID) | Grupo (ID) |
| Grups, alumnat, matrícules i assignacions docents | Grupos, alumnado, matrículas y asignaciones docentes |
| Guardant... | Guardando... |
| Inactiu | Inactivo |
| Inactius | Inactivos |
| Matricular alumnat | Matricular alumnado |
| No hi ha registres que coincidisquen. | No hay registros que coincidan. |
| No s’ha pogut actualitzar l’estat. | No se ha podido actualizar el estado. |
| No s’han pogut recuperar les dades. | No se han podido recuperar los datos. |
| Nom | Nombre |
| Nom, àlies, NIA, curs o identificador | Nombre, alias, NIA, curso o identificador |
| Professor/a (ID) | Profesor/a (ID) |
| Tancar | Cerrar |
| Tipus de dades acadèmiques | Tipo de datos académicos |
| Total declarat: | Total declarado: |
| Tots | Todos |
| Usuari # | Usuario # |
| Veure | Ver |
| Vincular compte | Vincular cuenta |
| Vols | ¿Quieres |
| coincidències de | coincidencias de |
| el registre # | el registro # |
| registres carregats. | registros cargados. |
| Àlies | Alias |

## `frontend/src/components/AdminAcademicEditor.tsx`

| Original | Castellano |
|---|---|
| (en ús en este grup) | (en uso en este grupo) |
| (no està en la pàgina carregada) | (fuera de la página cargada) |
| Cal omplir el camp « | Completa el campo « |
| Cancel·lar | Cancelar |
| Comprovant els àlies del grup... | Comprobando los alias del grupo... |
| Compte # | Cuenta # |
| Edició | Edición |
| El camp « | El campo « |
| Els 18 àlies inicials estan ocupats en els registres carregats d’este grup. | Los 18 alias iniciales están ocupados en los registros cargados de este grupo. |
| Els camps obligatoris estan marcats amb un asterisc. La validació definitiva es fa en FastAPI. | Los campos obligatorios están marcados con un asterisco. FastAPI realiza la validación definitiva. |
| Es mostra el nom en valencià; es guarda el codi sense accents ni espais. | Se muestra el nombre en castellano y se guarda el código sin acentos ni espacios. |
| Esta operació no existix en l’OpenAPI actual. | Esta operación no existe en el contrato OpenAPI actual. |
| Este alumne ja té una matrícula en el grup seleccionat (també si està inactiva). | Este alumno ya tiene una matrícula en el grupo seleccionado, aunque esté inactiva. |
| Este professor ja té una assignació al grup seleccionat (també si està inactiva). | Este profesor ya tiene una asignación en el grupo seleccionado, aunque esté inactiva. |
| Este àlies ja està assignat en el grup seleccionat. | Este alias ya está asignado en el grupo seleccionado. |
| Estudiant # | Estudiante # |
| Grup # | Grupo # |
| Guardant... | Guardando... |
| Guardar dades | Guardar datos |
| La consulta només inclou una pàgina: la disponibilitat és provisional. | La consulta incluye una sola página. La disponibilidad es provisional. |
| Les comprovacions es fan sobre els registres carregats. FastAPI ha de validar sempre la unicitat i l’autorització. | Las comprobaciones utilizan los registros cargados. FastAPI verifica la unicidad y la autorización. |
| L’àlies ha de contindre entre 3 i 20 caràcters ASCII alfanumèrics, sense espais ni accents. | El alias debe tener entre 3 y 20 caracteres ASCII alfanuméricos, sin espacios ni acentos. |
| Modificació | Modificación |
| No has modificat cap dada. | No has modificado ningún dato. |
| No s’ha pogut guardar el registre. | No se ha podido guardar el registro. |
| No s’han pogut revisar els àlies existents. El servidor farà la comprovació definitiva. | No se han podido revisar los alias existentes. El servidor comprobará la disponibilidad. |
| Només es mostren comptes amb rol de professorat i que no consten inactius en la pàgina carregada. | Solo se muestran cuentas de profesorado que no constan como inactivas en la página cargada. |
| Proposar un àlies disponible | Proponer un alias disponible |
| Selecciona primer un grup. | Selecciona primero un grupo. |
| Selecciona una opció... | Selecciona una opción... |
| Tancar | Cerrar |
| Un altre àlies (manual) | Otro alias (manual) |
| » ha de ser un enter vàlid. | » debe ser un entero válido. |
| Àlies de l’animal | Alias del animal |
| Àlies manual (3–20 lletres o números ASCII) | Alias manual (3–20 letras o números ASCII) |

## `frontend/src/components/AdminCancellations.tsx`

| Original | Castellano |
|---|---|
| Actualitzar | Actualizar |
| Anul·lacions de Karma | Anulaciones de karma |
| Anul·lat per | Anulado por |
| Auditoria d’anul·lacions de Karma | Auditoría de anulaciones de karma |
| Carregant anul·lacions… | Cargando anulaciones… |
| Data d’anul·lació | Fecha de anulación |
| Esta consulta obté totes les anul·lacions del servidor per pàgines, no sols els registres visibles en la pantalla general d’anotacions. | Esta consulta recupera por páginas todas las anulaciones del servidor, incluidas las que quedan fuera de la pantalla general de anotaciones. |
| ID moviment | ID del movimiento |
| Mostrant | Mostrando |
| Motiu de l’anul·lació | Motivo de la anulación |
| Moviments anul·lats de tots els cursos, ordenats del més recent al més antic. Consulta de només lectura. | Movimientos anulados de todos los cursos, del más reciente al más antiguo. Consulta de solo lectura. |
| No hi ha moviments de Karma anul·lats. | No hay movimientos de karma anulados. |
| No s’han pogut carregar les anul·lacions. | No se han podido cargar las anulaciones. |
| Punts | Puntos |
| Registrat per | Registrado por |
| Següent | Siguiente |
| Usuari # | Usuario # |
| anul·lacions | anulaciones |
| ca-ES | es-ES |

## `frontend/src/components/AdminCatalogs.tsx`

| Original | Castellano |
|---|---|
| + Nou registre | + Nuevo registro |
| . No es mostraran dades inventades. | . |
| Accions | Acciones |
| Actives | Activas |
| Actualitzar | Actualizar |
| Administració de conductes i nivells | Administración de conductas y niveles |
| Aquesta operació no està disponible en OpenAPI. | Esta operación no está disponible en OpenAPI. |
| Cal emplenar el camp « | Completa el campo « |
| Cancel·lar | Cancelar |
| Carregant catàleg... | Cargando catálogo... |
| Catàleg a consultar | Catálogo que consultar |
| Catàlegs de Karma | Catálogos de karma |
| Catàlegs de conductes i nivells | Catálogos de conductas y niveles |
| Confirmació de canvi d'estat | Confirmación del cambio de estado |
| Deixa en blanc si el nivell no té aquest límit. | Deja el campo en blanco si el nivel carece de este límite. |
| Editar registre # | Editar registro # |
| El backend no exposa una consulta compatible per a | El servidor no ofrece una consulta compatible para |
| El mínim no pot superar el màxim del nivell. | El mínimo no puede superar el máximo del nivel. |
| El rang se solapa amb un altre nivell. Revisa els límits abans de guardar. | El intervalo se solapa con otro nivel. Revisa los límites antes de guardar. |
| El servidor ha retornat una pàgina. | El servidor ha devuelto una página. |
| Els punts han de ser positius per a conductes positives i negatius per a conductes negatives. | Los puntos deben ser positivos para las conductas positivas y negativos para las negativas. |
| Estat | Estado |
| Estat de la conducta actualitzat correctament. | Estado de la conducta actualizado correctamente. |
| Guardant... | Guardando... |
| Inactives | Inactivas |
| Intervals actualitzats i validats correctament. | Intervalos actualizados y validados correctamente. |
| La cerca filtra els registres carregats. | La búsqueda filtra los registros cargados. |
| La comprovació de rangs pot ser parcial perquè el servidor ha retornat una pàgina. | La comprobación de intervalos puede ser parcial porque el servidor ha devuelto una sola página. |
| Modificar rangs de punts / Afegir nivell | Modificar intervalos de puntos / Añadir nivel |
| No has modificat cap camp. | No has modificado ningún campo. |
| No hi ha registres que coincidisquen. | No hay registros que coincidan. |
| No s’ha pogut canviar l’estat. | No se ha podido cambiar el estado. |
| No s’ha pogut completar la petició. | No se ha podido completar la petición. |
| No s’han pogut recuperar les dades. | No se han podido recuperar los datos. |
| Nom | Nombre |
| Nom, punts, descripció... | Nombre, puntos, descripción... |
| Nou registre | Nuevo registro |
| Per a canviar els límits de punts, utilitza «Modificar rangs de punts / Afegir nivell». El botó «Editar» de cada fila només modifica nom, indicador, descripció i privilegis. Els rangs es guarden junts per a evitar buits o solapaments. | Para cambiar los límites, selecciona «Modificar intervalos de puntos / Añadir nivel». El botón «Editar» permite modificar el nombre, el indicador, la descripción y los privilegios de una fila. Los intervalos se guardan juntos para evitar huecos o solapamientos. |
| Privilegis | Privilegios |
| Punts | Puntos |
| Rang de punts | Intervalo de puntos |
| Registre actualitzat correctament. | Registro actualizado correctamente. |
| Registre creat correctament. | Registro creado correctamente. |
| Selecciona una opció | Selecciona una opción |
| Sense màxim | Sin máximo |
| Sense mínim | Sin mínimo |
| Tipus | Tipo |
| Total declarat: | Total declarado: |
| Totes | Todas |
| Vols | ¿Quieres |
| ca-ES | es-ES |
| caràcters com a mínim. | caracteres como mínimo. |
| caràcters. | caracteres. |
| coincidències de | coincidencias de |
| registres carregats. | registros cargados. |
| » ha de ser un enter. | » debe ser un entero. |
| » necessita | » necesita |
| » no està dins dels límits admesos. | » está fuera de los límites admitidos. |
| » supera els | » supera los |
| »? Els moviments històrics conservaran els punts originals. | »? Los movimientos históricos conservarán los puntos originales. |

## `frontend/src/components/AdminReports.tsx`

| Original | Castellano |
|---|---|
| Acció | Acción |
| Acció, entitat, identificadors... | Acción, entidad, identificadores... |
| Actualitzar | Actualizar |
| Anotacions anul·lades carregades | Anotaciones anuladas cargadas |
| Anotacions carregades | Anotaciones cargadas |
| Anotacions de Karma | Anotaciones de karma |
| Anotacions: | Anotaciones: |
| Anul·lat | Anulado |
| Anul·lats | Anulados |
| Auditoria | Auditoría |
| Auditoria: | Auditoría: |
| Carregant informació administrativa... | Cargando información administrativa... |
| Conducta, matrícula, professor, ID... | Conducta, matrícula, profesor, ID... |
| Consultes globals d’administració | Consultas globales de administración |
| Data | Fecha |
| El servidor ha retornat un format de llistat no reconegut. | El servidor ha devuelto una lista de formato desconocido. |
| Els filtres s'apliquen només sobre els registres rebuts, no sobre tota la base de dades. | Los filtros se aplican únicamente a los registros recibidos. |
| Entitat | Entidad |
| Entrades d’auditoria carregades | Entradas de auditoría cargadas |
| Es mostren | Se muestran |
| Estat | Estado |
| Filtrar els registres carregats | Filtrar los registros cargados |
| ID de l’entitat | ID de la entidad |
| ID d’usuari | ID de usuario |
| Informació real de l’API. Accés de només lectura per a l’administrador. | Consulta de los datos de la API. Acceso de solo lectura para administración. |
| No hi ha registres que coincidisquen amb els filtres. | Ningún registro coincide con los filtros. |
| No representa necessàriament el total de la base de dades | Puede diferir del total de la base de datos |
| No s’ha pogut carregar la informació. | No se ha podido cargar la información. |
| Per a consultar els registres amb detall, obri «Anotacions» o «Auditoria» en el menú lateral. | Para consultar los registros en detalle, abre «Anotaciones» o «Auditoría» en el menú lateral. |
| Professor | Profesor |
| Punts | Puntos |
| Pàgina retornada per l’API | Página devuelta por la API |
| Registres retornats per l’API | Registros devueltos por la API |
| Tots | Todos |
| Visió general | Vista general |
| Vàlid | Válido |
| Vàlids | Válidos |
| ca-ES | es-ES |
| carregats. | cargados. |
| registres dels | registros de los |

## `frontend/src/components/AdminStudentAccount.tsx`

| Original | Castellano |
|---|---|
| (no disponible en la llista) | (fuera de la lista) |
| Associa la fitxa de l’alumne amb un compte existent de rol STUDENT. No es modifica la matrícula. | Asocia la ficha del alumno a una cuenta existente con el rol de estudiante. La matrícula se conserva. |
| Cancel·lar | Cancelar |
| Carregant comptes... | Cargando cuentas... |
| Compte actual # | Cuenta actual # |
| Compte de l’estudiant | Cuenta del estudiante |
| Compte desvinculat correctament. | Cuenta desvinculada correctamente. |
| Compte d’accés: | Cuenta de acceso: |
| Compte vinculat correctament. | Cuenta vinculada correctamente. |
| Guardant... | Guardando... |
| Guardar vinculació | Guardar vinculación |
| La llista de comptes està paginada: poden faltar comptes. No n'associes un incorrecte. | La lista está paginada y puede que falten cuentas. Comprueba que has seleccionado la correcta. |
| La vinculació serà rebutjada si el compte ja pertany a un altre alumne. | La vinculación se rechazará si la cuenta ya pertenece a otro alumno. |
| No es poden carregar els comptes. | No se pueden cargar las cuentas. |
| No s’ha pogut guardar la vinculació. | No se ha podido guardar la vinculación. |
| Vincular compte d'estudiant | Vincular cuenta de estudiante |
| — Sense compte (desvincular) — | — Sin cuenta (desvincular) — |
| — inactiu | — inactivo |

## `frontend/src/components/AdminSystem.tsx`

| Original | Castellano |
|---|---|
| Actualitzar | Actualizar |
| Auditoria | Auditoría |
| Cancel·lar | Cancelar |
| Canvis guardats. S’ha tornat a consultar la configuració al servidor. | Cambios guardados. Se ha vuelto a consultar la configuración del servidor. |
| Carregant la configuració... | Cargando la configuración... |
| Configuració del sistema | Configuración del sistema |
| Configuració global i còpies de seguretat | Configuración global y copias de seguridad |
| Confirmació de còpia de seguretat | Confirmación de la copia de seguridad |
| Confirmar configuració | Confirmar configuración |
| Confirmar els canvis de configuració | Confirmar los cambios de configuración |
| Confirmar i guardar | Confirmar y guardar |
| Confirmes que guardaràs l’arxiu en un dispositiu segur, sense compartir-lo públicament? | ¿Confirmas que guardarás el archivo en un dispositivo seguro sin compartirlo públicamente? |
| Curs acadèmic actual | Curso académico actual |
| Còpia de seguretat de SQLite | Copia de seguridad de SQLite |
| Descarregar còpia | Descargar copia |
| Descàrrega iniciada. Conserva la còpia en un lloc segur i restringit. | Descarga iniciada. Guarda la copia en un lugar seguro y de acceso restringido. |
| El backend ha d’aplicar les regles de privacitat segons el rol i el mode projector. | El servidor debe aplicar las reglas de privacidad según el rol y el modo proyector. |
| El canvi de rànquing pot afectar la informació que es mostra als usuaris. | Cambiar la clasificación puede afectar a la información visible para los usuarios. |
| El manteniment de comptes, la configuració i les anotacions han de continuar auditant-se al servidor. | El mantenimiento de cuentas, la configuración y las anotaciones deben seguir auditándose en el servidor. |
| El registre d’auditoria continua disponible en la secció | El registro de auditoría sigue disponible en la sección |
| Guardant... | Guardando... |
| Karma inicial de les noves matrícules | Karma inicial de las nuevas matrículas |
| La configuració es pot consultar, però no hi ha una operació d’edició compatible en OpenAPI. | La configuración está disponible para consulta. OpenAPI no ofrece una operación de edición compatible. |
| La consulta de configuració no està publicada en l’OpenAPI actual. No es mostraran valors de prova. | El contrato OpenAPI actual no incluye la consulta de configuración. |
| La còpia pot contindre dades personals de l’alumnat, comptes i historial de Karma. Guarda-la en una ubicació protegida. | La copia puede contener datos personales del alumnado, cuentas e historial de karma. Guárdala en una ubicación protegida. |
| La modificació del curs requerix un procediment administratiu específic amb comprovacions de matrícules. No està habilitada en aquest formulari general. | El cambio de curso requiere un procedimiento administrativo específico que comprueba las matrículas. Esta opción está fuera del formulario general. |
| Mode de classificació | Modo de clasificación |
| Mode de rànquing: | Modo de clasificación: |
| Modificar este valor no hauria d’alterar els saldos inicials ja congelats en matrícules existents. | Cambiar este valor no debería alterar los saldos iniciales de las matrículas existentes. |
| No s’ha detectat un endpoint de descàrrega binària compatible. No es genera cap arxiu fictici. | No hay una operación compatible para descargar el archivo de copia de seguridad. |
| No s’ha pogut obtindre la configuració. | No se ha podido obtener la configuración. |
| Nominal (segons permisos del servidor) | Nominal (según los permisos del servidor) |
| Paràmetres generals | Parámetros generales |
| Preferències generals, visibilitat del rànquing i protecció de dades. | Preferencias generales, visibilidad de la clasificación y protección de datos. |
| Preparant còpia... | Preparando copia... |
| Preparar descàrrega | Preparar descarga |
| Pseudonimitzada (àlies) | Seudonimizada (alias) |
| Revisar canvis | Revisar cambios |
| S’ha produït un error. | Se ha producido un error. |
| {settings.ranking_mode} → {ranking} | {modes.find(mode => mode.id === settings.ranking_mode)?.name ?? settings.ranking_mode} → {modes.find(mode => mode.id === ranking)?.name ?? ranking} |

## `frontend/src/components/AdminUserEditor.tsx`

| Original | Castellano |
|---|---|
| Activar compte | Activar cuenta |
| Cancel·lar | Cancelar |
| Compte: | Cuenta: |
| Confirma esta operació administrativa sobre el compte seleccionat. | Confirma esta operación administrativa sobre la cuenta seleccionada. |
| Confirmes que vols desactivar este compte? L'usuari deixarà de poder accedir a Karma FPGB. | ¿Quieres desactivar esta cuenta? El usuario perderá el acceso a Karma FPGB. |
| Contrasenya temporal proporcionada pel servidor: | Contraseña temporal proporcionada por el servidor: |
| Contrasenyes | Contraseñas |
| Crear un compte | Crear una cuenta |
| Desactivar compte | Desactivar cuenta |
| Editar compte | Editar cuenta |
| El restabliment pot invalidar les sessions existents. Confirma'l únicament si és necessari. | El restablecimiento puede invalidar las sesiones existentes. Confírmalo solo si es necesario. |
| Falta el camp obligatori: | Falta el campo obligatorio: |
| Guardant... | Guardando... |
| He guardat la contrasenya; tancar | He guardado la contraseña. Cerrar |
| Mostra-la únicament a la persona autoritzada. No es guardarà en el navegador. | Muéstrala únicamente a la persona autorizada. No se guardará en el navegador. |
| No hi ha canvis per a guardar. | No hay cambios que guardar. |
| Operació completada. | Operación completada. |
| Operació completada: | Operación completada: |
| Operació no disponible en el contracte OpenAPI. | Operación no disponible en el contrato OpenAPI. |
| Restablir la contrasenya | Restablecer la contraseña |
| Selecciona una opció... | Selecciona una opción... |
| S’ha produït un error inesperat. | Se ha producido un error inesperado. |
| Tancar | Cerrar |
| value={option}>{option}&lt;/option> | value={option}>{option === 'TEACHER' ? 'Profesorado' : option === 'STUDENT' ? 'Alumnado' : option}&lt;/option> |

## `frontend/src/components/AdminUsers.tsx`

| Original | Castellano |
|---|---|
| (total declarat: | (total declarado: |
| + Nou compte | + Nueva cuenta |
| Acció | Acción |
| Actiu | Activo |
| Actius | Activos |
| Actius carregats | Activos cargados |
| Actualitzar | Actualizar |
| Administració | Administración |
| Alumnat | Alumnado |
| Buscar per nom, correu o identificador | Buscar por nombre, correo o identificador |
| Canvi de contrasenya | Cambio de contraseña |
| Canvi obligatori | Cambio obligatorio |
| Carregant comptes... | Cargando cuentas... |
| Comptes carregats | Cuentas cargadas |
| Comptes d'usuari | Cuentas de usuario |
| Consulta i gestió de comptes d'usuari, amb permisos comprovats pel servidor. | Consulta y gestión de cuentas de usuario con permisos verificados por el servidor. |
| Contrasenya | Contraseña |
| Correu electrònic | Correo electrónico |
| Desconegut | Desconocido |
| Editar compte | Editar cuenta |
| El servidor ha retornat un format de llistat d’usuaris desconegut. | El servidor ha devuelto una lista de usuarios con un formato desconocido. |
| Els filtres s'apliquen únicament als registres carregats. | Los filtros solo se aplican a los registros cargados. |
| Escriu per a buscar... | Escribe para buscar... |
| Estat | Estado |
| Fitxa de compte | Ficha de cuenta |
| Fitxa del compte # | Ficha de la cuenta # |
| Gestió d'usuaris | Gestión de usuarios |
| Inactiu | Inactivo |
| Inactius | Inactivos |
| Inactius carregats | Inactivos cargados |
| L'API ha retornat una pàgina de comptes | La API ha devuelto una página de cuentas |
| La llista conté registres no reconeguts. | La lista contiene registros desconocidos. |
| La llista correspon als registres retornats per l’API. | La lista contiene los registros devueltos por la API. |
| No hi ha comptes que coincidisquen amb els filtres. | Ninguna cuenta coincide con los filtros. |
| No pots desactivar el teu propi compte | No puedes desactivar tu propia cuenta |
| No requerit | No requerido |
| No s’han pogut consultar els comptes. | No se han podido consultar las cuentas. |
| Nom | Nombre |
| Nom i correu | Nombre y correo |
| Obligatori | Obligatorio |
| Professorat | Profesorado |
| Restablir contrasenya | Restablecer contraseña |
| Sense nom registrat | Sin nombre registrado |
| Tancar | Cerrar |
| Tancar fitxa | Cerrar ficha |
| Tots | Todos |
| Veure fitxa | Ver ficha |
| coincidències dels | coincidencias de las |
| comptes carregats. | cuentas cargadas. |

## `frontend/src/components/ChangePasswordForm.tsx`

| Original | Castellano |
|---|---|
| Actualitza la contrasenya del teu compte. | Actualiza la contraseña de tu cuenta. |
| Cancel·lar | Cancelar |
| Canviar la contrasenya | Cambiar la contraseña |
| Confirmar contrasenya | Confirmar contraseña |
| Contrasenya actual | Contraseña actual |
| Guardant... | Guardando... |
| Guardar la nova contrasenya | Guardar la nueva contraseña |
| La confirmació no coincidix amb la nova contrasenya. | La confirmación no coincide con la nueva contraseña. |
| La contrasenya nova ha de ser diferent de l’actual. | La nueva contraseña debe ser diferente de la actual. |
| No s’ha pogut canviar la contrasenya. | No se ha podido cambiar la contraseña. |
| Nova contrasenya | Nueva contraseña |
| Per seguretat, les funcionalitats del teu rol estan bloquejades fins que completes el canvi. | Por seguridad, las funciones de tu rol están bloqueadas hasta que completes el cambio. |
| És obligatori canviar la contrasenya abans d’utilitzar Karma FPGB. | Debes cambiar la contraseña antes de utilizar Karma FPGB. |

## `frontend/src/components/ClassroomCredentialsExport.tsx`

| Original | Castellano |
|---|---|
| . Les contrasenyes anteriors i les sessions obertes deixaran de funcionar. Descarrega el fitxer una sola vegada, entrega cada credencial individualment i elimina el CSV quan acabes. | . Las contraseñas anteriores y las sesiones abiertas dejarán de funcionar. Descarga el archivo una sola vez, entrega cada credencial individualmente y elimina el CSV al terminar. |
| Atenció: operació irreversible. | Atención: operación irreversible. |
| Cancel·lar | Cancelar |
| Confirmació d’exportació de credencials | Confirmación de exportación de credenciales |
| Confirmar i descarregar CSV | Confirmar y descargar CSV |
| Es generaran contrasenyes noves per a tot l’alumnat actiu de | Se generarán contraseñas nuevas para todo el alumnado activo de |
| Exportar credencials d’aula | Exportar credenciales de aula |
| Generant credencials… | Generando credenciales… |
| No s’ha pogut descarregar el CSV. | No se ha podido descargar el CSV. |
| Resposta sense JSON | Respuesta sin JSON |
| credencials-grup- | credenciales-grupo- |

## `frontend/src/components/GroupHistoryExport.tsx`

| Original | Castellano |
|---|---|
| -des-de- | -desde- |
| -fins- | -hasta- |
| Exportant… | Exportando… |
| Exportar des de | Exportar desde |
| Exportar historial de Karma (CSV) | Exportar historial de karma (CSV) |
| La data inicial no pot ser posterior a la final. | La fecha inicial no puede ser posterior a la final. |
| No s'ha pogut exportar l'historial (HTTP | No se ha podido exportar el historial (HTTP |
| No s'ha pogut exportar l'historial. | No se ha podido exportar el historial. |
| Tot l'historial | Todo el historial |
| fins a | hasta |
| karma-grup- | karma-grupo- |

## `frontend/src/components/GroupRanking.tsx`

| Original | Castellano |
|---|---|
| Actualitzar | Actualizar |
| Alumne/a | Alumno/a |
| Cap grup disponible | Ningún grupo disponible |
| Carregant la classificació... | Cargando la clasificación... |
| Classificació per Karma del curs actual | Clasificación por karma del curso actual |
| Classificació pseudonimitzada amb àlies | Clasificación seudonimizada con alias |
| Consulta la teua posició en la classificació del grup. | Consulta tu posición en la clasificación del grupo. |
| Eixir del projector | Salir del proyector |
| El següent lloc amb més punts està a | La siguiente posición con más puntos está a |
| Els empats compartixen posició. Les anotacions anul·lades no sumen ni resten punts. | Los empates comparten posición. Las anotaciones anuladas no suman ni restan puntos. |
| Encara no hi ha alumnat amb matrícula activa en este grup. | Este grupo aún no tiene alumnado con matrícula activa. |
| Estàs en la puntuació més alta del grup. Continua així! | ¡Tienes la puntuación más alta del grupo! Sigue así. |
| Grup | Grupo |
| LA TEUA POSICIÓ | TU POSICIÓN |
| La teua posició | Tu posición |
| Mode projector | Modo proyector |
| Nivell | Nivel |
| No s’ha pogut recuperar la classificació. | No se ha podido recuperar la clasificación. |
| No s’han pogut carregar els grups. | No se han podido cargar los grupos. |
| No tens cap grup autoritzat en el curs acadèmic actual. Comprova amb l’administració que l’assignació docent estiga activa i que el curs del grup coincidisca amb el curs vigent configurat. | No tienes grupos autorizados en el curso actual. Comprueba con administración que la asignación docente esté activa y que el curso del grupo coincida con el configurado. |
| Posició | Posición |
| Rànquing del grup | Clasificación del grupo |
| Rànquing — Mode projector | Clasificación — Modo proyector |
| Sense nivell assignat | Sin nivel asignado |
| Vista amb àlies | Vista con alias |
| Vista nominal autoritzada | Vista nominal autorizada |
| participants | participantes |
| punts | puntos |
| Àlies | Alias |

## `frontend/src/components/LevelIntervalsEditor.tsx`

| Original | Castellano |
|---|---|
| + Afegir nivell | + Añadir nivel |
| Cancel·lar | Cancelar |
| Deixa en blanc el mínim del primer nivell i el màxim de l’últim. Tots els límits s'actualitzaran junts o no es guardarà cap canvi. | Deja en blanco el mínimo del primer nivel y el máximo del último. Los límites se actualizan en una sola operación. |
| Descartar nivell nou | Descartar nivel nuevo |
| Descripció | Descripción |
| Edició conjunta dels intervals de Karma | Edición conjunta de los intervalos de karma |
| Editar intervals conjuntament | Editar intervalos conjuntamente |
| El catàleg conté un nivell amb dades no reconegudes. | El catálogo contiene un nivel con datos desconocidos. |
| El primer nivell ha de tindre el mínim en blanc i l’últim, el màxim en blanc. | Deja en blanco el mínimo del primer nivel y el máximo del último. |
| Els límits han de ser enters o estar en blanc (extrems oberts). | Los límites deben ser enteros o quedar en blanco (extremos abiertos). |
| Els nivells han de ser consecutius, sense solapaments ni buits. | Los niveles deben ser consecutivos, sin solapamientos ni huecos. |
| Els nivells nous necessiten nom i indicador visual. | Los niveles nuevos necesitan un nombre y un indicador visual. |
| Guardant... | Guardando... |
| Màxim | Máximo |
| Màxim de | Máximo de |
| Mínim | Mínimo |
| Mínim de | Mínimo de |
| Nivell | Nivel |
| Nivell nou | Nivel nuevo |
| No s’han pogut guardar els intervals. | No se han podido guardar los intervalos. |
| Nom | Nombre |
| Privilegis | Privilegios |
| Un nivell té el mínim superior al màxim. | El mínimo de un nivel supera su máximo. |
| Validar i guardar tots els intervals | Validar y guardar todos los intervalos |

## `frontend/src/components/RoleDashboard.tsx`

| Original | Castellano |
|---|---|
| Administració | Administración |
| Alumnat | Alumnado |
| Anotacions | Anotaciones |
| Anul·lacions | Anulaciones |
| Auditoria | Auditoría |
| Auditoria de moviments de Karma anul·lats. | Auditoría de movimientos de karma anulados. |
| Canviar contrasenya | Cambiar contraseña |
| Catàlegs | Catálogos |
| Classificació per grup amb les dades autoritzades. | Clasificación por grupo con los datos autorizados. |
| Conductes i nivells de Karma. | Conductas y niveles de karma. |
| Configuració | Configuración |
| Consulta del registre d’accions. | Consulta del registro de acciones. |
| Consulta global de moviments de Karma. | Consulta global de movimientos de karma. |
| Consulta l’alumnat i registra moviments de Karma. | Consulta el alumnado y registra movimientos de karma. |
| El meu Karma | Mi karma |
| El teu rol no té un panell configurat. Contacta amb l’administrador. | Tu rol no tiene un panel configurado. Contacta con administración. |
| Els meus grups | Mis grupos |
| Gestió de comptes i permisos. | Gestión de cuentas y permisos. |
| Gestió dels grups acadèmics. | Gestión de los grupos académicos. |
| Gestió d’estudiants i matrícules. | Gestión de estudiantes y matrículas. |
| Grups | Grupos |
| Informació individual autoritzada. | Información individual autorizada. |
| Inici | Inicio |
| La navegació d’aquesta secció ja està preparada. La funcionalitat i les dades reals s’implementaran en el pròxim mòdul. | La navegación de esta sección está preparada. Las funciones y los datos estarán disponibles en el próximo módulo. |
| Navegació principal | Navegación principal |
| Opcions globals i còpies de seguretat. | Opciones globales y copias de seguridad. |
| Professorat | Profesorado |
| Resum de les opcions disponibles per al teu rol. | Resumen de las opciones disponibles para tu rol. |
| Rol no reconegut | Rol desconocido |
| Rànquing | Clasificación |
| Seccions del teu rol | Secciones de tu rol |
| Tancant... | Cerrando... |
| Tancar sessió | Cerrar sesión |
| Tens un registre múltiple en curs o pendent de revisió. Finalitza'l abans de canviar de secció o tancar la sessió. | Tienes un registro múltiple en curso o pendiente de revisión. Finalízalo antes de cambiar de sección o cerrar sesión. |
| Tornar a l’inici | Volver al inicio |
| Usuaris | Usuarios |
| Veure secció → | Ver sección → |

## `frontend/src/components/StudentAliasDialog.tsx`

| Original | Castellano |
|---|---|
| Cancel·lar | Cancelar |
| Canviar el meu àlies | Cambiar mi alias |
| De 3 a 20 lletres sense accents o números; sense espais. Ha de ser únic en el grup. | De 3 a 20 letras sin acentos o números, sin espacios. Debe ser único en el grupo. |
| Error desconegut. | Error desconocido. |
| Guardant… | Guardando… |
| Guardar àlies | Guardar alias |
| L’àlies es mostra al rànquing del teu grup. No canvia el teu nom real ni les anotacions de Karma. | El alias aparece en la clasificación del grupo. Tu nombre real y las anotaciones de karma se conservan. |
| Àlies nou | Alias nuevo |

## `frontend/src/components/StudentKarma.tsx`

| Original | Castellano |
|---|---|
| punts` | puntos` |
| 'punts' | 'puntos' |
| . No es mostra com un historial complet. | . La consulta está paginada. |
| Actualitzar | Actualizar |
| Anteriors | Anteriores |
| Anul·lada | Anulada |
| Canviar àlies | Cambiar alias |
| Cap al nivell següent | Hacia el siguiente nivel |
| Carregant les teues dades... | Cargando tus datos... |
| Carregant moviments... | Cargando movimientos... |
| Consulta el teu nivell i continua construint el teu progrés. | Consulta tu nivel y sigue progresando. |
| Consulta els teus punts, el nivell i les conductes registrades. | Consulta tus puntos, tu nivel y las conductas registradas. |
| Continua sumant conductes positives: cada punt compta. | Sigue sumando conductas positivas. Cada punto cuenta. |
| Data de la conducta | Fecha de la conducta |
| Data no disponible | Fecha no disponible |
| Des de | Desde |
| EL TEU PERFIL | TU PERFIL |
| El backend encara no publica una consulta personal d'historial. | El servidor aún no ofrece una consulta de historial personal. |
| El meu Karma | Mi karma |
| El meu nivell | Mi nivel |
| El meu perfil | Mi perfil |
| El meu àlies | Mi alias |
| El teu progrés de Karma | Tu progreso de karma |
| Encara no hi ha una API personal de l'estudiant disponible. Cal implementar la consulta del Karma propi al backend. | La API aún no ofrece la consulta del karma personal. |
| Encara no tens cap conducta registrada. | Todavía no tienes conductas registradas. |
| Es mostra una pàgina de l'historial | Se muestra una página del historial |
| Estat | Estado |
| Et falten | Te faltan |
| Evolució de Karma: de | Evolución del karma: de |
| Evolució del meu Karma | Evolución de mi karma |
| L'evolució completa no està disponible amb les dades retornades. | La evolución completa no está disponible con los datos recibidos. |
| La teua identitat en el rànquing | Tu identidad en la clasificación |
| Moviments | Movimientos |
| Nivell no disponible | Nivel no disponible |
| No es pot recuperar l’historial. | No se puede recuperar el historial. |
| No podem recuperar el teu Karma en este moment. | No se puede recuperar tu karma en este momento. |
| Nom utilitzat en el rànquing | Nombre utilizado en la clasificación |
| Paginació de l'historial personal | Paginación del historial personal |
| Per a consultar les teues conductes i l'evolució dels punts, entra en «El meu Karma». | Para consultar tus conductas y la evolución de los puntos, entra en «Mi karma». |
| Privilegis del meu nivell | Privilegios de mi nivel |
| Progrés cap al nivell següent | Progreso hacia el siguiente nivel |
| Pròxim objectiu | Próximo objetivo |
| Punts | Puntos |
| Registre d'accions | Registro de acciones |
| Resum de la pàgina d'historial | Resumen de la página de historial |
| Revisa les conductes que han influït en el teu Karma. | Revisa las conductas que han influido en tu karma. |
| Següents | Siguientes |
| Vigent | Vigente |
| anotacions en esta pàgina | anotaciones en esta página |
| ca-ES | es-ES |
| fins a | hasta |
| negatives | negativas |
| positives | positivas |
| punts | puntos |
| punts per arribar als | puntos para llegar a los |
| punts, sense comptar les anotacions anul·lades. | puntos, excluidas las anotaciones anuladas. |
| Àlies actualitzat: | Alias actualizado: |

## `frontend/src/components/TeacherGroupSummary.tsx`

| Original | Castellano |
|---|---|
| Alumnes actius | Alumnos activos |
| Anotacions | Anotaciones |
| Carregant resum... | Cargando resumen... |
| Conductes més freqüents (període seleccionat) | Conductas más frecuentes (periodo seleccionado) |
| Des de | Desde |
| Distribució de l'alumnat per nivells | Distribución del alumnado por niveles |
| El Karma i els nivells són actuals. Les anotacions i les conductes més freqüents corresponen al període seleccionat. | El karma y los niveles son actuales. Las anotaciones y las conductas más frecuentes corresponden al periodo seleccionado. |
| Error de connexió. | Error de conexión. |
| Fins a | Hasta |
| Indicadors només de matrícules actives. Els moviments anul·lats no alteren el saldo. | Los indicadores corresponden a matrículas activas. Los movimientos anulados no alteran el saldo. |
| Mitjana actual | Media actual |
| Moviments anul·lats | Movimientos anulados |
| Moviments negatius | Movimientos negativos |
| Moviments positius | Movimientos positivos |
| Mínim / màxim | Mínimo / máximo |
| No hi ha anotacions vàlides en este període. | No hay anotaciones válidas en este periodo. |
| No s'ha pogut carregar el resum (HTTP | No se ha podido cargar el resumen (HTTP |
| Punts | Puntos |
| Resum de Karma del grup | Resumen de karma del grupo |
| Tot el curs | Todo el curso |
| ca-ES | es-ES |

## `frontend/src/components/TeacherGroups.tsx`

| Original | Castellano |
|---|---|
| Accions | Acciones |
| Actualitzar alumnat | Actualizar alumnado |
| Actualitzar grups | Actualizar grupos |
| Alumnat | Alumnado |
| Alumnat de | Alumnado de |
| Alumne/a | Alumno/a |
| Aquest grup no té matrícules actives. | Este grupo no tiene matrículas activas. |
| Carregant els teus grups... | Cargando tus grupos... |
| Carregant l’alumnat... | Cargando el alumnado... |
| Curs | Curso |
| Els meus grups | Mis grupos |
| Estadístiques | Estadísticas |
| Estudiant | Estudiante |
| Falta l'identificador de matrícula en la resposta de l'API | Falta el identificador de matrícula en la respuesta de la API |
| Grups assignats | Grupos asignados |
| Nivell | Nivel |
| No tens grups docents actius assignats en el curs actual. | No tienes grupos docentes activos asignados en el curso actual. |
| Puntuació actual segons el registre del servidor | Puntuación actual según el registro del servidor |
| Registrar Karma per a | Registrar karma para |
| Registre múltiple de Karma | Registro múltiple de karma |
| Registre ràpid de Karma | Registro rápido de karma |
| Selecciona un grup | Selecciona un grupo |
| Selecciona un grup per a consultar-ne l’alumnat. | Selecciona un grupo para consultar su alumnado. |
| S’ha produït un error de connexió. | Se ha producido un error de conexión. |
| Tancar | Cerrar |
| Tancar registre múltiple | Cerrar registro múltiple |
| Veure fitxa | Ver ficha |
| Vista del grup | Vista del grupo |
| alumnes actius | alumnos activos |
| ca-ES | es-ES |
| Àlies | Alias |

## `frontend/src/components/TeacherKarmaBulkForm.tsx`

| Original | Castellano |
|---|---|
| /500 caràcters | /500 caracteres |
| 1. Alumnat destinatari ( | 1. Alumnado destinatario ( |
| 2. Conducta comuna | 2. Conducta común |
| 3. Data i hora comunes de la conducta | 3. Fecha y hora comunes de la conducta |
| 4. Observacions comunes (opcional) | 4. Observaciones comunes (opcional) |
| Alumne/a | Alumno/a |
| Carregant conductes... | Cargando conductas... |
| Confirmació abans de registrar | Confirmación antes de registrar |
| Confirmar el registre múltiple | Confirmar el registro múltiple |
| Confirmar registre per a | Confirmar registro para |
| Confirmat | Confirmado |
| Data de la conducta: | Fecha de la conducta: |
| Detall | Detalle |
| Estat | Estado |
| Estudiant | Estudiante |
| Finalitzar | Finalizar |
| Finalitzar i tornar al grup | Finalizar y volver al grupo |
| Grup: | Grupo: |
| Hi ha | Hay |
| Les anotacions es registraran individualment i quedaran auditades. Si es produïx algun error, és possible que algunes s'hagen guardat i altres no. | Cada anotación se registra y se audita individualmente. Si se produce un error, algunas pueden haberse guardado. |
| Modificar selecció | Modificar selección |
| Negatives | Negativas |
| Netejar selecció | Limpiar selección |
| No confirmat | Sin confirmar |
| No hi ha matrícules vàlides per a registrar Karma. | No hay matrículas válidas para registrar karma. |
| Observació | Observación |
| Observació comuna: | Observación común: |
| Observació que constarà en cada moviment... | Observación que aparecerá en cada movimiento... |
| Pendent | Pendiente |
| Per defecte, ara. Pots indicar una data i hora anteriors. | Por defecto se utiliza el momento actual. Puedes indicar una fecha y hora anteriores. |
| Positives | Positivas |
| Registrant anotacions... | Registrando anotaciones... |
| Registrar una conducta a diversos alumnes | Registrar una conducta para varios alumnos |
| Registre de Karma múltiple | Registro múltiple de karma |
| Resultat del registre múltiple | Resultado del registro múltiple |
| Resultat no confirmat (connexió o servidor). Reintenta amb la mateixa clau. | Resultado sin confirmar (conexión o servidor). Reintenta con la misma clave. |
| Revisar anotació múltiple | Revisar anotación múltiple |
| Selecciona els destinataris, la conducta i les observacions. Abans de registrar-la veuràs una confirmació amb el nombre d'alumnes i els punts per persona. | Selecciona los destinatarios, la conducta y las observaciones. Antes de registrar la conducta verás el número de alumnos y los puntos por persona. |
| Selecciona una data i hora vàlides que no siguen futures. | Selecciona una fecha y una hora válidas que no sean futuras. |
| Seleccionar tot el grup | Seleccionar todo el grupo |
| S’ha produït un error inesperat. | Se ha producido un error inesperado. |
| Tancar registre múltiple | Cerrar registro múltiple |
| Totes | Todas |
| Totes les anotacions han quedat confirmades. Pots finalitzar i comprovar els nous saldos. | Todas las anotaciones están confirmadas. Puedes finalizar y comprobar los nuevos saldos. |
| alumnes | alumnos |
| amb | con |
| anotacions confirmades. | anotaciones confirmadas. |
| anotacions pendents | anotaciones pendientes |
| anotacions pendents o no confirmades. Pots reintentar-les amb les mateixes claus d'idempotència: les anotacions ja confirmades no es tornaran a enviar. | anotaciones pendientes o sin confirmar. Puedes reintentarlas con las mismas claves de idempotencia. Las anotaciones confirmadas no se volverán a enviar. |
| ca-ES | es-ES |
| punts per alumne | puntos por alumno |
| punts per alumne). | puntos por alumno). |
| punts) | puntos) |
| rebran la conducta | recibirán la conducta |
| seleccionats) | seleccionados) |

## `frontend/src/components/TeacherKarmaCancellation.tsx`

| Original | Castellano |
|---|---|
| Alumne/a: | Alumno/a: |
| Anul·lant... | Anulando... |
| Anul·lar moviment | Anular movimiento |
| Confirmar anul·lació | Confirmar anulación |
| Confirmar l’anul·lació | Confirmar la anulación |
| Conservar el moviment | Conservar el movimiento |
| El motiu ha de tindre entre | El motivo debe tener entre |
| El moviment # | El movimiento # |
| El moviment continuarà en l’historial, però deixarà de comptar per al saldo. L’anul·lació no es pot desfer. | El movimiento seguirá en el historial y dejará de contar para el saldo. La anulación es irreversible. |
| Ex.: Anotació duplicada per error durant la classe | Ej.: Anotación duplicada por error durante la clase |
| Motiu de l’anul·lació (obligatori) | Motivo de la anulación (obligatorio) |
| Moviment # | Movimiento # |
| No s’ha pogut confirmar si l’anul·lació s’ha completat. | No se ha podido confirmar la anulación. |
| No tornes a enviar-la automàticament: tanca el formulari, | Antes de volver a enviarla, cierra el formulario, |
| S’ha produït un error de connexió. | Se ha producido un error de conexión. |
| Tancar | Cerrar |
| actualitza la fitxa i comprova l’estat del moviment. | actualiza la ficha y comprueba el estado del movimiento. |
| anul·lat correctament. El saldo s’ha actualitzat. | anulado correctamente. Se ha actualizado el saldo. |
| ca-ES | es-ES |
| caràcters (mínim | caracteres (mínimo |
| caràcters. | caracteres. |
| ja estava anul·lat. Historial actualitzat. | ya estaba anulado. Historial actualizado. |
| punts) | puntos) |
| · Moviment # | · Movimiento # |

## `frontend/src/components/TeacherKarmaForm.tsx`

| Original | Castellano |
|---|---|
| . Els punts s’aplicaran automàticament segons el catàleg. | . Los puntos se aplicarán automáticamente según el catálogo. |
| /500 caràcters | /500 caracteres |
| Actualitzar conductes | Actualizar conductas |
| Anotació registrada: | Anotación registrada: |
| Carregant conductes... | Cargando conductas... |
| Data i hora de la conducta | Fecha y hora de la conducta |
| Error de connexió. | Error de conexión. |
| Escriu una observació breu, si cal... | Escribe una observación breve si es necesario... |
| Estàs registrant una conducta per a | Estás registrando una conducta para |
| Negatives | Negativas |
| No hi ha conductes actives disponibles. | No hay conductas activas disponibles. |
| No s’ha pogut confirmar el resultat de la petició. | No se ha podido confirmar el resultado de la petición. |
| Observacions (opcional) | Observaciones (opcional) |
| Per defecte, ara. Pots indicar una data i hora anteriors; la data del registre es conserva per separat. | Por defecto se utiliza el momento actual. Puedes indicar una fecha y hora anteriores. La fecha del registro se conserva por separado. |
| Positives | Positivas |
| Registrant... | Registrando... |
| Registre de Karma | Registro de karma |
| Revisa l’historial abans de reintentar-la; si repetixes exactament | Revisa el historial antes de reintentarla. Si repites exactamente |
| Selecciona una data i hora vàlides que no siguen futures. | Selecciona una fecha y una hora válidas que no sean futuras. |
| Tipus de conducta | Tipo de conducta |
| Totes | Todas |
| ca-ES | es-ES |
| la mateixa anotació, es reutilitzarà la clau de seguretat. | la misma anotación, se reutilizará la clave de seguridad. |
| punts | puntos |
| punts) | puntos) |
| punts). | puntos). |

## `frontend/src/components/TeacherStudentDetail.tsx`

| Original | Castellano |
|---|---|
| Accions | Acciones |
| Actualitzar fitxa | Actualizar ficha |
| Anteriors | Anteriores |
| Anul·lar | Anular |
| Anul·lar moviment | Anular movimiento |
| Anul·lat | Anulado |
| Anul·lat el | Anulado el |
| Carregant el resum... | Cargando el resumen... |
| Carregant l’historial... | Cargando el historial... |
| Data de la conducta | Fecha de la conducta |
| Data de la conducta: moment en què va ocórrer el fet. Data del registre: moment en què el professorat va guardar l’anotació. Poden ser diferents en els registres retroactius. | La fecha de la conducta indica cuándo ocurrió. La fecha del registro indica cuándo la guardó el profesorado. Pueden diferir en los registros retroactivos. |
| Data del registre | Fecha del registro |
| Data no disponible | Fecha no disponible |
| Estat | Estado |
| Fitxa de | Ficha de |
| Historial de moviments | Historial de movimientos |
| Motiu de l’anul·lació: | Motivo de la anulación: |
| Moviments | Movimientos |
| Nivell | Nivel |
| No hi ha moviments en aquesta pàgina. | No hay movimientos en esta página. |
| No informat | Sin informar |
| No s’ha pogut determinar el nivell. Revisa la configuració de nivells. | No se ha podido determinar el nivel. Revisa la configuración de niveles. |
| Opcions de la fitxa | Opciones de la ficha |
| Paginació de l’historial | Paginación del historial |
| Per pàgina | Por página |
| Privilegis del nivell: | Privilegios del nivel: |
| Punts | Puntos |
| Resum de Karma | Resumen de karma |
| Següents | Siguientes |
| S’ha produït un error de connexió. | Se ha producido un error de conexión. |
| Variació neta | Variación neta |
| Vàlid | Válido |
| anotacions vàlides · | anotaciones válidas · |
| anul·lades | anuladas |
| ca-ES | es-ES |
| Àlies: | Alias: |
| ← Tornar al grup | ← Volver al grupo |

## `tools/check_api_contracts.sh`

| Original | Castellano |
|---|---|
| OpenAPI/TypeScript han canviat. Afig els fitxers generats a la PR i repetix la comprovació. | OpenAPI y TypeScript han cambiado. Añade los archivos generados a la PR y repite la comprobación. |
| contractes OpenAPI i TypeScript sincronitzats amb el codi. | contratos OpenAPI y TypeScript sincronizados con el código. |

## `tools/import_itaca.py`

| Original | Castellano |
|---|---|
| coincidències) | coincidencias) |
| errors més | errores más |
| moviments nous. | movimientos nuevos. |
| ... i { | ... y { |
| : codi desconegut | : código desconocido |
| CONDUCTES SENSE CORRESPONDÈNCIA | CONDUCTAS SIN CORRESPONDENCIA |
| Cal un fitxer Excel .xlsx existent | Se necesita un archivo Excel .xlsx existente |
| Cal una única matrícula vigent assignada al professor (trobades: | Se requiere una única matrícula vigente asignada al profesor (encontradas: |
| Candidats nous: | Candidatos nuevos: |
| Codi \| Vegades \| Conducta ITACA => Cercada en Karma \| Coincidències | Código \| Veces \| Conducta ITACA => Buscada en Karma \| Coincidencias |
| Comportament buit | Conducta vacía |
| Conducta no unívoca o inexistent | Conducta ambigua o inexistente |
| El professor responsable ha de tindre rol TEACHER, estar actiu i no tindre canvi de contrasenya pendent | El profesor responsable debe tener el rol TEACHER, estar activo y haber completado el cambio de contraseña |
| Excel .xlsx exportat d’ITACA | Archivo Excel .xlsx exportado de ITACA |
| Hora numèrica incorrecta | Hora numérica incorrecta |
| ID d’usuari del professor responsable | ID de usuario del profesor responsable |
| IMPORTACIÓ BLOQUEJADA: cal resoldre els errors abans de --execute. | IMPORTACIÓN BLOQUEADA: resuelve los errores antes de ejecutar --execute. |
| IMPORTACIÓ COMPLETADA: | IMPORTACIÓN COMPLETADA: |
| Importació controlada de moviments ITACA a Karma FPGB. Executar des de backend: python -m scripts.import_itaca --help Només xlsx, amb blocs 'nia' i capçaleres Tipus/Data/Des de/Fins a/Comportament. | Importación controlada de movimientos de ITACA a Karma FPGB. Admite archivos XLSX con bloques «nia» y las cabeceras originales Tipus/Data/Des de/Fins a/Comportament. |
| Importador de moviments ITACA per a Karma FPGB | Importador de movimientos de ITACA para Karma FPGB |
| Incidència datada en el futur | Incidencia con fecha futura |
| Incidència duplicada dins del mateix fitxer | Incidencia duplicada en el mismo archivo |
| Incidències sense correspondència: | Incidencias sin correspondencia: |
| La BD indicada no existix | La base de datos indicada no existe |
| La franja horària no és vàlida | La franja horaria no es válida |
| Llegits: | Leídos: |
| NIA buit | NIA vacío |
| NIA inexistent | NIA inexistente |
| No hi ha NIA associat al bloc | El bloque no tiene un NIA asociado |
| No hi ha configuració del curs acadèmic | Falta la configuración del curso académico |
| Obligatori amb --execute: IMPORT-ITACA | Obligatorio con --execute: IMPORT-ITACA |
| PREVISUALITZACIÓ: no s’ha modificat la base de dades. | VISTA PREVIA: la base de datos se conserva intacta. |
| Per a executar cal --confirm IMPORT-ITACA | Para ejecutar la importación indica --confirm IMPORT-ITACA |
| Previsualització (predeterminat) | Vista previa (por defecto) |
| Puntuació incompatible | Puntuación incompatible |
| Registrar moviments | Registrar movimientos |
| conductes distintes: | conductas distintas: |
| ignorats F/FJ/RJ | omitidos F/FJ/RJ |
| ja importats: | ya importados: |
| tipus POSITIVE/NEGATIVE | tipo POSITIVE/NEGATIVE |
| \| errors: | \| errores: |
