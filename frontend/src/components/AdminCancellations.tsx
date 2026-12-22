import { usePilotTranslation } from '../i18n'
import { useEffect, useState } from 'react'
import { getAdminCancellations } from '../api/admin'
import type { AdminCancellation } from '../api/admin'
import './AdminReports.css'

const PAGE_SIZE = 20

function formattedDate(value: string | null, locale: string): string {
  if (!value) return '—'
  const parsed = new Date(value)
  return Number.isNaN(parsed.getTime())
    ? value
    : new Intl.DateTimeFormat(locale, { dateStyle: 'short', timeStyle: 'short' }).format(parsed)
}

/**
 * Auditoría paginada de anulaciones de karma.
 * Consulta veinte movimientos por página mediante offset. Al actualizar o cambiar de página,
 * descarta las respuestas de consultas anteriores para mantener filas y total en la misma vista.
 */
export default function AdminCancellations() {
  const { t, formatError, i18n } = usePilotTranslation()
  const [offset, setOffset] = useState(0)
  const [version, setVersion] = useState(0)
  const [rows, setRows] = useState<AdminCancellation[]>([])
  const [total, setTotal] = useState<number | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let active = true
    setLoading(true)
    setError(null)
    void getAdminCancellations(offset, PAGE_SIZE)
      .then((page) => {
        if (!active) return
        setRows(page.items)
        setTotal(page.total)
      })
      .catch((cause: unknown) => {
        if (!active) return
        setError(cause instanceof Error ? cause.message : 'No se han podido cargar las anulaciones.')
        setRows([])
        setTotal(null)
      })
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [offset, version])

  const start = total === 0 ? 0 : offset + 1
  const end = total === null ? 0 : Math.min(offset + rows.length, total)

  return (
    <section className="admin-reports" aria-label={t('cancellations_audit')}>
      <div className="admin-reports-header">
        <div>
          <h2>{t('cancellations_title')}</h2>
          <p>{t('cancellations_intro')}</p>
        </div>
        <button className="button-secondary" type="button" disabled={loading}
          onClick={() => setVersion((previous) => previous + 1)}>
          {t('reload')}
        </button>
      </div>
      <p className="admin-note">
        {t('cancellations_pages')}
      </p>
      {loading && <p role="status">{t('cancellations_loading')}</p>}
      {error && <p role="alert" className="error-message">{formatError(error)}</p>}
      {!loading && !error && total === 0 && (
        <p className="admin-empty">{t('cancellations_empty')}</p>
      )}
      {!loading && !error && total !== null && total > 0 && (
        <>
          <div className="admin-table-wrap">
            <table className="admin-table">
              <thead><tr>
                <th scope="col">{t('movement_id')}</th>
                <th scope="col">{t('cancellation_date')}</th>
                <th scope="col">{t('reports_behavior')}</th>
                <th scope="col">{t('reports_points')}</th>
                <th scope="col">{t('reports_enrollment')}</th>
                <th scope="col">{t('registered_by')}</th>
                <th scope="col">{t('cancelled_by')}</th>
                <th scope="col">{t('cancellation_reason')}</th>
              </tr></thead>
              <tbody>
                {rows.map((item) => (
                  <tr key={item.id}>
                    <td>{item.id}</td>
                    <td>{formattedDate(item.cancelled_at, i18n.language)}</td>
                    <td>{item.behavior_name_applied}</td>
                    <td className="admin-points">{item.points_applied}</td>
                    <td>#{item.enrollment_id}</td>
                    <td>{t('audit_entity_User')} #{item.registered_by_user_id}</td>
                    <td>{t('audit_entity_User')} #{item.cancelled_by_user_id ?? '—'}</td>
                    <td>{item.cancellation_reason ?? '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="admin-reports-header">
            <p className="admin-note">{t('cancellations_range', { start, end, total })}</p>
            <div className="bulk-actions">
              <button type="button" className="button-secondary"
                disabled={loading || offset === 0}
                onClick={() => setOffset((previous) => Math.max(0, previous - PAGE_SIZE))}>
                {t('previous')}
              </button>
              <button type="button" className="button-secondary"
                disabled={loading || offset + PAGE_SIZE >= total}
                onClick={() => setOffset((previous) => previous + PAGE_SIZE)}>
                {t('next')}
              </button>
            </div>
          </div>
        </>
      )}
    </section>
  )
}
