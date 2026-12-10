import { useEffect, useState } from 'react'
import { getAdminCancellations } from '../api/admin'
import type { AdminCancellation } from '../api/admin'
import './AdminReports.css'

const PAGE_SIZE = 20

function formattedDate(value: string | null): string {
  if (!value) return '—'
  const parsed = new Date(value)
  return Number.isNaN(parsed.getTime())
    ? value
    : new Intl.DateTimeFormat('es-ES', { dateStyle: 'short', timeStyle: 'short' }).format(parsed)
}

/**
 * Auditoría paginada de anulaciones de karma.
 * Consulta veinte movimientos por página mediante offset. Al actualizar o cambiar de página,
 * descarta las respuestas de consultas anteriores para mantener filas y total en la misma vista.
 */
export default function AdminCancellations() {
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
    <section className="admin-reports" aria-label="Auditoría de anulaciones de karma">
      <div className="admin-reports-header">
        <div>
          <h2>Anulaciones de karma</h2>
          <p>Movimientos anulados de todos los cursos, del más reciente al más antiguo. Consulta de solo lectura.</p>
        </div>
        <button className="button-secondary" type="button" disabled={loading}
          onClick={() => setVersion((previous) => previous + 1)}>
          Actualizar
        </button>
      </div>
      <p className="admin-note">
        Esta consulta recupera por páginas todas las anulaciones del servidor, incluidas las que quedan fuera de la pantalla general de anotaciones.
      </p>
      {loading && <p role="status">Cargando anulaciones…</p>}
      {error && <p role="alert" className="error-message">{error}</p>}
      {!loading && !error && total === 0 && (
        <p className="admin-empty">No hay movimientos de karma anulados.</p>
      )}
      {!loading && !error && total !== null && total > 0 && (
        <>
          <div className="admin-table-wrap">
            <table className="admin-table">
              <thead><tr>
                <th scope="col">ID del movimiento</th>
                <th scope="col">Fecha de anulación</th>
                <th scope="col">Conducta</th>
                <th scope="col">Puntos</th>
                <th scope="col">Matrícula</th>
                <th scope="col">Registrado por</th>
                <th scope="col">Anulado por</th>
                <th scope="col">Motivo de la anulación</th>
              </tr></thead>
              <tbody>
                {rows.map((item) => (
                  <tr key={item.id}>
                    <td>{item.id}</td>
                    <td>{formattedDate(item.cancelled_at)}</td>
                    <td>{item.behavior_name_applied}</td>
                    <td className="admin-points">{item.points_applied}</td>
                    <td>#{item.enrollment_id}</td>
                    <td>Usuario #{item.registered_by_user_id}</td>
                    <td>Usuario #{item.cancelled_by_user_id ?? '—'}</td>
                    <td>{item.cancellation_reason ?? '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="admin-reports-header">
            <p className="admin-note">Mostrando {start}–{end} de {total} anulaciones</p>
            <div className="bulk-actions">
              <button type="button" className="button-secondary"
                disabled={loading || offset === 0}
                onClick={() => setOffset((previous) => Math.max(0, previous - PAGE_SIZE))}>
                Anterior
              </button>
              <button type="button" className="button-secondary"
                disabled={loading || offset + PAGE_SIZE >= total}
                onClick={() => setOffset((previous) => previous + PAGE_SIZE)}>
                Siguiente
              </button>
            </div>
          </div>
        </>
      )}
    </section>
  )
}
