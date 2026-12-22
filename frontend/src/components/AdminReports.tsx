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

function dateLabel(value: unknown): string {
  if (typeof value !== 'string' || !value.trim()) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return new Intl.DateTimeFormat('es-ES', {
    dateStyle: 'short', timeStyle: 'short',
  }).format(date)
}

function pointsLabel(value: unknown): string {
  const number = numberValue(value)
  if (number === null) return '—'
  return new Intl.NumberFormat('es-ES', { signDisplay: 'exceptZero' }).format(number)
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
  const [movements, setMovements] = useState<Page | null>(null)
  const [audit, setAudit] = useState<Page | null>(null)
  const [loading, setLoading] = useState(true)
  const [errors, setErrors] = useState<string[]>([])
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
            if (active) setErrors((previous) => [...previous, `Anotaciones: ${errorText(error)}`])
          }),
        )
      }
      if (mode !== 'movements') {
        requests.push(
          getAdminAuditLogs().then((response) => {
            if (active) setAudit(pageFromResponse(response))
          }).catch((error: unknown) => {
            if (active) setErrors((previous) => [...previous, `Auditoría: ${errorText(error)}`])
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
    <section className="admin-reports" aria-label="Consultas globales de administración">
      <div className="admin-reports-header">
        <div>
          <h2>{mode === 'summary' ? 'Vista general' : mode === 'movements' ? 'Anotaciones de karma' : 'Auditoría'}</h2>
          <p>Consulta de los datos de la API. Acceso de solo lectura para administración.</p>
        </div>
        <button type="button" className="button-secondary" disabled={loading}
          onClick={() => setRevision((number) => number + 1)}>Actualizar</button>
      </div>

      {loading && <p role="status">Cargando información administrativa...</p>}
      {errors.map((error, index) => <p className="error-message" role="alert" key={index}>{error}</p>)}

      {mode === 'summary' && !loading && (
        <>
          <div className="admin-stats">
            <article className="admin-stat">
              <span>Anotaciones cargadas</span>
              <strong>{movements ? movements.rows.length : '—'}</strong>
              <small>{movements?.partial ? 'Página devuelta por la API' : 'Registros devueltos por la API'}</small>
            </article>
            <article className="admin-stat">
              <span>Anotaciones anuladas cargadas</span>
              <strong>{movements ? movements.rows.filter((row) => row.is_cancelled === true).length : '—'}</strong>
              <small>Puede diferir del total de la base de datos</small>
            </article>
            <article className="admin-stat">
              <span>Entradas de auditoría cargadas</span>
              <strong>{audit ? audit.rows.length : '—'}</strong>
              <small>{audit?.partial ? 'Página devuelta por la API' : 'Registros devueltos por la API'}</small>
            </article>
          </div>
          <p className="admin-note">Para consultar los registros en detalle, abre «Registros» en el menú lateral y selecciona la vista correspondiente.</p>
        </>
      )}

      {mode !== 'summary' && !loading && (
        <>
          <div className="admin-filters">
            <label htmlFor="admin-filter-text">Filtrar los registros cargados</label>
            <input id="admin-filter-text" type="search" value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder={mode === 'audit' ? 'Acción, entidad, identificadores...' : 'Conducta, matrícula, profesor, ID...'} />
            {mode === 'movements' && (
              <>
                <label htmlFor="admin-movement-status">Estado</label>
                <select id="admin-movement-status" value={movementFilter}
                  onChange={(event) => setMovementFilter(event.target.value)}>
                  <option value="ALL">Todos</option>
                  <option value="Válido">Válidos</option>
                  <option value="Anulado">Anulados</option>
                </select>
              </>
            )}
          </div>
          <p className="admin-note">
            Se muestran {filtered.length} registros de los {rows.length} cargados.
            {' '}Los filtros se aplican únicamente a los registros recibidos.
          </p>
          {(mode === 'audit' ? audit : movements) && filtered.length === 0 &&
            <p className="admin-empty">Ningún registro coincide con los filtros.</p>}
          {filtered.length > 0 && (
            <div className="admin-table-wrap">
              <table className="admin-table">
                <thead>
                  {mode === 'audit' ? (
                    <tr><th>ID</th><th>Fecha</th><th>Acción</th><th>Entidad</th><th>ID de la entidad</th><th>ID de usuario</th></tr>
                  ) : (
                    <tr><th>ID</th><th>Fecha</th><th>Conducta</th><th>Puntos</th><th>Matrícula</th><th>Profesor</th><th>Estado</th></tr>
                  )}
                </thead>
                <tbody>
                  {filtered.map((item, index) => <tr key={`${text(item.id)}-${index}`}>
                    {mode === 'audit' ? (
                      <>
                        <td>{text(item.id)}</td>
                        <td>{dateLabel(item.created_at)}</td>
                        <td>{text(item.action)}</td>
                        <td>{text(item.entity_type)}</td>
                        <td>{text(item.entity_id)}</td>
                        <td>{text(item.user_id)}</td>
                      </>
                    ) : (
                      <>
                        <td>{text(item.id)}</td>
                        <td>{dateLabel(item.occurred_at ?? item.created_at)}</td>
                        <td>{text(item.behavior_name_applied)}</td>
                        <td className="admin-points">{pointsLabel(item.points_applied)}</td>
                        <td>{text(item.enrollment_id)}</td>
                        <td>{text(item.registered_by_user_id)}</td>
                        <td>{movementStatus(item)}</td>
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
