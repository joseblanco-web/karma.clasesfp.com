# Acceso a la API de Karma FPGB

Las pantallas de React importan estas funciones para consultar datos o enviar cambios a FastAPI. Para localizar una operación, parte del módulo del portal correspondiente. Los archivos terminados en `Config.ts` describen rutas, acciones o campos que interpreta su módulo asociado.

## Inventario

| Archivo | Responsabilidad |
| --- | --- |
| [academicAnimals.ts](./academicAnimals.ts) | Catálogo local de animales sugeridos para el alias de matrícula. La API comprueba la unicidad del alias. |
| [admin.ts](./admin.ts) | Consultas paginadas de movimientos de karma, registros de auditoría y anulaciones para administración. |
| [adminAcademic.ts](./adminAcademic.ts) | Acceso a grupos, estudiantes, matrículas y asignaciones docentes. Normaliza los listados y prepara el estado esperado para las operaciones que lo admiten. |
| [adminAcademicConfig.ts](./adminAcademicConfig.ts) | Describe las rutas, operaciones y campos que utilizan los formularios de gestión académica. |
| [adminCatalog.ts](./adminCatalog.ts) | Consulta y modificación de conductas y niveles. El editor de intervalos envía el conjunto de cambios en una sola petición. |
| [adminCatalogConfig.ts](./adminCatalogConfig.ts) | Define las operaciones y los campos disponibles en los catálogos de conductas y niveles. |
| [adminSystem.ts](./adminSystem.ts) | Lectura y edición de ajustes del sistema y descarga de la copia de seguridad desde el navegador. |
| [adminSystemConfig.ts](./adminSystemConfig.ts) | Describe las rutas de ajustes y copia de seguridad, el método de actualización y los campos del formulario. |
| [adminUserActions.ts](./adminUserActions.ts) | Define las acciones administrativas sobre cuentas y construye la petición asociada a la acción seleccionada. |
| [adminUsers.ts](./adminUsers.ts) | Consulta del listado de cuentas de usuario para administración mediante el cliente tipado. |
| [auth.ts](./auth.ts) | Operaciones de sesión y cambio de contraseña. Los fallos de la API se comunican mediante ApiRequestError. |
| [client.ts](./client.ts) | Cliente HTTP compartido basado en openapi-fetch. Utiliza el origen de la página y envía las credenciales de sesión. |
| [groupRanking.ts](./groupRanking.ts) | Consulta de grupos y clasificaciones según el rol y el modo de proyección. Comprueba el formato de la respuesta antes de entregarla a la vista. |
| [studentAccountLink.ts](./studentAccountLink.ts) | Gestión administrativa del vínculo entre la ficha académica de un estudiante y su cuenta de acceso. |
| [studentAlias.ts](./studentAlias.ts) | Cambio del alias de la matrícula propia con comprobación del valor anterior. |
| [studentKarma.ts](./studentKarma.ts) | Consultas de karma del estudiante autenticado. Adapta el resumen y las distintas formas del historial para las vistas del portal. |
| [studentKarmaConfig.ts](./studentKarmaConfig.ts) | Rutas del resumen y del historial personal utilizadas por el portal del estudiante. |
| [teacher.ts](./teacher.ts) | Consultas del portal docente y operaciones de registro y anulación de movimientos de karma. |
| [schema.d.ts](./schema.d.ts) | Declaraciones TypeScript generadas desde OpenAPI. Contienen las rutas y los esquemas que consume el cliente tipado. |

## Contrato y mantenimiento

El cliente de `client.ts` obtiene los tipos de rutas, cuerpos y respuestas de `schema.d.ts`. Otros módulos realizan peticiones con `fetch` y validan o normalizan el JSON en el navegador. Al cambiar una ruta en FastAPI, revisa también los módulos que la construyen directamente y su configuración.

Para actualizar el contrato, ejecuta desde la raíz del proyecto con las dependencias instaladas:

```bash
(cd backend && .venv/bin/python -m app.scripts.export_openapi)
(cd frontend && npm run api:types)
```

## Edición desde una ficha

En las operaciones que envían `expected` y `changes`, conserva los valores recibidos al abrir la ficha. El primero representa el estado que vio el usuario y el segundo contiene su edición. El cambio de alias aplica el mismo principio mediante el alias anterior.
