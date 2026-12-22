# Mantenimiento de grupos y asignaciones docentes

La interfaz administrativa ofrece la eliminación definitiva de los registros elegibles y conserva la desactivación reversible. La confirmación identifica el registro antes de borrarlo.

| Entidad | Cuándo se permite el borrado |
| --- | --- |
| Grupo | Carece de matrículas y asignaciones docentes, incluso inactivas. |
| Asignación docente | El docente nunca registró ni anuló movimientos de Karma en ese grupo. Las matrículas, incluidas las inactivas, no impiden borrar una asignación sin uso. |

Para proteger una asignación se cruza cada movimiento con el grupo de su matrícula. Se consideran el autor del registro y el autor de la anulación, sin filtrar el estado del movimiento o de la matrícula. La actividad de otros docentes en el mismo grupo y la actividad del mismo docente en otros grupos no bloquean la eliminación.

El listado administrativo expone la disponibilidad con can_delete. La API exige un administrador y valida el origen. Dentro de una transacción de escritura vuelve a comprobar la regla y registra el borrado como una actualización de auditoría con deleted: true. Devuelve HTTP 204 sin cuerpo cuando la operación termina. Un disparador de SQLite protege también el historial frente al borrado directo desde consola.

En el alta de grupos, el formulario propone el curso vigente de la configuración del sistema. El usuario puede cambiarlo al siguiente curso. El formato es AAAA-AAAA con años consecutivos, por ejemplo 2026-2027.

Las migraciones 71e8a9f3c524 y 91d2a6e5f703 actualizan los disparadores de grupos y asignaciones. Los casos de regresión se prueban con bases SQLite temporales en test_group_deletion.py y test_assignment_deletion.py.
