# API de Karma FPGB

La API REST conecta la interfaz de aula con el backend FastAPI. Centraliza las sesiones, los permisos y las operaciones de karma. La versión 0.1.0 expone 72 operaciones en 59 rutas. Una misma ruta puede admitir varios métodos HTTP.

## Consulta en local

Con Uvicorn en el puerto 8000, [Swagger UI](http://127.0.0.1:8000/docs) permite consultar y ejecutar operaciones. [ReDoc](http://127.0.0.1:8000/redoc) presenta la referencia para lectura. Cada operación indica su método, parámetros, cuerpo y respuestas. El [esquema servido por FastAPI](http://127.0.0.1:8000/openapi.json) también está [versionado en el repositorio](../backend/openapi.json).

La interfaz React se abre en el puerto 5173. Vite reenvía las peticiones que empiezan por `/api` al puerto 8000. Se puede comprobar tanto el acceso directo como el recorrido desde el frontend con estas consultas de solo lectura.

```bash
curl -sS http://127.0.0.1:8000/api/health
curl -sS http://127.0.0.1:5173/api/health
```

En ambos casos se espera HTTP 200 y el siguiente cuerpo.

```json
{"status":"ok","service":"karma-fpgb-backend"}
```

## Áreas funcionales

| Área | Operaciones representativas | Finalidad |
|---|---|---|
| Sesión | `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/auth/logout` | Identificarse, consultar la cuenta actual y cerrar la sesión. |
| Administración | `GET /api/admin/users`, `GET /api/admin/audit-logs` | Gestionar usuarios, grupos, matrículas, asignaciones docentes, conductas y niveles. Consultar informes y auditoría. |
| Profesorado | `GET /api/teacher/groups`, `POST /api/teacher/karma-transactions` | Consultar los grupos asignados y registrar movimientos de karma. El historial de grupo también se puede exportar en CSV. |
| Alumnado | `GET /api/student/me/karma-summary`, `GET /api/student/me/karma-transactions` | Consultar el saldo y los movimientos de la propia cuenta. |
| Clasificaciones | `GET /api/rankings/my-group`, `GET /api/rankings/groups/{group_id}/projector` | El alumnado consulta su grupo. Profesorado y administración pueden acceder a la vista de proyección según su ámbito. |
| Credenciales de aula | `POST /api/groups/{group_id}/classroom-credentials` | Administración y profesorado solicitan credenciales para un grupo dentro de su ámbito. |

## Probar una sesión en Swagger UI

1. Abre Swagger UI y despliega `POST /api/auth/login`. Pulsa **Try it out**, introduce el correo y la contraseña de una cuenta de prueba en los campos JSON `email` y `password`, y pulsa **Execute**.
2. Ejecuta `GET /api/auth/me` en la misma pestaña. El navegador envía la cookie firmada `karma_session` que recibió al iniciar sesión. La respuesta identifica a la cuenta autenticada.
3. Si la cuenta requiere cambiar la contraseña, usa `POST /api/auth/change-password` con `current_password`, `new_password` y `confirm_password`. Después, prueba una consulta de su perfil, por ejemplo `GET /api/teacher/groups` con una cuenta docente.
4. Ejecuta `POST /api/auth/logout` y repite `GET /api/auth/me`. Tras cerrar la sesión, la consulta devuelve HTTP 401.

Las sesiones caducan tras 30 minutos de inactividad y tienen una duración máxima de ocho horas. Para ilustrar este flujo en la memoria, la consulta de salud permite mostrar una petición completa sin incluir datos personales.

## Interpretar errores

El cliente puede usar `error.code` para decidir cómo actuar y `error.message` para mostrar el motivo. El campo `detail` conserva el detalle de la respuesta. En un error de validación, `error.fields` identifica los campos afectados.

| HTTP | Interpretación |
|---|---|
| 401 | La petición requiere autenticación o las credenciales son incorrectas. |
| 403 | La operación está prohibida. El código de negocio puede indicar una acción requerida, como cambiar la contraseña. |
| 404 | El recurso solicitado no se ha encontrado. |
| 409 | La operación entra en conflicto con el estado actual del recurso. |
| 422 | Algún dato de la petición incumple el esquema de entrada. |
