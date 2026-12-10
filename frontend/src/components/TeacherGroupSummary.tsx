import { useEffect, useState } from 'react'

type Summary = {
  group_id: number
  active_students: number
  total_initial_karma: number
  total_current_karma: number
  average_current_karma: number | null
  minimum_current_karma: number | null
  maximum_current_karma: number | null
  positive_movements: number
  negative_movements: number
  cancelled_movements: number
  level_distribution?: { level_name: string; level_indicator: string; students: number }[]
  frequent_behaviors?: { behavior_name: string; points: number; occurrences: number }[]
  period_start?: string | null
  period_end?: string | null
}

/**
 * Indicadores de karma y distribución por niveles del grupo docente.
 * Vuelve a consultar al cambiar groupId, revision o el periodo. Las fechas acotan los
 * movimientos; los saldos y niveles describen la situación actual. Cancela la petición anterior
 * al cambiar la consulta.
 */
export default function TeacherGroupSummary({ groupId, revision }: { groupId: number; revision: number }) {
  const [summary, setSummary] = useState<Summary | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')

  useEffect(() => {
    const controller = new AbortController()
    setLoading(true)
    setSummary(null)
    setError(null)
    const query = new URLSearchParams()
    if (startDate) query.set('start_date', startDate)
    if (endDate) query.set('end_date', endDate)
    const suffix = query.size ? `?${query.toString()}` : ''
    void fetch(`/api/teacher/groups/${groupId}/summary${suffix}`, {
      credentials: 'same-origin', signal: controller.signal,
    }).then(async (response) => {
      if (!response.ok) throw new Error(`No se ha podido cargar el resumen (HTTP ${response.status}).`)
      return await response.json() as Summary
    }).then((value) => {
      if (!controller.signal.aborted) setSummary(value)
    }).catch((cause: unknown) => {
      if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : 'Error de conexión.')
    }).finally(() => {
      if (!controller.signal.aborted) setLoading(false)
    })
    return () => controller.abort()
  }, [groupId, revision, startDate, endDate])

  const fmt = new Intl.NumberFormat('es-ES', { maximumFractionDigits: 2 })
  const value = (n: number | null) => n === null ? '—' : fmt.format(n)
  return (
    <section className="students-card" aria-label="Resumen de karma del grupo">
      <h3>Resumen de karma del grupo</h3>
      <div className="catalog-filters">
        <label htmlFor={`group-summary-from-${groupId}`}>Desde</label>
        <input id={`group-summary-from-${groupId}`} type="date" value={startDate}
          onChange={(event) => setStartDate(event.target.value)} />
        <label htmlFor={`group-summary-to-${groupId}`}>Hasta</label>
        <input id={`group-summary-to-${groupId}`} type="date" value={endDate}
          onChange={(event) => setEndDate(event.target.value)} />
        <button type="button" className="button-secondary"
          onClick={() => { setStartDate(''); setEndDate('') }}
          disabled={!startDate && !endDate}>Todo el curso</button>
      </div>
      {loading && <p role="status">Cargando resumen...</p>}
      {error && <p role="alert" className="error-message">{error}</p>}
      {summary && (
        <>
          <p className="students-note">El karma y los niveles son actuales. Las anotaciones y las conductas más frecuentes corresponden al periodo seleccionado.</p>
          <dl className="group-summary-stats">
            <div><dt>Alumnos activos</dt><dd>{summary.active_students}</dd></div>
            <div><dt>Karma total inicial</dt><dd>{value(summary.total_initial_karma)}</dd></div>
            <div><dt>Karma total actual</dt><dd>{value(summary.total_current_karma)}</dd></div>
            <div><dt>Media actual</dt><dd>{value(summary.average_current_karma)}</dd></div>
            <div><dt>Mínimo / máximo</dt><dd>{value(summary.minimum_current_karma)} / {value(summary.maximum_current_karma)}</dd></div>
            <div><dt>Movimientos positivos</dt><dd>{summary.positive_movements}</dd></div>
            <div><dt>Movimientos negativos</dt><dd>{summary.negative_movements}</dd></div>
            <div><dt>Movimientos anulados</dt><dd>{summary.cancelled_movements}</dd></div>
          </dl>
          {summary.level_distribution && summary.level_distribution.length > 0 && <>
            <h4>Distribución del alumnado por niveles</h4>
            <dl className="group-summary-stats">
              {summary.level_distribution.map((level) => (
                <div key={level.level_name}>
                  <dt>{level.level_indicator} {level.level_name}</dt>
                  <dd>{level.students}</dd>
                </div>
              ))}
            </dl>
          </>}
          {summary.frequent_behaviors && <>
            <h4>Conductas más frecuentes (periodo seleccionado)</h4>
            {summary.frequent_behaviors.length ? (
              <div className="student-table-scroll">
                <table className="student-table">
                  <thead><tr><th scope="col">Conducta</th><th scope="col">Puntos</th><th scope="col">Anotaciones</th></tr></thead>
                  <tbody>{summary.frequent_behaviors.map((item) => (
                    <tr key={item.behavior_name + ':' + item.points}>
                      <td>{item.behavior_name}</td><td>{item.points > 0 ? '+' : ''}{item.points}</td>
                      <td>{item.occurrences}</td>
                    </tr>
                  ))}</tbody>
                </table>
              </div>
            ) : <p className="students-note">No hay anotaciones válidas en este periodo.</p>}
          </>}
          <p className="students-note">Los indicadores corresponden a matrículas activas. Los movimientos anulados no alteran el saldo.</p>
        </>
      )}
    </section>
  )
}
