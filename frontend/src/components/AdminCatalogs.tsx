import AppDialog from './AppDialog'
import { useEffect, useMemo, useState } from 'react'
import LevelIntervalsEditor from './LevelIntervalsEditor'
import type { FormEvent } from 'react'
import { adminCatalogs } from '../api/adminCatalogConfig'
import type { CatalogField, CatalogKey } from '../api/adminCatalogConfig'
import { listCatalog, mutateCatalog, recordId, setBehaviorActive } from '../api/adminCatalog'
import type { CatalogRecord, CatalogCollection } from '../api/adminCatalog'
import './AdminCatalogs.css'

type Props = { initialTab: CatalogKey }
type Editing = { mode: 'create' | 'edit'; original: CatalogRecord | null } | null
const points = new Intl.NumberFormat('es-ES', { signDisplay: 'exceptZero' })
const tabs: CatalogKey[] = ['behaviors', 'levels']

function showValue(value: unknown): string {
  if (value === null || value === undefined || value === '') return '—'
  if (typeof value === 'boolean') return value ? 'Activa' : 'Inactiva'
  if (typeof value === 'number' || typeof value === 'string') return String(value)
  return '—'
}
function initialValue(field: CatalogField, original: CatalogRecord | null): string | boolean {
  const value = original?.[field.name]
  if (field.kind === 'boolean') return original ? value === true : field.name === 'is_active'
  if (typeof value === 'string' || typeof value === 'number') return String(value)
  return ''
}
function valuesOf(fields: CatalogField[], original: CatalogRecord | null) {
  return Object.fromEntries(fields.map((field) => [field.name, initialValue(field, original)])) as Record<string, string | boolean>
}
function isIntegerString(value: string): boolean {
  return /^-?\d+$/.test(value) && Number.isSafeInteger(Number(value))
}
function parseField(field: CatalogField, raw: string | boolean): unknown {
  if (field.kind === 'boolean') return raw === true
  if (typeof raw !== 'string') return null
  if (field.kind === 'number') {
    if (raw.trim() === '') {
      if (field.nullable || !field.required) return null
      throw new Error(`Completa el campo «${field.label}».`)
    }
    if (!isIntegerString(raw.trim())) throw new Error(`«${field.label}» debe ser un entero.`)
    const number = Number(raw.trim())
    if ((field.minimum !== undefined && number < field.minimum) ||
      (field.maximum !== undefined && number > field.maximum)) {
      throw new Error(`«${field.label}» está fuera de los límites admitidos.`)
    }
    return number
  }
  const text = raw.trim()
  if (field.required && !text) throw new Error(`Completa el campo «${field.label}».`)
  if (field.minLength !== undefined && text.length > 0 && text.length < field.minLength) {
    throw new Error(`«${field.label}» necesita ${field.minLength} caracteres como mínimo.`)
  }
  if (field.maxLength !== undefined && text.length > field.maxLength) {
    throw new Error(`«${field.label}» supera los ${field.maxLength} caracteres.`)
  }
  return text || (field.nullable ? null : '')
}

function overlapping(values: CatalogRecord, current: CatalogRecord[], exclude: number | null): boolean {
  const lower = typeof values.min_points === 'number' ? values.min_points : Number.NEGATIVE_INFINITY
  const upper = typeof values.max_points === 'number' ? values.max_points : Number.POSITIVE_INFINITY
  return current.some((level) => {
    if (recordId(level) === exclude) return false
    const a = typeof level.min_points === 'number' ? level.min_points : Number.NEGATIVE_INFINITY
    const b = typeof level.max_points === 'number' ? level.max_points : Number.POSITIVE_INFINITY
    return lower <= b && upper >= a
  })
}

/**
 * Editor interno de una conducta o de los atributos de un nivel.
 * Construye los campos según tab y mode y toma original como referencia en una modificación.
 * Comprueba los valores antes del envío y comunica el resultado mediante onSaved.
 */
function CatalogEditor({ tab, mode, original, rows, onSaved, onCancel }: {
  tab: CatalogKey
  mode: 'create' | 'edit'
  original: CatalogRecord | null
  rows: CatalogCollection | null
  onSaved: (notice: string) => void
  onCancel: () => void
}) {
  const entity = adminCatalogs[tab]
  const action = mode === 'create' ? entity.create : entity.edit
  const [values, setValues] = useState(() => valuesOf(action?.fields ?? [], original))
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  if (!action) return <p role="alert">Esta operación no está disponible en OpenAPI.</p>

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!action || busy) return
    setBusy(true)
    setError(null)
    try {
      const payload: CatalogRecord = {}
      for (const field of action.fields) {
        const parsed = parseField(field, values[field.name] ?? '')
        if (mode === 'edit' && action.method === 'PATCH' && parsed === original?.[field.name]) continue
        if (mode === 'create' && !field.required && (parsed === '' || parsed === null) && !field.nullable) continue
        payload[field.name] = parsed
      }
      if (tab === 'behaviors') {
        const sign = typeof payload.points === 'number' ? payload.points : original?.points
        const type = typeof payload.type === 'string' ? payload.type : original?.type
        if (typeof sign === 'number' && typeof type === 'string' &&
          ((type === 'POSITIVE' && sign <= 0) || (type === 'NEGATIVE' && sign >= 0))) {
          throw new Error('Los puntos deben ser positivos para las conductas positivas y negativos para las negativas.')
        }
      }
      if (tab === 'levels') {
        const combined = { ...original, ...payload }
        const low = combined.min_points
        const high = combined.max_points
        if (typeof low === 'number' && typeof high === 'number' && low > high) {
          throw new Error('El mínimo no puede superar el máximo del nivel.')
        }
        // Solo bloqueamos los solapamientos si el GET devuelve el catálogo completo.
        const completeRanges = ['min_points', 'max_points'].every((key) => key in combined) &&
          rows?.items.every((entry) => 'min_points' in entry && 'max_points' in entry)
        if (rows && !rows.paginated && completeRanges &&
          overlapping(combined, rows.items, original ? recordId(original) : null)) {
          throw new Error('El intervalo se solapa con otro nivel. Revisa los límites antes de guardar.')
        }
      }
      if (mode === 'edit' && action.method === 'PATCH' && !Object.keys(payload).length) {
        throw new Error('No has modificado ningún campo.')
      }
      await mutateCatalog(action, original ? recordId(original) : null, payload, original)
      onSaved(mode === 'create' ? 'Registro creado correctamente.' : 'Registro actualizado correctamente.')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'No se ha podido completar la petición.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <AppDialog className="catalog-editor" label={mode === 'create' ? 'Nuevo registro' : 'Editar registro'} busy={busy} onDismiss={onCancel}>
      <h3>{mode === 'create' ? 'Nuevo registro' : `Editar registro #${original ? recordId(original) : ''}`}</h3>
      <form onSubmit={(event) => void submit(event)} className="catalog-form">
        <div className="catalog-form-grid">
          {action.fields.map((field) => {
            const key = `catalog-${tab}-${mode}-${field.name}`
            const value = values[field.name]
            if (field.kind === 'boolean') return (
              <label className="catalog-check" key={key} htmlFor={key}>
                <input id={key} type="checkbox" checked={value === true} disabled={busy}
                  onChange={(event) => setValues((prev) => ({ ...prev, [field.name]: event.target.checked }))} />
                {field.label}
              </label>
            )
            return (
              <div className="catalog-field" key={key}>
                <label htmlFor={key}>{field.label}{field.required ? ' *' : ''}</label>
                {field.kind === 'select' ? (
                  <select id={key} value={String(value ?? '')} required={field.required} disabled={busy}
                    onChange={(event) => setValues((prev) => ({ ...prev, [field.name]: event.target.value }))}>
                    <option value="">Selecciona una opción</option>
                    {field.options?.map((option) => <option key={option} value={option}>
                      {option === 'POSITIVE' ? 'Positiva' : option === 'NEGATIVE' ? 'Negativa' : option}
                    </option>)}
                  </select>
                ) : field.kind === 'textarea' ? (
                  <textarea id={key} rows={3} disabled={busy} required={field.required}
                    minLength={field.minLength} maxLength={field.maxLength} value={String(value ?? '')}
                    onChange={(event) => setValues((prev) => ({ ...prev, [field.name]: event.target.value }))} />
                ) : (
                  <input id={key} type={field.kind === 'number' ? 'number' : 'text'}
                    step={field.kind === 'number' ? '1' : undefined}
                    min={field.minimum} max={field.maximum}
                    minLength={field.minLength} maxLength={field.maxLength}
                    disabled={busy} required={field.required} value={String(value ?? '')}
                    onChange={(event) => setValues((prev) => ({ ...prev, [field.name]: event.target.value }))} />
                )}
                {tab === 'levels' && (field.name === 'min_points' || field.name === 'max_points') &&
                  <small>Deja el campo en blanco si el nivel carece de este límite.</small>}
              </div>
            )
          })}
        </div>
        {tab === 'levels' && rows?.paginated &&
          <p className="catalog-hint">La comprobación de intervalos puede ser parcial porque el servidor ha devuelto una sola página.</p>}
        {error && <p role="alert" className="error-message">{error}</p>}
        <div className="catalog-actions">
          <button type="button" className="button-secondary" disabled={busy} onClick={onCancel}>Cancelar</button>
          <button type="submit" disabled={busy}>{busy ? 'Guardando...' : 'Guardar'}</button>
        </div>
      </form>
    </AppDialog>
  )
}

/**
 * Gestión del catálogo de conductas y de los niveles de karma.
 * initialTab selecciona el catálogo. Las operaciones disponibles proceden de su configuración de
 * API. La edición conjunta de intervalos necesita la colección completa de niveles para comprobar
 * los límites entre filas.
 */
export default function AdminCatalogs({ initialTab }: Props) {
  const [tab, setTab] = useState<CatalogKey>(initialTab)
  const [records, setRecords] = useState<CatalogCollection | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [notice, setNotice] = useState<string | null>(null)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState<'all' | 'active' | 'inactive'>('all')
  const [editing, setEditing] = useState<Editing>(null)
  const [editingIntervals, setEditingIntervals] = useState(false)
  const [toggling, setToggling] = useState<CatalogRecord | null>(null)
  const [busy, setBusy] = useState(false)
  const [revision, setRevision] = useState(0)

  useEffect(() => { setTab(initialTab) }, [initialTab])
  useEffect(() => {
    let alive = true
    const entity = adminCatalogs[tab]
    setRecords(null)
    setLoading(true)
    setError(null)
    if (entity.listPath === null) {
      setLoading(false)
      return () => { alive = false }
    }
    void listCatalog(tab).then((result) => {
      if (alive) setRecords(result)
    }).catch((cause) => {
      if (alive) setError(cause instanceof Error ? cause.message : 'No se han podido recuperar los datos.')
    }).finally(() => {
      if (alive) setLoading(false)
    })
    return () => { alive = false }
  }, [tab, revision])

  const entity = adminCatalogs[tab]
  const filtered = useMemo(() => (records?.items ?? []).filter((row) => {
    const text = [row.id, row.name, row.type, row.points, row.min_points, row.max_points,
      row.description, row.visual_indicator, row.privileges].filter((v) => v !== null && v !== undefined)
      .map(String).join(' ').toLocaleLowerCase('ca')
    if (!text.includes(search.trim().toLocaleLowerCase('ca'))) return false
    if (tab === 'behaviors' && status !== 'all' && row.is_active !== (status === 'active')) return false
    return true
  }), [records, search, status, tab])

  function changeTab(next: CatalogKey) {
    if (editing || editingIntervals || busy) return
    setTab(next)
    setSearch('')
    setStatus('all')
    setEditing(null)
    setEditingIntervals(false)
    setToggling(null)
    setNotice(null)
  }
  function refresh(message?: string) {
    setEditing(null)
    setEditingIntervals(false)
    setToggling(null)
    setNotice(message ?? null)
    setRevision((n) => n + 1)
  }
  async function toggle() {
    if (!entity.canSetActive || !toggling || busy) return
    const id = recordId(toggling)
    if (id === null) return
    setBusy(true)
    setError(null)
    try {
      await setBehaviorActive(toggling)
      refresh('Estado de la conducta actualizado correctamente.')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'No se ha podido cambiar el estado.')
    } finally {
      setBusy(false)
    }
  }
  return (
    <section className="admin-catalogs" aria-label="Catálogos de conductas y niveles">
      <header className="catalog-top">
        <div><h2>Catálogos de karma</h2><p>Administración de conductas y niveles</p></div>
        <button type="button" className="button-secondary" disabled={loading || busy || editing !== null || editingIntervals}
          onClick={() => refresh()}>Actualizar</button>
      </header>
      <div className="catalog-tabs" role="group" aria-label="Catálogo que consultar">
        {tabs.map((key) => <button key={key} type="button" aria-pressed={tab === key}
          className={tab === key ? 'catalog-tab-active' : 'button-secondary'} disabled={!!editing || editingIntervals || busy}
          onClick={() => changeTab(key)}>{adminCatalogs[key].title}</button>)}
      </div>
      <div className="catalog-top">
        <div><h3>{entity.title}</h3><p className="catalog-hint">La búsqueda filtra los registros cargados.</p></div>
        <div className="catalog-actions">
          {tab === 'levels' && records && !records.paginated && records.items.length > 0 &&
            <button type="button" disabled={busy || loading || !!editing || editingIntervals}
              onClick={() => { setSearch(''); setEditingIntervals(true) }}>Modificar intervalos de puntos / Añadir nivel</button>}
          {!!entity.create && !editing && !editingIntervals && (tab !== 'levels' || !records?.items.length) &&
            <button type="button" disabled={busy || loading}
              onClick={() => setEditing({ mode: 'create', original: null })}>+ Nuevo registro</button>}
        </div>
      </div>
      {tab === 'levels' && !editingIntervals && <p className="catalog-hint">Para cambiar los límites, selecciona «Modificar intervalos de puntos / Añadir nivel». El botón «Editar» permite modificar el nombre, el indicador, la descripción y los privilegios de una fila. Los intervalos se guardan juntos para evitar huecos o solapamientos.</p>}
      {notice && <p role="status" className="catalog-notice">{notice}</p>}
      {error && <p role="alert" className="error-message">{error}</p>}
      {loading && <p role="status">Cargando catálogo...</p>}
      {entity.listPath === null && <p className="groups-empty">
        El servidor no ofrece una consulta compatible para {entity.title.toLocaleLowerCase('ca')}.
      </p>}
      {editing && (editing.mode === 'create' ? entity.create : entity.edit) &&
        <CatalogEditor key={`${tab}-${editing.mode}-${editing.original ? recordId(editing.original) : 'new'}`}
          tab={tab} mode={editing.mode} original={editing.original} rows={records}
          onCancel={() => setEditing(null)} onSaved={(message) => refresh(message)} />}
      {editingIntervals && records && !records.paginated &&
         <LevelIntervalsEditor rows={records.items} onCancel={() => setEditingIntervals(false)}
           onSaved={() => refresh('Intervalos actualizados y validados correctamente.')} />}
       {toggling && <AppDialog className="catalog-confirm" label="Confirmación del cambio de estado" busy={busy} onDismiss={() => setToggling(null)}>
        {error && <p role="alert" className="error-message">{error}</p>}
        <p>¿Quieres {toggling.is_active === true ? 'desactivar' : 'activar'} la conducta «{showValue(toggling.name)}»? Los movimientos históricos conservarán los puntos originales.</p>
        <div className="catalog-actions">
          <button type="button" className="button-secondary" disabled={busy} onClick={() => setToggling(null)}>Cancelar</button>
          <button type="button" disabled={busy} onClick={() => void toggle()}>{busy ? 'Guardando...' : 'Confirmar'}</button>
        </div>
      </AppDialog>}
      {records && !loading && <>
        <div className="catalog-filters">
          <label htmlFor="catalog-search">Buscar</label>
          <input id="catalog-search" type="search" value={search} onChange={(e) => setSearch(e.target.value)}
            placeholder="Nombre, puntos, descripción..." />
          {tab === 'behaviors' && <>
            <label htmlFor="catalog-status">Estado</label>
            <select id="catalog-status" value={status} onChange={(e) => setStatus(e.target.value as typeof status)}>
              <option value="all">Todas</option><option value="active">Activas</option><option value="inactive">Inactivas</option>
            </select>
          </>}
        </div>
        <p className="catalog-hint">{filtered.length} coincidencias de {records.items.length} registros cargados.
          {records.paginated ? records.total === null ? ' El servidor ha devuelto una página.' : ` Total declarado: ${records.total}.` : ''}
        </p>
        <div className="catalog-table-wrap">
          <table className="catalog-table">
            <thead><tr>
              <th scope="col">ID</th><th scope="col">Nombre</th>
              {tab === 'behaviors' ? <><th scope="col">Tipo</th><th scope="col">Puntos</th><th scope="col">Estado</th></> :
                <><th scope="col">Intervalo de puntos</th><th scope="col">Indicador</th><th scope="col">Privilegios</th></>}
              <th scope="col">Acciones</th>
            </tr></thead>
            <tbody>
              {filtered.length === 0 && <tr><td colSpan={6}>No hay registros que coincidan.</td></tr>}
              {filtered.map((row, i) => {
                const id = recordId(row)
                return <tr key={id ?? i}>
                  <td>{id ?? '—'}</td><td><strong>{showValue(row.name)}</strong></td>
                  {tab === 'behaviors' ? <>
                    <td>{row.type === 'POSITIVE' ? 'Positiva' : row.type === 'NEGATIVE' ? 'Negativa' : showValue(row.type)}</td>
                    <td>{typeof row.points === 'number' ? points.format(row.points) : showValue(row.points)}</td>
                    <td>{showValue(row.is_active)}</td>
                  </> : <>
                    <td>{row.min_points === null || row.min_points === undefined ? "Sin mínimo" : showValue(row.min_points)} — {row.max_points === null || row.max_points === undefined ? "Sin máximo" : showValue(row.max_points)}</td>
                    <td>{showValue(row.visual_indicator)}</td>
                    <td>{showValue(row.privileges)}</td>
                  </>}
                  <td><div className="catalog-actions">
                    {id !== null && entity.edit && <button type="button" disabled={busy || !!editing || editingIntervals}
                      onClick={() => { setToggling(null); setEditing({ mode: 'edit', original: row }) }}>Editar</button>}
                    {id !== null && entity.canSetActive && typeof row.is_active === 'boolean' &&
                      <button type="button" className="button-secondary" disabled={busy || !!editing}
                        onClick={() => setToggling(row)}>{row.is_active ? 'Desactivar' : 'Activar'}</button>}
                  </div></td>
                </tr>
              })}
            </tbody>
          </table>
        </div>
      </>}
    </section>
  )
}
