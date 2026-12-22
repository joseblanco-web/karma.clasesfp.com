import AppDialog from './AppDialog'
import { useEffect, useMemo, useState } from 'react'
import {
  academicId,
  academicText,
  deleteAcademicRecord,
  listAcademicEntity,
  listAdminTeacherAccounts,
  setAcademicActive,
  setGroupActive,
} from '../api/adminAcademic'
import type { AcademicRecord, AcademicCollection } from '../api/adminAcademic'
import { academicEntities } from '../api/adminAcademicConfig'
import type { AcademicEntityKey } from '../api/adminAcademicConfig'
import AdminAcademicEditor from './AdminAcademicEditor'
import AdminStudentAccount from './AdminStudentAccount'
import { animalByCode } from '../api/academicAnimals'
import { getSystemSettings } from '../api/adminSystem'
import './AdminAcademic.css'

type Props = { initialTab: 'groups' | 'students' }
type Editor = { mode: 'create' | 'edit'; id: number | null; preset?: Record<string, string | boolean> } | null
const tabs: AcademicEntityKey[] = ['groups', 'students', 'enrollments', 'assignments']
const columns: Record<AcademicEntityKey, { key: string; title: string }[]> = {
  groups: [
    { key: 'name', title: 'Nombre' },
    { key: 'academic_year', title: 'Curso académico' },
    { key: 'is_active', title: 'Estado' },
  ],
  students: [
    { key: 'first_name', title: 'Nombre' },
    { key: 'last_name', title: 'Apellidos' },
    { key: 'nia', title: 'NIA' },
    { key: 'user_id', title: 'Cuenta' },
  ],
  enrollments: [
    { key: 'student_id', title: 'Alumno/a (ID)' },
    { key: 'group_id', title: 'Grupo (ID)' },
    { key: 'alias', title: 'Alias' },
    { key: 'initial_karma', title: 'Karma inicial' },
    { key: 'is_active', title: 'Estado' },
  ],
  assignments: [
    { key: 'teacher_user_id', title: 'Profesor/a (ID)' },
    { key: 'group_id', title: 'Grupo (ID)' },
    { key: 'is_active', title: 'Estado' },
  ],
}

function displayValue(record: AcademicRecord, field: string): string {
  const value = record[field]
  if (value === null || value === undefined || value === '') return '—'
  if (value === true) return 'Activo'
  if (value === false) return 'Inactivo'
  return typeof value === 'string' || typeof value === 'number' ? String(value) : '—'
}

function matching(record: AcademicRecord, term: string): boolean {
  if (!term) return true
  return [record.id, record.name, record.academic_year, record.first_name, record.last_name,
    record.nia, record.alias, record.student_id, record.group_id, record.teacher_user_id]
    .some((value) => (typeof value === 'string' || typeof value === 'number') &&
      String(value).toLocaleLowerCase('ca').includes(term))
}

/**
 * Consulta de grupos, alumnado, matrículas y asignaciones docentes.
 * initialTab fija la vista de entrada. Filtra la colección cargada, abre la ficha de la fila
 * seleccionada y coordina las altas, ediciones, vinculaciones y cambios de estado. Una operación
 * confirmada provoca una nueva consulta.
 */
export default function AdminAcademic({ initialTab }: Props) {
  const [tab, setTab] = useState<AcademicEntityKey>(initialTab)
  const [records, setRecords] = useState<AcademicCollection | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [notice, setNotice] = useState<string | null>(null)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState<'all' | 'active' | 'inactive'>('all')
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [linkingId, setLinkingId] = useState<number | null>(null)
  const [editing, setEditing] = useState<Editor>(null)
  const [pendingToggle, setPendingToggle] = useState<number | null>(null)
  const [pendingDelete, setPendingDelete] = useState<AcademicRecord | null>(null)
  const [busy, setBusy] = useState(false)
  const [revision, setRevision] = useState(0)
  const [relatedNames, setRelatedNames] = useState<Record<string, Record<number, string>>>({})

  useEffect(() => { setTab(initialTab) }, [initialTab])

  useEffect(() => {
    let active = true
    setLoading(true)
    setRecords(null)
    setError(null)
    const selected = academicEntities[tab]
    if (!selected.listPath) {
      setLoading(false)
      return () => { active = false }
    }
    void listAcademicEntity(tab).then((result) => {
      if (active) setRecords(result)
    }).catch((cause) => {
      if (active) setError(cause instanceof Error ? cause.message : 'No se han podido recuperar los datos.')
    }).finally(() => {
      if (active) setLoading(false)
    })
    return () => { active = false }
  }, [tab, revision])

  // Los nombres sirven de referencia visual. Si las consultas GET relacionadas están paginadas,
  // siempre conservamos y mostramos el ID numérico como identificador.
  useEffect(() => {
    let active = true
    if (tab !== 'enrollments' && tab !== 'assignments') {
      setRelatedNames({})
      return () => { active = false }
    }
    void (async () => {
      const groups = await listAcademicEntity('groups').catch(() => null)
      const students = tab === 'enrollments'
        ? await listAcademicEntity('students').catch(() => null) : null
      const users = tab === 'assignments'
        ? await listAdminTeacherAccounts().catch(() => null) : null
      if (!active) return
      const maps: Record<string, Record<number, string>> = {
        group_id: {}, student_id: {}, teacher_user_id: {},
      }
      for (const row of groups?.items ?? []) {
        const id = academicId(row)
        if (id !== null) maps.group_id[id] = academicText(row, 'name') ?? `Grupo #${id}`
      }
      for (const row of students?.items ?? []) {
        const id = academicId(row)
        const name = [academicText(row, 'first_name'), academicText(row, 'last_name')].filter(Boolean).join(' ')
        if (id !== null) maps.student_id[id] = name || `Estudiante #${id}`
      }
      for (const row of users?.items ?? []) {
        const id = academicId(row)
        const name = [academicText(row, 'first_name'), academicText(row, 'last_name')].filter(Boolean).join(' ')
        if (id !== null) maps.teacher_user_id[id] = name || academicText(row, 'email') || `Usuario #${id}`
      }
      setRelatedNames(maps)
    })()
    return () => { active = false }
  }, [tab, revision])

  function displayAcademicValue(record: AcademicRecord, key: string): string {
    if (key === 'alias' && typeof record.alias === 'string') {
      const animal = animalByCode(record.alias)
      if (animal) return `${animal.label} (${record.alias})`
    }
    const id = record[key]
    if (typeof id === 'number' && relatedNames[key]?.[id]) {
      return `${relatedNames[key][id]} (#${id})`
    }
    return displayValue(record, key)
  }

  const config = academicEntities[tab]
  const filtered = useMemo(() => (records?.items ?? []).filter((record) => {
    if (!matching(record, search.trim().toLocaleLowerCase('ca'))) return false
    if (status === 'active' && record.is_active !== true) return false
    if (status === 'inactive' && record.is_active !== false) return false
    return true
  }), [records, search, status])
  const selected = records?.items.find((record) => academicId(record) === selectedId) ?? null
  const linkingStudent = records?.items.find((record) => academicId(record) === linkingId) ?? null
  const toggled = records?.items.find((record) => academicId(record) === pendingToggle) ?? null

  function switchTab(key: AcademicEntityKey) {
    if (busy || editing) return
    setTab(key)
    setLinkingId(null)
    setSearch('')
    setStatus('all')
    setSelectedId(null)
    setPendingToggle(null)
    setPendingDelete(null)
    setNotice(null)
  }

  function refresh(message?: string) {
    setLinkingId(null)
    setEditing(null)
    setSelectedId(null)
    setPendingToggle(null)
    setPendingDelete(null)
    setNotice(message ?? null)
    setRevision((previous) => previous + 1)
  }

  async function confirmToggle() {
    if (!toggled || busy || !config.canSetActive) return
    const id = academicId(toggled)
    if (id === null) return
    setBusy(true)
    setError(null)
    try {
      if (tab === 'groups') await setGroupActive(toggled)
      else if (tab === 'enrollments' || tab === 'assignments') await setAcademicActive(tab, toggled)
      else return
      refresh('Estado actualizado correctamente.')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'No se ha podido actualizar el estado.')
    } finally { setBusy(false) }
  }

  async function openCreateEditor() {
    if (tab !== 'groups') {
      setEditing({ mode: 'create', id: null })
      return
    }
    setBusy(true)
    try {
      const settings = await getSystemSettings()
      setEditing({ mode: 'create', id: null, preset: { academic_year: settings.current_academic_year } })
    } catch {
      setEditing({ mode: 'create', id: null })
      setError('No se pudo consultar el curso actual. Escríbelo manualmente.')
    } finally { setBusy(false) }
  }

  const deleteLabel = tab === 'assignments' ? 'Eliminar asignación' : 'Eliminar grupo'

  async function confirmDelete() {
    if ((tab !== 'groups' && tab !== 'assignments') || !pendingDelete || busy) return
    const id = academicId(pendingDelete)
    if (id === null) return
    setBusy(true)
    setError(null)
    try {
      await deleteAcademicRecord(tab, id)
      refresh(tab === 'groups' ? 'Grupo eliminado correctamente.' : 'Asignación eliminada correctamente.')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'No se ha podido eliminar el registro.')
    } finally { setBusy(false) }
  }

  return (
    <section className="admin-academic" aria-label="Gestión académica">
      <div className="academic-toolbar">
        <div>
          <h2>Gestión académica</h2>
          <p>Grupos, alumnado, matrículas y asignaciones docentes</p>
        </div>
        <button className="button-secondary" type="button" disabled={loading || busy || editing !== null}
          onClick={() => refresh()}>Actualizar</button>
      </div>
      <div className="academic-tabs" role="group" aria-label="Tipo de datos académicos">
        {tabs.map((key) => (
          <button key={key} type="button" aria-pressed={tab === key}
            className={tab === key ? 'academic-tab-selected' : 'button-secondary'}
            disabled={busy || editing !== null} onClick={() => switchTab(key)}>
            {academicEntities[key].name}
          </button>
        ))}
      </div>
      <div className="academic-toolbar">
        <div>
          <h3>{config.name}</h3>
          <p className="academic-hint">Los filtros solo se aplican a la página de registros cargada.</p>
        </div>
        {config.create && !editing && (
          <button type="button" disabled={loading || busy} onClick={() => void openCreateEditor()}>
            + Nuevo registro
          </button>
        )}
      </div>

      {notice && <p className="academic-notice" role="status">{notice}</p>}
      {error && <p className="error-message" role="alert">{error}</p>}
      {loading && <p role="status">Cargando datos...</p>}
      {!config.listPath && (
        <p className="groups-empty">El servidor aún no ofrece GET para {config.name.toLocaleLowerCase('ca')}. Esta sección estará disponible cuando se publique la consulta.</p>
      )}

      {editing && (editing.mode === 'create' ? config.create : config.edit) && (
        <AdminAcademicEditor
          key={`${tab}-${editing.mode}-${editing.id ?? 'new'}`}
          entityKey={tab}
          action={editing.mode}
          original={editing.id === null ? null : records?.items.find((row) => academicId(row) === editing.id) ?? null}
          preset={editing.preset}
          onCancel={() => setEditing(null)}
          onSuccess={(message) => refresh(message)}
        />
      )}

      {tab === 'students' && linkingId !== null && linkingStudent && (
        <AdminStudentAccount key={linkingId} studentId={linkingId}
          studentName={[academicText(linkingStudent, 'first_name'), academicText(linkingStudent, 'last_name')].filter(Boolean).join(' ') || `Alumno #${linkingId}`}
          currentUserId={typeof linkingStudent.user_id === 'number' ? linkingStudent.user_id : null}
          onClose={() => setLinkingId(null)} onSaved={(message) => refresh(message)} />
      )}
      {pendingToggle !== null && toggled && (
        <AppDialog className="academic-confirm" label="Confirmación del cambio de estado" busy={busy} onDismiss={() => setPendingToggle(null)}>
          {error && <p role="alert" className="error-message">{error}</p>}
          <p>¿Quieres {toggled.is_active === true ? 'desactivar' : 'activar'} el registro #{pendingToggle}? Se conservarán sus datos y su historial.</p>
          <div className="academic-toolbar">
            <button type="button" className="button-secondary" disabled={busy} onClick={() => setPendingToggle(null)}>Cancelar</button>
            <button type="button" disabled={busy} onClick={() => void confirmToggle()}>
              {busy ? 'Guardando...' : 'Confirmar cambio'}
            </button>
          </div>
        </AppDialog>
      )}

      {(tab === 'groups' || tab === 'assignments') && pendingDelete && (
        <AppDialog className="academic-confirm" label={deleteLabel} busy={busy} onDismiss={() => setPendingDelete(null)}>
          {error && <p role="alert" className="error-message">{error}</p>}
          {tab === 'groups' ? (
            <p>¿Eliminar definitivamente el grupo <strong>{displayValue(pendingDelete, 'name')}</strong> del curso {displayValue(pendingDelete, 'academic_year')}?</p>
          ) : (
            <p>¿Eliminar definitivamente la asignación de <strong>{displayValue(pendingDelete, 'teacher_name')}</strong> al grupo <strong>{displayValue(pendingDelete, 'group_name')}</strong> del curso {displayValue(pendingDelete, 'academic_year')}?</p>
          )}
          <div className="academic-toolbar">
            <button type="button" className="button-secondary" disabled={busy} onClick={() => setPendingDelete(null)}>Cancelar</button>
            <button type="button" disabled={busy} onClick={() => void confirmDelete()}>
              {busy ? 'Eliminando...' : deleteLabel}
            </button>
          </div>
        </AppDialog>
      )}

      {records && !loading && (
        <>
          <div className="academic-filters">
            <label htmlFor="academic-search">Buscar</label>
            <input id="academic-search" type="search" value={search} onChange={(event) => setSearch(event.target.value)}
              placeholder="Nombre, alias, NIA, curso o identificador" />
            {['groups', 'enrollments', 'assignments'].includes(tab) && (
              <>
                <label htmlFor="academic-active">Estado</label>
                <select id="academic-active" value={status} onChange={(event) => setStatus(event.target.value as typeof status)}>
                  <option value="all">Todos</option>
                  <option value="active">Activos</option>
                  <option value="inactive">Inactivos</option>
                </select>
              </>
            )}
          </div>
          <p className="academic-hint">{filtered.length} coincidencias de {records.items.length} registros cargados.
            {records.paginated && (records.total !== null ? ` Total declarado: ${records.total}.` : ' El servidor ha devuelto una página de datos.')}
          </p>
          <div className="academic-table-wrap">
            <table className="academic-table">
              <thead>
                <tr><th scope="col">ID</th>{columns[tab].map((column) => <th scope="col" key={column.key}>{column.title}</th>)}
                  <th scope="col">Acciones</th></tr>
              </thead>
              <tbody>
                {filtered.length === 0 && (
                  <tr><td colSpan={columns[tab].length + 2}>No hay registros que coincidan.</td></tr>
                )}
                {filtered.map((record, index) => {
                  const id = academicId(record)
                  return (
                    <tr key={id ?? `academic-${index}`}>
                      <td>{id ?? '—'}</td>
                      {columns[tab].map((column) => <td key={column.key}>{displayAcademicValue(record, column.key)}</td>)}
                      <td>
                        <div className="academic-row-actions">
                          {id !== null && (
                            <button type="button" className="button-secondary" disabled={busy || editing !== null}
                              onClick={() => setSelectedId((previous) => previous === id ? null : id)}>
                              {selectedId === id ? 'Cerrar' : 'Ver'}
                            </button>
                          )}
                          {id !== null && config.edit && (
                            <button type="button" disabled={busy || editing !== null}
                              onClick={() => { setPendingToggle(null); setEditing({ mode: 'edit', id }) }}>Editar</button>
                          )}
                          {id !== null && tab === 'students' && (
                            <button type="button" className="button-secondary" disabled={busy || editing !== null}
                              onClick={() => { setSelectedId(null); setPendingToggle(null); setLinkingId(id) }}>
                              Vincular cuenta
                            </button>
                          )}
                          {id !== null && tab === 'students' && academicEntities.enrollments.create && (
                            <button type="button" className="button-secondary" disabled={busy || editing !== null}
                              onClick={() => {
                                setPendingToggle(null)
                                setSelectedId(null)
                                setTab('enrollments')
                                setEditing({ mode: 'create', id: null, preset: { student_id: String(id) } })
                              }}>
                              Matricular
                            </button>
                          )}
                          {id !== null && tab === 'groups' && academicEntities.assignments.create && (
                            <button type="button" className="button-secondary" disabled={busy || editing !== null}
                              onClick={() => {
                                setPendingToggle(null)
                                setSelectedId(null)
                                setTab('assignments')
                                setEditing({ mode: 'create', id: null, preset: { group_id: String(id) } })
                              }}>
                              Asignar profesorado
                            </button>
                          )}
                          {id !== null && tab === 'groups' && academicEntities.enrollments.create && (
                            <button type="button" className="button-secondary" disabled={busy || editing !== null}
                              onClick={() => {
                                setPendingToggle(null)
                                setSelectedId(null)
                                setTab('enrollments')
                                setEditing({ mode: 'create', id: null, preset: { group_id: String(id) } })
                              }}>
                              Matricular alumnado
                            </button>
                          )}
                          {id !== null && (tab === 'groups' || tab === 'assignments') && record.can_delete === true && (
                            <button type="button" className="button-secondary" disabled={busy || editing !== null}
                              onClick={() => { setSelectedId(null); setPendingToggle(null); setError(null); setPendingDelete(record) }}>
                              {deleteLabel}
                            </button>
                          )}
                          {id !== null && config.canSetActive && typeof record.is_active === 'boolean' && (
                            <button type="button" className="button-secondary" disabled={busy || editing !== null}
                              onClick={() => { setSelectedId(null); setPendingToggle(id) }}>
                              {record.is_active === true ? 'Desactivar' : 'Activar'}
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
          {selected && (
            <AppDialog className="academic-detail" label={`Ficha del registro #${academicId(selected)}`} onDismiss={() => setSelectedId(null)}>
              <div className="academic-toolbar"><h3>Ficha del registro #{academicId(selected)}</h3>
                <button type="button" className="button-secondary" onClick={() => setSelectedId(null)}>Cerrar</button></div>
              <dl>{Object.entries(selected).filter(([key]) => !['password', 'password_hash', 'session_version', 'can_delete'].includes(key))
                .map(([key]) => <div key={key}><dt>{key}</dt><dd>{displayAcademicValue(selected, key)}</dd></div>)}</dl>
            </AppDialog>
          )}
        </>
      )}
    </section>
  )
}
