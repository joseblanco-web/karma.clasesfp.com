import { usePilotTranslation } from '../i18n'
import { useEffect, useMemo, useRef, useState } from 'react'
import {
  fetchStudentHistory, fetchStudentSummary, field, isRow, num, str,
} from '../api/studentKarma'
import type { DataRow, HistoryPage } from '../api/studentKarma'
import { studentKarmaConfig } from '../api/studentKarmaConfig'
import StudentAliasDialog from './StudentAliasDialog'
import './StudentKarma.css'

type Props = { compact?: boolean }

function embedded(data: DataRow | null, name: string): DataRow | null {
  const value = data?.[name]
  return isRow(value) ? value : null
}
function getString(data: DataRow | null, ...names: string[]): string | null {
  return str(field(data, ...names))
}
function getNumber(data: DataRow | null, ...names: string[]): number | null {
  return num(field(data, ...names))
}
function positiveOrNegative(value: number): string {
  return value > 0 ? `+${value}` : String(value)
}
function movementDate(row: DataRow, fieldName: 'occurred_at' | 'created_at', language: string): string {
  const value = getString(row, fieldName)
  if (!value) return 'Fecha no disponible'
  const normalized = new Date(value)
  return Number.isNaN(normalized.getTime()) ? value : normalized.toLocaleString(language, { dateStyle: 'short', timeStyle: 'short' })
}
function behavior(row: DataRow): string {
  return getString(row, 'behavior_name_applied', 'behavior_name', 'name', 'behavior') ?? 'Conducta no especificada'
}
function cancelled(row: DataRow): boolean {
  return row.is_cancelled === true || row.cancelled === true || row.status === 'CANCELLED'
}
/**
 * Gráfica interna de evolución del saldo personal.
 * Reconstruye la serie desde start por orden de fecha, sin aplicar los puntos de movimientos
 * anulados. Solo dibuja la gráfica si el historial está completo, los puntos son válidos y el
 * último saldo coincide con end.
 */
function HistoryGraph({ history, start, end }: { history: HistoryPage; start: number | null; end: number | null }) {
  const { t } = usePilotTranslation()
  const points = useMemo(() => {
    if (start === null || end === null || history.paginated) return null
    const ordered = [...history.items].sort((a, b) => {
      const one = getString(a, 'occurred_at', 'created_at') ?? ''
      const two = getString(b, 'occurred_at', 'created_at') ?? ''
      return one.localeCompare(two)
    })
    if (ordered.some((item) => getNumber(item, 'points_applied', 'points') === null)) return null
    let balance = start
    const result = [start]
    for (const item of ordered) {
      if (!cancelled(item)) balance += getNumber(item, 'points_applied', 'points') ?? 0
      result.push(balance)
    }
    // Si los saldos no cuadran, ocultamos la gráfica porque podría ser incorrecta.
    return balance === end ? result : null
  }, [history, start, end])
  if (!points || points.length < 2) return <p className="student-muted">{t('roleWorkspace.graph_unavailable')}</p>
  const low = Math.min(...points)
  const high = Math.max(...points)
  const span = Math.max(1, high - low)
  const coords = points.map((point, index) => {
    const x = 12 + (index * 576) / (points.length - 1)
    const y = 118 - ((point - low) * 100) / span
    return `${x},${y}`
  }).join(' ')
  return (
    <div className="student-evolution">
      <svg viewBox="0 0 600 140" role="img" aria-label={t('roleWorkspace.graph_label', { start: points[0], end: points[points.length - 1] })}>
        <line x1="12" y1="118" x2="588" y2="118" stroke="currentColor" opacity="0.2" />
        <polyline points={coords} fill="none" stroke="currentColor" strokeWidth="3" strokeLinejoin="round" strokeLinecap="round" />
      </svg>
      <p>{t('roleWorkspace.graph_summary', { start: points[0], end: points[points.length - 1] })}</p>
    </div>
  )
}

/**
 * Panel personal con saldo, nivel, alias y evolución del karma.
 * compact muestra el resumen de inicio y evita la consulta del historial. La vista completa carga
 * los movimientos por páginas. El editor de alias devuelve el nuevo valor al panel.
 */
export default function StudentKarma({ compact = false }: Props) {
  const { t, label, i18n } = usePilotTranslation()
  const [summary, setSummary] = useState<DataRow | null>(null)
  const [history, setHistory] = useState<HistoryPage | null>(null)
  const [loading, setLoading] = useState(true)
  const [historyLoading, setHistoryLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [historyError, setHistoryError] = useState<string | null>(null)
  const [historyOffset, setHistoryOffset] = useState(0)
  const [revision, setRevision] = useState(0)
  const [aliasEditorOpen, setAliasEditorOpen] = useState(false)
  const [aliasNotice, setAliasNotice] = useState<string | null>(null)
  const aliasButtonRef = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    let live = true
    setLoading(true)
    setError(null)
    setSummary(null)
    if (!studentKarmaConfig.summaryPath) {
      setLoading(false)
      return () => { live = false }
    }
    void fetchStudentSummary().then((data) => {
      if (live) setSummary(data)
    }).catch((cause: unknown) => {
      if (live) setError(cause instanceof Error ? cause.message : t('roleWorkspace.no_se_puede_recuperar_tu_karma_en_este_momento'))
    }).finally(() => { if (live) setLoading(false) })
    return () => { live = false }
  }, [revision])

  useEffect(() => {
    let live = true
    setHistory(null)
    setHistoryError(null)
    setHistoryLoading(false)
    if (compact || !studentKarmaConfig.historyPath) return () => { live = false }
    setHistoryLoading(true)
    void fetchStudentHistory(historyOffset).then((data) => {
      if (live) setHistory(data)
    }).catch((cause: unknown) => {
      if (live) setHistoryError(cause instanceof Error ? cause.message : t('roleWorkspace.no_se_puede_recuperar_el_historial'))
    }).finally(() => { if (live) setHistoryLoading(false) })
    return () => { live = false }
  }, [compact, revision, historyOffset])

  const enrollment = embedded(summary, 'enrollment')
  const level = embedded(summary, 'level') ?? embedded(summary, 'karma_level')
  const nextLevel = embedded(summary, 'next_level')
  const alias = getString(summary, 'alias') ?? getString(enrollment, 'alias')
  const balance = getNumber(summary, 'current_karma', 'karma_points', 'balance', 'total_points')
  const initial = getNumber(summary, 'initial_karma') ?? getNumber(enrollment, 'initial_karma')
  const levelName = getString(level, 'name') ?? getString(summary, 'level_name', 'karma_level_name')
  const indicator = getString(level, 'visual_indicator') ?? getString(summary, 'level_indicator')
  const privileges = getString(level, 'privileges') ?? getString(summary, 'privileges')
  const threshold = getNumber(nextLevel, 'min_points') ?? getNumber(summary, 'next_level_min_points')
  const lower = getNumber(level, 'min_points')
  const progress = balance !== null && threshold !== null && threshold > (lower ?? Number.NEGATIVE_INFINITY) && balance < threshold
    ? Math.max(0, Math.min(100, Math.round(100 * (balance - (lower ?? 0)) / (threshold - (lower ?? 0)))))
    : null
  const shown = history?.items ?? []
  const validPositive = shown.filter((row) => !cancelled(row) && (getNumber(row, 'points_applied', 'points') ?? 0) > 0).length
  const validNegative = shown.filter((row) => !cancelled(row) && (getNumber(row, 'points_applied', 'points') ?? 0) < 0).length

  return (
    <section className="student-karma" aria-label={t('my_karma')}>
      <div className="student-heading">
        <div><h2>{t('my_karma')}</h2><p>{t('roleWorkspace.consulta_tus_puntos_tu_nivel_y_las_conductas_registradas')}</p></div>
        <button type="button" className="button-secondary" disabled={loading || historyLoading}
          onClick={() => { setRevision((number) => number + 1); setHistoryOffset(0) }}>{t('rankingView.refresh')}</button>
      </div>
      {!studentKarmaConfig.summaryPath && (
        <p role="status" className="student-notice">
          {t('roleWorkspace.la_api_aun_no_ofrece_la_consulta_del_karma_personal')}
        </p>
      )}
      {aliasNotice && <p role="status" className="student-notice">{aliasNotice}</p>}
      {loading && <p role="status">{t('roleWorkspace.cargando_tus_datos')}</p>}
      {error && <p role="alert" className="error-message">{label(error)}</p>}
      {summary && !loading && <>
        {compact ? (
          <div className="student-game-home">
            <section className="student-game-hero" aria-label={t('roleWorkspace.tu_progreso_de_karma')}>
              <div className="student-game-hero-top">
                <div>
                  <p className="student-game-kicker">{t('roleWorkspace.tu_perfil')}</p>
                  <h3>{alias ?? t('roleWorkspace.mi_perfil')}</h3>
                  <p className="student-game-level">{indicator && <span aria-hidden="true">{indicator} </span>}{levelName ?? t('roleWorkspace.nivel_no_disponible')}</p>
                </div>
                <div className="student-game-points">
                  <span>{t('roleWorkspace.karma_actual')}</span>
                  <strong>{balance === null ? '—' : balance}</strong>
                  <small>{t('roleWorkspace.puntos')}</small>
                </div>
              </div>
              {progress !== null && balance !== null && threshold !== null ? (
                <div className="student-game-progress">
                  <div className="student-game-progress-heading">
                    <strong>{t('roleWorkspace.proximo_objetivo')}</strong>
                    <span>{Math.max(0, threshold - balance)} {" "}{t('roleWorkspace.puntos_para_llegar_a_los')}{" "} {threshold}</span>
                  </div>
                  <progress max="100" value={progress} aria-label={t('roleWorkspace.progreso_hacia_el_siguiente_nivel')}>{progress}%</progress>
                  <p>{t('roleWorkspace.sigue_sumando_conductas_positivas_cada_punto_cuenta')}</p>
                </div>
              ) : (
                <p className="student-game-message">{t('roleWorkspace.consulta_tu_nivel_y_sigue_progresando')}</p>
              )}
            </section>
            <div className="student-game-cards">
              <section className="student-game-card">
                <span aria-hidden="true" className="student-game-icon">🏅</span>
                <div><h3>{t('roleWorkspace.mi_nivel')}</h3>
                  <p>{indicator && <span aria-hidden="true">{indicator} </span>}{levelName ?? t('metrics.unavailable')}</p>
                  {privileges && <small>{privileges}</small>}
                </div>
              </section>
              <section className="student-game-card">
                <span aria-hidden="true" className="student-game-icon">🪪</span>
                <div><h3>{t('roleWorkspace.mi_alias')}</h3><p>{alias ?? t('metrics.unavailable')}</p>
                  <small>{t('roleWorkspace.tu_identidad_en_la_clasificacion')}</small>
                  {alias && <button ref={aliasButtonRef} type="button" className="button-secondary"
                    onClick={() => { setAliasNotice(null); setAliasEditorOpen(true) }}>{t('roleWorkspace.cambiar_alias')}</button>}
                </div>
              </section>
            </div>
          </div>
        ) : (
          <>
          <div className="student-tiles">
            <div className="student-tile student-main-score"><span>{t('roleWorkspace.karma_actual')}</span>
              <strong>{balance === null ? t('metrics.unavailable') : balance}</strong><small>{balance === null ? '' : t('roleWorkspace.puntos')}</small>
            </div>
            <div className="student-tile"><span>{t('roleWorkspace.mi_alias')}</span><strong>{alias ?? t('metrics.unavailable')}</strong><small>{t('roleWorkspace.nombre_utilizado_en_la_clasificacion')}</small>
              {alias && <button ref={aliasButtonRef} type="button" className="button-secondary" onClick={() => { setAliasNotice(null); setAliasEditorOpen(true) }}>{t('roleWorkspace.cambiar_alias')}</button>}
            </div>
            <div className="student-tile"><span>{t('roleWorkspace.mi_nivel')}</span><strong>{indicator && <span aria-hidden="true">{indicator} </span>}{levelName ?? t('metrics.unavailable')}</strong></div>
          </div>
          {!compact && privileges && <section className="student-panel"><h3>{t('roleWorkspace.privilegios_de_mi_nivel')}</h3><p>{privileges}</p></section>}
          {!compact && progress !== null && balance !== null && threshold !== null &&
            <section className="student-panel"><h3>{t('roleWorkspace.hacia_el_siguiente_nivel')}</h3>
              <p>{t('roleWorkspace.te_faltan')}{" "} <strong>{threshold - balance}</strong> {" "}{t('roleWorkspace.puntos_para_llegar_a_los')}{" "} {threshold}{t('roleWorkspace.text')}</p>
              <progress max="100" value={progress}>{progress}%</progress>
            </section>}
          </>
        )}
        {!compact && <>
          <section className="student-panel">
            <div className="student-history-heading"><div><h3>{t('roleWorkspace.registro_de_acciones')}</h3><p className="student-muted">{t('roleWorkspace.revisa_las_conductas_que_han_influido_en_tu_karma')}</p></div></div>
            {!studentKarmaConfig.historyPath && <p className="student-muted">{t('roleWorkspace.el_servidor_aun_no_ofrece_una_consulta_de_historial_personal')}</p>}
            {historyLoading && <p role="status">{t('roleWorkspace.cargando_movimientos')}</p>}
            {historyError && <p role="alert" className="error-message">{label(historyError)}</p>}
            {history && <>
              {history.items.length > 0 && <div className="student-history-stats" aria-label={t('roleWorkspace.resumen_de_la_pagina_de_historial')}>
                <span className="student-history-positive">✦ {validPositive} {" "}{t('roleWorkspace.positivas')}</span>
                <span className="student-history-negative">● {validNegative} {" "}{t('roleWorkspace.negativas')}</span>
                <span>{shown.length} {" "}{t('roleWorkspace.anotaciones_en_esta_pagina')}</span>
              </div>}
              {history.items.length === 0 ? <p>{t('roleWorkspace.todavia_no_tienes_conductas_registradas')}</p> : <>
                <div className="student-table-wrap"><table><thead><tr><th>{t('roleWorkspace.fecha_de_la_conducta')}</th><th>{t('catalog.behavior')}</th><th>{t('catalog.points')}</th><th>{t('catalog.status')}</th></tr></thead>
                  <tbody>{shown.map((row, index) => {
                    const points = getNumber(row, 'points_applied', 'points')
                    const isCancelled = cancelled(row)
                    const key = getNumber(row, 'id') ?? index
                    return <tr key={key} className={isCancelled ? 'student-cancelled' : points !== null && points > 0 ? 'student-row-positive' : points !== null && points < 0 ? 'student-row-negative' : undefined}>
                      <td>{movementDate(row, 'occurred_at', i18n.language)}</td><td><span className="student-behavior-symbol" aria-hidden="true">{isCancelled ? '○' : points !== null && points > 0 ? '✦' : points !== null && points < 0 ? '●' : '•'}</span>{behavior(row)}</td>
                      <td className="student-number"><span className={isCancelled ? 'student-point-cancelled' : points !== null && points > 0 ? 'student-point-positive' : points !== null && points < 0 ? 'student-point-negative' : ''}>{points === null ? '—' : positiveOrNegative(points)}</span></td>
                      <td>{isCancelled ? t('roleWorkspace.anulada') : t('roleWorkspace.vigente')}</td>
                    </tr>
                  })}</tbody></table></div>
                {history.total !== null && history.total > 0 && <nav className="history-pagination" aria-label={t('roleWorkspace.paginacion_del_historial_personal')}>
                  <span>{t('roleWorkspace.movimientos')}{" "} {history.offset + 1}–{Math.min(history.offset + history.items.length, history.total)} de {history.total}</span>
                  <div>
                    <button type="button" className="button-secondary" disabled={historyOffset === 0 || historyLoading}
                      onClick={() => setHistoryOffset((value) => Math.max(0, value - 25))}>{t('roleWorkspace.anteriores')}</button>
                    <button type="button" className="button-secondary" disabled={historyOffset + history.items.length >= history.total || historyLoading}
                      onClick={() => setHistoryOffset((value) => value + 25)}>{t('roleWorkspace.siguientes')}</button>
                  </div>
                </nav>}
              </>}
              {history.paginated && <p className="student-muted">{t('roleWorkspace.se_muestra_una_pagina_del_historial')}{history.total !== null ? ` (total: ${history.total})` : ''}{t('roleWorkspace.la_consulta_esta_paginada')}</p>}
            </>}
          </section>
          {history && history.items.length > 0 && <section className="student-panel"><h3>{t('roleWorkspace.evolucion_de_mi_karma')}</h3>
            <HistoryGraph history={history} start={initial} end={balance} />
          </section>}
        </>}
        {compact && <p className="student-game-hint">{t('roleWorkspace.para_consultar_tus_conductas_y_la_evolucion_de_los_puntos_entra_en_mi_karma')}</p>}
      </>}
      {aliasEditorOpen && alias && <StudentAliasDialog currentAlias={alias}
        onClose={() => { setAliasEditorOpen(false); aliasButtonRef.current?.focus() }}
        onSaved={(newAlias) => {
          setAliasEditorOpen(false)
          setAliasNotice(t('roleWorkspace.alias_updated', { alias: newAlias }))
          setRevision((value) => value + 1)
          requestAnimationFrame(() => aliasButtonRef.current?.focus())
        }} />}
    </section>
  )
}
