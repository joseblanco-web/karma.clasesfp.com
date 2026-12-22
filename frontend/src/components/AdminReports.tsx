import { usePilotTranslation } from '../i18n'
import { useEffect, useMemo, useState } from 'react'
import { getAdminAuditLogs, getAdminMovements } from '../api/admin'
import './AdminReports.css'

type View = 'summary' | 'movements' | 'audit'
type RowData = Record<string, unknown>
type Page = { rows: RowData[]; total: number | null; partial: boolean }

type Props = { mode: View }

function isObject(value: unknown): value is RowData {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function field(value: RowData, key: string): unknown {
  return value[key]
}

function text(value: unknown): string {
  if (typeof value === 'string' && value.trim()) return value
  if (typeof value === 'number' && Number.isFinite(value)) return String(value)
  return '—'
}

function numberValue(value: unknown): number | null {
  return typeof value === 'number' && Number.isFinite(value) ? value : null
}

function dateLabel(value: unknown, locale: string): string {
  if (typeof value !== 'string' || !value.trim()) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return new Intl.DateTimeFormat(locale, {
    dateStyle: 'short', timeStyle: 'short',
  }).format(date)
}

function pointsLabel(value: unknown, locale: string): string {
  const number = numberValue(value)
  if (number === null) return '—'
  return new Intl.NumberFormat(locale, { signDisplay: 'exceptZero' }).format(number)
}

/** Una respuesta desconocida no equivale a un listado vacío. */
function pageFromResponse(data: unknown): Page {
  if (Array.isArray(data)) {
    return { rows: data.filter(isObject), total: data.length, partial: false }
  }
  if (isObject(data)) {
    const candidate = [data.items, data.results, data.data].find(Array.isArray)
    if (Array.isArray(candidate)) {
      return {
        rows: candidate.filter(isObject),
        total: numberValue(data.total),
        partial: true,
      }
    }
  }
  throw new Error('El servidor ha devuelto una lista de formato desconocido.')
}

function errorText(value: unknown): string {
  return value instanceof Error ? value.message : 'No se ha podido cargar la información.'
}

function movementStatus(item: RowData): string {
  return field(item, 'is_cancelled') === true ? 'Anulado' : 'Válido'
}

/**
 * Resumen administrativo, consulta de movimientos y registro de auditoría.
 * La vista seleccionada determina qué datos se presentan. Los filtros operan sobre los registros
 * recibidos; los recuentos de una página pueden diferir del total almacenado.
 */
export default function AdminReports({ mode }: Props) {
  const { t, label, i18n } = usePilotTranslation()
  const [movements, setMovements] = useState<Page | null>(null)
  const [audit, setAudit] = useState<Page | null>(null)
  const [loading, setLoading] = useState(true)
  const [errors, setErrors] = useState<{ section: 'movements' | 'audit'; message: string }[]>([])
  const [search, setSearch] = useState('')
  const [movementFilter, setMovementFilter] = useState('ALL')
  const [revision, setRevision] = useState(0)

  useEffect(() => {
    let active = true

    async function load() {
      setLoading(true)
      setErrors([])
      setMovements(null)
      setAudit(null)

      const requests: Promise<void>[] = []
      if (mode !== 'audit') {
        requests.push(
          getAdminMovements().then((response) => {
            if (active) setMovements(pageFromResponse(response))
          }).catch((error: unknown) => {
            if (active) setErrors((previous) => [...previous, { section: 'movements', message: errorText(error) }])
          }),
        )
      }
      if (mode !== 'movements') {
        requests.push(
          getAdminAuditLogs().then((response) => {
            if (active) setAudit(pageFromResponse(response))
          }).catch((error: unknown) => {
            if (active) setErrors((previous) => [...previous, { section: 'audit', message: errorText(error) }])
          }),
        )
      }
      await Promise.all(requests)
      if (active) setLoading(false)
    }
    void load()
    return () => { active = false }
  }, [mode, revision])

  const rows = mode === 'audit' ? audit?.rows ?? [] : movements?.rows ?? []
  const filtered = useMemo(() => rows.filter((record) => {
    if (mode === 'movements' && movementFilter !== 'ALL' &&
      movementStatus(record) !== movementFilter) return false

    const term = search.trim().toLocaleLowerCase('ca')
    if (!term) return true
    // La búsqueda se limita a las columnas visibles y excluye el JSON de auditoría.
    const keys = mode === 'audit'
      ? ['action', 'entity_type', 'entity_id', 'user_id']
      : ['behavior_name_applied', 'enrollment_id', 'registered_by_user_id', 'id']
    return keys.some((key) => text(field(record, key)).toLocaleLowerCase('ca').includes(term))
  }), [rows, search, movementFilter, mode])

  return (
    <section className="admin-reports" aria-label={t('reports_label')}>
      <div className="admin-reports-header">
        <div>
          <h2>{t(mode === 'summary' ? 'overview' : mode === 'movements' ? 'reports_movements' : 'audit')}</h2>
          <p>{t('reports_readonly')}</p>
        </div>
        <button type="button" className="button-secondary" disabled={loading}
          onClick={() => setRevision((number) => number + 1)}>{t('reload')}</button>
      </div>

      {loading && <p role="status">{t('reports_loading')}</p>}
      {errors.map((error, index) => <p className="error-message" role="alert" key={index}>{t(error.section)}: {label(error.message)}</p>)}

      {mode === 'summary' && !loading && (
        <>
          <div className="admin-stats">
            <article className="admin-stat">
              <span>{t('reports_loaded')}</span>
              <strong>{movements ? movements.rows.length : '—'}</strong>
              <small>{movements?.partial ? t('reports_page') : t('reports_rows')}</small>
            </article>
            <article className="admin-stat">
              <span>{t('reports_void_loaded')}</span>
              <strong>{movements ? movements.rows.filter((row) => row.is_cancelled === true).length : '—'}</strong>
              <small>{t('reports_partial')}</small>
            </article>
            <article className="admin-stat">
              <span>{t('reports_audit_loaded')}</span>
              <strong>{audit ? audit.rows.length : '—'}</strong>
              <small>{audit?.partial ? t('reports_page') : t('reports_rows')}</small>
            </article>
          </div>
          <p className="admin-note">{t('reports_open')}</p>
        </>
      )}

      {mode !== 'summary' && !loading && (
        <>
          <div className="admin-filters">
            <label htmlFor="admin-filter-text">{t('reports_filter')}</label>
            <input id="admin-filter-text" type="search" value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder={mode === 'audit' ? t('reports_audit_search') : t('reports_movement_search')} />
            {mode === 'movements' && (
              <>
                <label htmlFor="admin-movement-status">{t('status')}</label>
                <select id="admin-movement-status" value={movementFilter}
                  onChange={(event) => setMovementFilter(event.target.value)}>
                  <option value="ALL">{t('all')}</option>
                  <option value="Válido">{t('reports_valid')}</option>
                  <option value="Anulado">{t('reports_void')}</option>
                </select>
              </>
            )}
          </div>
          <p className="admin-note">
            {t('reports_count', { visible: filtered.length, total: rows.length })}{' '}{t('reports_filter_scope')}
          </p>
          {(mode === 'audit' ? audit : movements) && filtered.length === 0 &&
            <p className="admin-empty">{t('reports_empty')}</p>}
          {filtered.length > 0 && (
            <div className="admin-table-wrap">
              <table className="admin-table">
                <thead>
                  {mode === 'audit' ? (
                    <tr><th>ID</th><th>{t('reports_date')}</th><th>{t('reports_action')}</th><th>{t('reports_entity')}</th><th>{t('reports_entity_id')}</th><th>{t('reports_user_id')}</th></tr>
                  ) : (
                    <tr><th>ID</th><th>{t('reports_date')}</th><th>{t('reports_behavior')}</th><th>{t('reports_points')}</th><th>{t('reports_enrollment')}</th><th>{t('reports_teacher')}</th><th>{t('status')}</th></tr>
                  )}
                </thead>
                <tbody>
                  {filtered.map((item, index) => <tr key={`${text(item.id)}-${index}`}>
                    {mode === 'audit' ? (
                      <>
                        <td>{text(item.id)}</td>
                        <td>{dateLabel(item.created_at, i18n.language)}</td>
                        <td>{t('audit_action_' + text(item.action), { defaultValue: text(item.action) })}</td>
                        <td>{t('audit_entity_' + text(item.entity_type), { defaultValue: text(item.entity_type) })}</td>
                        <td>{text(item.entity_id)}</td>
                        <td>{text(item.user_id)}</td>
                      </>
                    ) : (
                      <>
                        <td>{text(item.id)}</td>
                        <td>{dateLabel(item.occurred_at ?? item.created_at, i18n.language)}</td>
                        <td>{text(item.behavior_name_applied)}</td>
                        <td className="admin-points">{pointsLabel(item.points_applied, i18n.language)}</td>
                        <td>{text(item.enrollment_id)}</td>
                        <td>{text(item.registered_by_user_id)}</td>
                        <td>{label(movementStatus(item))}</td>
                      </>
                    )}
                  </tr>)}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
    </section>
  )
}
