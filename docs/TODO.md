# TODO — Karma FPGB

## Deuda técnica del frontend

### DT-001. Revisión de las advertencias de React

- **Prioridad:** alta.
- **Estado:** pendiente.
- **Fecha de detección:** 12/12/2026.
- **Commit de referencia:** `3975284`.
- **Rama propuesta:** `fix/frontend-react-warnings`.

El análisis estático mediante Oxlint ha detectado 17 advertencias y 0 errores en 46 archivos. La compilación del frontend ha finalizado correctamente.

#### Advertencias detectadas

| Regla | Cantidad |
|---|---:|
| `react(set-state-in-effect)` | 14 |
| `react(purity)` | 2 |
| `react-hooks(exhaustive-deps)` | 1 |
| **Total** | **17** |

#### Componentes afectados

| Fichero | Líneas | Advertencias |
|---|---|---:|
| `AdminCancellations.tsx` | 31 | 1 |
| `AdminSystem.tsx` | 44 | 1 |
| `GroupRanking.tsx` | 43, 56 | 2 |
| `TeacherKarmaForm.tsx` | 93 | 1 |
| `TeacherKarmaBulkForm.tsx` | 214 | 1 |
| `AdminReports.tsx` | 131 | 1 |
| `TeacherGroupSummary.tsx` | 35 | 1 |
| `AdminAcademic.tsx` | 86, 90, 113 | 3 |
| `StudentKarma.tsx` | 101, 118 | 2 |
| `AdminCatalogs.tsx` | 216, 220 | 2 |
| `AdminAcademicEditor.tsx` | 140, 162 | 2 |
| **Total: 11 componentes** | | **17** |

#### Actuaciones pendientes

- [ ] Reproducir y documentar las advertencias de Oxlint.
- [ ] Revisar las actualizaciones síncronas de estado dentro de `useEffect`.
- [ ] Analizar los posibles renderizados innecesarios o en cascada.
- [ ] Revisar las dependencias de `useMemo`.
- [ ] Revisar las llamadas a funciones no puras señaladas por el analizador.
- [ ] Comprobar la gestión de estados de carga, error y cancelación de solicitudes.
- [ ] Comprobar las optimizaciones del compilador de React.
- [ ] Realizar pruebas funcionales del perfil de administración.
- [ ] Realizar pruebas funcionales del perfil de profesorado.
- [ ] Realizar pruebas funcionales del perfil de alumnado.
- [ ] Ejecutar nuevamente `npm run lint`.
- [ ] Ejecutar nuevamente `npm run build`.
- [ ] Comparar los resultados de Lighthouse antes y después de las modificaciones.
- [ ] Documentar las correcciones realizadas.

#### Criterios de aceptación

- Cero advertencias y cero errores en el análisis estático, salvo excepciones técnicamente justificadas y documentadas.
- Compilación satisfactoria del frontend.
- Ausencia de regresiones funcionales.
- Conservación de las validaciones y reglas de negocio.
- No desactivar las reglas de análisis estático para ocultar las advertencias.
- Documentar cualquier mejora de rendimiento mediante mediciones reproducibles.