import { usePilotTranslation } from '../i18n'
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
  const { t, label, i18n } = usePilotTranslation()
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
      if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : t('roleWorkspace.error_de_conexion'))
    }).finally(() => {
      if (!controller.signal.aborted) setLoading(false)
    })
    return () => controller.abort()
  }, [groupId, revision, startDate, endDate])

  const fmt = new Intl.NumberFormat(i18n.language, { maximumFractionDigits: 2 })
  const value = (n: number | null) => n === null ? '—' : fmt.format(n)
  return (
    <section className="students-card" aria-label={t('roleWorkspace.resumen_de_karma_del_grupo')}>
      <h3>{t('roleWorkspace.resumen_de_karma_del_grupo')}</h3>
      <div className="catalog-filters">
        <label htmlFor={`group-summary-from-${groupId}`}>{t('roleWorkspace.desde')}</label>
        <input id={`group-summary-from-${groupId}`} type="date" value={startDate}
          onChange={(event) => setStartDate(event.target.value)} />
        <label htmlFor={`group-summary-to-${groupId}`}>{t('roleWorkspace.hasta_2')}</label>
        <input id={`group-summary-to-${groupId}`} type="date" value={endDate}
          onChange={(event) => setEndDate(event.target.value)} />
        <button type="button" className="button-secondary"
          onClick={() => { setStartDate(''); setEndDate('') }}
          disabled={!startDate && !endDate}>{t('roleWorkspace.todo_el_curso')}</button>
      </div>
      {loading && <p role="status">{t('roleWorkspace.cargando_resumen')}</p>}
      {error && <p role="alert" className="error-message">{label(error)}</p>}
      {summary && (
        <>
          <p className="students-note">{t('roleWorkspace.el_karma_y_los_niveles_son_actuales_las_anotaciones_y_las_conductas_mas_frecuentes_corresponden_al_periodo_seleccionado')}</p>
          <dl className="group-summary-stats">
            <div><dt>{t('roleWorkspace.alumnos_activos')}</dt><dd>{summary.active_students}</dd></div>
            <div><dt>{t('roleWorkspace.karma_total_inicial')}</dt><dd>{value(summary.total_initial_karma)}</dd></div>
            <div><dt>{t('roleWorkspace.karma_total_actual')}</dt><dd>{value(summary.total_current_karma)}</dd></div>
            <div><dt>{t('roleWorkspace.media_actual')}</dt><dd>{value(summary.average_current_karma)}</dd></div>
            <div><dt>{t('roleWorkspace.minimo_maximo')}</dt><dd>{value(summary.minimum_current_karma)} / {value(summary.maximum_current_karma)}</dd></div>
            <div><dt>{t('roleWorkspace.movimientos_positivos')}</dt><dd>{summary.positive_movements}</dd></div>
            <div><dt>{t('roleWorkspace.movimientos_negativos')}</dt><dd>{summary.negative_movements}</dd></div>
            <div><dt>{t('roleWorkspace.movimientos_anulados')}</dt><dd>{summary.cancelled_movements}</dd></div>
          </dl>
          {summary.level_distribution && summary.level_distribution.length > 0 && <>
            <h4>{t('roleWorkspace.distribucion_del_alumnado_por_niveles')}</h4>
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
            <h4>{t('roleWorkspace.conductas_mas_frecuentes_periodo_seleccionado')}</h4>
            {summary.frequent_behaviors.length ? (
              <div className="student-table-scroll">
                <table className="student-table">
                  <thead><tr><th scope="col">{t('catalog.behavior')}</th><th scope="col">{t('catalog.points')}</th><th scope="col">{t('movements')}</th></tr></thead>
                  <tbody>{summary.frequent_behaviors.map((item) => (
                    <tr key={item.behavior_name + ':' + item.points}>
                      <td>{item.behavior_name}</td><td>{item.points > 0 ? '+' : ''}{item.points}</td>
                      <td>{item.occurrences}</td>
                    </tr>
                  ))}</tbody>
                </table>
              </div>
            ) : <p className="students-note">{t('roleWorkspace.no_hay_anotaciones_validas_en_este_periodo')}</p>}
          </>}
          <p className="students-note">{t('roleWorkspace.los_indicadores_corresponden_a_matriculas_activas_los_movimientos_anulados_no_alteran_el_saldo')}</p>
        </>
      )}
    </section>
  )
}
