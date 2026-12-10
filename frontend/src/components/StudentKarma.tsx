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
function movementDate(row: DataRow, fieldName: 'occurred_at' | 'created_at'): string {
  const value = getString(row, fieldName)
  if (!value) return 'Fecha no disponible'
  const normalized = new Date(value)
  return Number.isNaN(normalized.getTime()) ? value : normalized.toLocaleString('es-ES', { dateStyle: 'short', timeStyle: 'short' })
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
  if (!points || points.length < 2) return <p className="student-muted">La evolución completa no está disponible con los datos recibidos.</p>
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
      <svg viewBox="0 0 600 140" role="img" aria-label={`Evolución del karma: de ${points[0]} a ${points[points.length - 1]} puntos`}>
        <line x1="12" y1="118" x2="588" y2="118" stroke="currentColor" opacity="0.2" />
        <polyline points={coords} fill="none" stroke="currentColor" strokeWidth="3" strokeLinejoin="round" strokeLinecap="round" />
      </svg>
      <p>Desde <strong>{points[0]}</strong> hasta <strong>{points[points.length - 1]}</strong> puntos, excluidas las anotaciones anuladas.</p>
    </div>
  )
}

/**
 * Panel personal con saldo, nivel, alias y evolución del karma.
 * compact muestra el resumen de inicio y evita la consulta del historial. La vista completa carga
 * los movimientos por páginas. El editor de alias devuelve el nuevo valor al panel.
 */
export default function StudentKarma({ compact = false }: Props) {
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
      if (live) setError(cause instanceof Error ? cause.message : 'No se puede recuperar tu karma en este momento.')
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
      if (live) setHistoryError(cause instanceof Error ? cause.message : 'No se puede recuperar el historial.')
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
    <section className="student-karma" aria-label="Mi karma">
      <div className="student-heading">
        <div><h2>Mi karma</h2><p>Consulta tus puntos, tu nivel y las conductas registradas.</p></div>
        <button type="button" className="button-secondary" disabled={loading || historyLoading}
          onClick={() => { setRevision((number) => number + 1); setHistoryOffset(0) }}>Actualizar</button>
      </div>
      {!studentKarmaConfig.summaryPath && (
        <p role="status" className="student-notice">
          La API aún no ofrece la consulta del karma personal.
        </p>
      )}
      {aliasNotice && <p role="status" className="student-notice">{aliasNotice}</p>}
      {loading && <p role="status">Cargando tus datos...</p>}
      {error && <p role="alert" className="error-message">{error}</p>}
      {summary && !loading && <>
        {compact ? (
          <div className="student-game-home">
            <section className="student-game-hero" aria-label="Tu progreso de karma">
              <div className="student-game-hero-top">
                <div>
                  <p className="student-game-kicker">TU PERFIL</p>
                  <h3>{alias ?? 'Mi perfil'}</h3>
                  <p className="student-game-level">{indicator && <span aria-hidden="true">{indicator} </span>}{levelName ?? 'Nivel no disponible'}</p>
                </div>
                <div className="student-game-points">
                  <span>Karma actual</span>
                  <strong>{balance === null ? '—' : balance}</strong>
                  <small>puntos</small>
                </div>
              </div>
              {progress !== null && balance !== null && threshold !== null ? (
                <div className="student-game-progress">
                  <div className="student-game-progress-heading">
                    <strong>Próximo objetivo</strong>
                    <span>{Math.max(0, threshold - balance)} puntos para llegar a los {threshold}</span>
                  </div>
                  <progress max="100" value={progress} aria-label="Progreso hacia el siguiente nivel">{progress}%</progress>
                  <p>Sigue sumando conductas positivas. Cada punto cuenta.</p>
                </div>
              ) : (
                <p className="student-game-message">Consulta tu nivel y sigue progresando.</p>
              )}
            </section>
            <div className="student-game-cards">
              <section className="student-game-card">
                <span aria-hidden="true" className="student-game-icon">🏅</span>
                <div><h3>Mi nivel</h3>
                  <p>{indicator && <span aria-hidden="true">{indicator} </span>}{levelName ?? 'No disponible'}</p>
                  {privileges && <small>{privileges}</small>}
                </div>
              </section>
              <section className="student-game-card">
                <span aria-hidden="true" className="student-game-icon">🪪</span>
                <div><h3>Mi alias</h3><p>{alias ?? 'No disponible'}</p>
                  <small>Tu identidad en la clasificación</small>
                  {alias && <button ref={aliasButtonRef} type="button" className="button-secondary"
                    onClick={() => { setAliasNotice(null); setAliasEditorOpen(true) }}>Cambiar alias</button>}
                </div>
              </section>
            </div>
          </div>
        ) : (
          <>
          <div className="student-tiles">
            <div className="student-tile student-main-score"><span>Karma actual</span>
              <strong>{balance === null ? 'No disponible' : balance}</strong><small>{balance === null ? '' : 'puntos'}</small>
            </div>
            <div className="student-tile"><span>Mi alias</span><strong>{alias ?? 'No disponible'}</strong><small>Nombre utilizado en la clasificación</small>
              {alias && <button ref={aliasButtonRef} type="button" className="button-secondary" onClick={() => { setAliasNotice(null); setAliasEditorOpen(true) }}>Cambiar alias</button>}
            </div>
            <div className="student-tile"><span>Mi nivel</span><strong>{indicator && <span aria-hidden="true">{indicator} </span>}{levelName ?? 'No disponible'}</strong></div>
          </div>
          {!compact && privileges && <section className="student-panel"><h3>Privilegios de mi nivel</h3><p>{privileges}</p></section>}
          {!compact && progress !== null && balance !== null && threshold !== null &&
            <section className="student-panel"><h3>Hacia el siguiente nivel</h3>
              <p>Te faltan <strong>{threshold - balance}</strong> puntos para llegar a los {threshold}.</p>
              <progress max="100" value={progress}>{progress}%</progress>
            </section>}
          </>
        )}
        {!compact && <>
          <section className="student-panel">
            <div className="student-history-heading"><div><h3>Registro de acciones</h3><p className="student-muted">Revisa las conductas que han influido en tu karma.</p></div></div>
            {!studentKarmaConfig.historyPath && <p className="student-muted">El servidor aún no ofrece una consulta de historial personal.</p>}
            {historyLoading && <p role="status">Cargando movimientos...</p>}
            {historyError && <p role="alert" className="error-message">{historyError}</p>}
            {history && <>
              {history.items.length > 0 && <div className="student-history-stats" aria-label="Resumen de la página de historial">
                <span className="student-history-positive">✦ {validPositive} positivas</span>
                <span className="student-history-negative">● {validNegative} negativas</span>
                <span>{shown.length} anotaciones en esta página</span>
              </div>}
              {history.items.length === 0 ? <p>Todavía no tienes conductas registradas.</p> : <>
                <div className="student-table-wrap"><table><thead><tr><th>Fecha de la conducta</th><th>Conducta</th><th>Puntos</th><th>Estado</th></tr></thead>
                  <tbody>{shown.map((row, index) => {
                    const points = getNumber(row, 'points_applied', 'points')
                    const isCancelled = cancelled(row)
                    const key = getNumber(row, 'id') ?? index
                    return <tr key={key} className={isCancelled ? 'student-cancelled' : points !== null && points > 0 ? 'student-row-positive' : points !== null && points < 0 ? 'student-row-negative' : undefined}>
                      <td>{movementDate(row, 'occurred_at')}</td><td><span className="student-behavior-symbol" aria-hidden="true">{isCancelled ? '○' : points !== null && points > 0 ? '✦' : points !== null && points < 0 ? '●' : '•'}</span>{behavior(row)}</td>
                      <td className="student-number"><span className={isCancelled ? 'student-point-cancelled' : points !== null && points > 0 ? 'student-point-positive' : points !== null && points < 0 ? 'student-point-negative' : ''}>{points === null ? '—' : positiveOrNegative(points)}</span></td>
                      <td>{isCancelled ? 'Anulada' : 'Vigente'}</td>
                    </tr>
                  })}</tbody></table></div>
                {history.total !== null && history.total > 0 && <nav className="history-pagination" aria-label="Paginación del historial personal">
                  <span>Movimientos {history.offset + 1}–{Math.min(history.offset + history.items.length, history.total)} de {history.total}</span>
                  <div>
                    <button type="button" className="button-secondary" disabled={historyOffset === 0 || historyLoading}
                      onClick={() => setHistoryOffset((value) => Math.max(0, value - 25))}>Anteriores</button>
                    <button type="button" className="button-secondary" disabled={historyOffset + history.items.length >= history.total || historyLoading}
                      onClick={() => setHistoryOffset((value) => value + 25)}>Siguientes</button>
                  </div>
                </nav>}
              </>}
              {history.paginated && <p className="student-muted">Se muestra una página del historial{history.total !== null ? ` (total: ${history.total})` : ''}. La consulta está paginada.</p>}
            </>}
          </section>
          {history && history.items.length > 0 && <section className="student-panel"><h3>Evolución de mi karma</h3>
            <HistoryGraph history={history} start={initial} end={balance} />
          </section>}
        </>}
        {compact && <p className="student-game-hint">Para consultar tus conductas y la evolución de los puntos, entra en «Mi karma».</p>}
      </>}
      {aliasEditorOpen && alias && <StudentAliasDialog currentAlias={alias}
        onClose={() => { setAliasEditorOpen(false); aliasButtonRef.current?.focus() }}
        onSaved={(newAlias) => {
          setAliasEditorOpen(false)
          setAliasNotice(`Alias actualizado: ${newAlias}`)
          setRevision((value) => value + 1)
          requestAnimationFrame(() => aliasButtonRef.current?.focus())
        }} />}
    </section>
  )
}
