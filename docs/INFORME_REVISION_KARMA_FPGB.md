# Informe de revisión de Karma FPGB

**Base de la revisión.** Rama `develop`, commit `51ad8a6`, contrastado con `TFG_JOSE_BLANCO-pec2-v4.pdf`. Las páginas citadas corresponden a la numeración impresa de la memoria. La revisión se centra en persistencia, registro docente, interfaz, contrato HTTP y evidencias de aceptación. Es una revisión por muestras.

## Valoración

El flujo docente es el mejor hilo conductor para defender el proyecto. El anexo IV explica qué hace un profesor desde que selecciona un alumno hasta que confirma la conducta (CU05, p. 57). El repositorio permite seguir ese recorrido desde la interfaz hasta las pruebas de registro. También resuelve un problema de aula que merece más protagonismo en la memoria: si se registra una conducta para varios alumnos y una operación falla, importa saber cuáles se han guardado y qué se puede reintentar sin duplicar movimientos.

La principal debilidad es el salto entre las decisiones de diseño y la evidencia de que se cumplen en el despliegue. La PEC2, como documento de análisis, formula objetivos verificables. En la memoria final convendría acompañar cada afirmación importante de una prueba repetible y del resultado obtenido.

## Hallazgos y acciones propuestas

| Prioridad | Hallazgo y evidencia | Acción y criterio de cierre |
| --- | --- | --- |
| Alta | **WAL depende de cómo se inicializó la base.** La figura 8 (p. 31) presenta SQLite en modo WAL. El motor configura claves foráneas y espera ante bloqueos, pero no activa ni comprueba el modo de diario. Una prueba de copia sí activa WAL expresamente en su propia base. El valor real de una instalación existente queda por comprobar. [Motor](../backend/app/db/session.py) · [Prueba de copia](../backend/tests/test_backup_database.py) | Crear una instalación limpia, consultar `PRAGMA journal_mode` y repetir tras reiniciar. Si WAL es un requisito de despliegue, fijar dónde se activa y añadir una comprobación de aceptación. |
| Alta | **El objetivo de un segundo necesita una medición de aula.** RNF10 (p. 14) exige completar las consultas de listas y el registro en menos de un segundo con el grupo conectado. Los reintentos y las escrituras correctas son propiedades distintas de la latencia. [Pruebas de registro múltiple](../backend/tests/test_teacher_multiple_karma.py) | Documentar equipo, tamaño del grupo, volumen de historial y mezcla de lecturas y escrituras. Medir ambas operaciones por separado, con máximo, percentil 95, errores y número de solicitudes que superan el umbral. |
| Alta | **La mejora de las fichas merece una prueba con docentes.** El diálogo compartido conserva la lista abierta y controla Escape durante el guardado. RNF07 pide contar interacciones y medir tiempos, incluida la observación opcional. RNF09 concreta el uso desde tableta hasta proyector (p. 14). [Diálogo compartido](../frontend/src/components/AppDialog.tsx) · [Formulario docente](../frontend/src/components/TeacherKarmaForm.tsx) | Observar el recorrido de CU05 desde la lista, con y sin observación. Registrar acciones, tiempo y errores. Comprobar a 768 px y en proyección a 1080p el foco al cerrar, la navegación con teclado y la legibilidad. |
| Media | **La portabilidad del motor está sobreestimada.** RNF12 (p. 14) plantea pasar a PostgreSQL cambiando la URL. La aplicación construye una ruta SQLite fija y configura opciones de conexión y sentencias PRAGMA específicas. [Configuración del motor](../backend/app/db/session.py) | Describir SQLite como motor validado. Si se mantiene el criterio original, configurar el motor por entorno y demostrar en el segundo motor la migración, el registro y la anulación. |
| Media | **El contrato HTTP tiene dos vías de mantenimiento.** El módulo docente consume el cliente tipado sobre OpenAPI. La gestión académica construye peticiones desde su configuración y normaliza las respuestas. Regenerar tipos solo cubre la primera vía. Además, RNF11 (p. 14) habla de comunicación exclusivamente JSON y la copia administrativa es una descarga binaria. [Cliente](../frontend/src/api/client.ts) · [Gestión académica](../frontend/src/api/adminAcademic.ts) · [Descarga](../frontend/src/api/adminSystem.ts) | Explicitar la excepción de las descargas en el diagrama de interfaces. Añadir una comprobación que detecte si una ruta o método configurado deja de existir en OpenAPI. |
| Media | **La recuperación necesita evidencia operativa además de la prueba de copia.** CU22 cubre la exportación administrativa. El repositorio añade procedimientos de restauración por consola. Una prueba con base temporal da evidencia de integridad y auditoría, pero el tiempo de recuperación de un centro sigue abierto. [Prueba CU22](../backend/tests/test_database_backup_cu22.py) · [Procedimientos](../backend/app/scripts/README.md) | Ensayar una restauración en una instalación aislada y registrar duración, versión, migración aplicada y comprobación de un saldo e historial conocidos. |
| Editorial | **Algunas referencias dificultan seguir el documento.** En la p. 57 el epígrafe «7.4. Anexo IV» va seguido de «2.4.1 CU05». En el inventario de pantallas se lee «Panell d’aula del professor» (p. 47) y en CU05, «Panel de aula del profesor». Los inventarios del repositorio incluyen recuentos de docstrings que describen el trabajo de edición. [Inventario de pruebas](../backend/tests/README.md) | Revisar la numeración automática y unificar los nombres de pantalla por identificador WF. En la documentación técnica, sustituir recuentos de comentarios por enlaces al comportamiento y a la prueba que lo verifica. |

## Evidencia reproducida

Desde `backend/` se ejecutó:

```bash
.venv/bin/python -m pytest -q tests/test_teacher_multiple_karma.py tests/test_database_backup_cu22.py tests/test_retroactive_karma_cu05.py
```

Resultado: **8 pruebas superadas**. Los escenarios incluyen independencia entre matrículas, reintentos, rechazo de la reutilización de una clave para otro estudiante, registro retroactivo y copia con auditoría. El entorno emitió un aviso de obsolescencia de Starlette sobre la integración de TestClient con httpx. Quedaron fuera de esta ejecución la suite completa, las sesiones con usuarios, la carga concurrente y la restauración de un despliegue.

## Qué incorporaría a la memoria final

1. **Un recorrido completo de CU05.** Usar datos ficticios y mostrar la selección del alumno, la conducta, el registro confirmado y el saldo resultante. Añadir qué ocurre si se repite el envío. El lector podrá relacionar una necesidad docente con una decisión técnica observable.
2. **Una matriz breve de validación.** Por requisito prioritario, indicar escenario, entorno, resultado, evidencia y limitación. Empezar por RNF07, RNF10 y RNF12, donde una descripción de arquitectura deja más preguntas abiertas.
3. **Un apartado de resultados y límites.** Separar lo observado en pruebas automatizadas, lo validado en un navegador y lo medido en el centro. Si aún no hay pilotaje con docentes o alumnado, presentar la utilidad pedagógica como objetivo pendiente de evaluación.
