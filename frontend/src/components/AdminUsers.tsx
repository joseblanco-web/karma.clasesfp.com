import AppDialog from './AppDialog'
import { useEffect, useMemo, useState } from 'react'
import { getAdminUsers } from '../api/adminUsers'
import { adminUserActions } from '../api/adminUserActions'
import type { ActionName } from '../api/adminUserActions'
import AdminUserEditor from './AdminUserEditor'
import './AdminUsers.css'

type UserRecord = Record<string, unknown>
type UserCollection = { items: UserRecord[]; total: number | null; paginated: boolean }
type RoleFilter = 'ALL' | 'ADMINISTRATOR' | 'TEACHER' | 'STUDENT'
type StatusFilter = 'ALL' | 'ACTIVE' | 'INACTIVE'

function isRecord(value: unknown): value is UserRecord {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function getString(record: UserRecord, field: string): string | null {
  const value = record[field]
  return typeof value === 'string' && value.trim() ? value.trim() : null
}

function getId(record: UserRecord): number | null {
  const value = record.id
  return typeof value === 'number' && Number.isInteger(value) ? value : null
}

function parseUsers(value: unknown): UserCollection {
  if (Array.isArray(value)) {
    if (!value.every(isRecord)) throw new Error('La lista contiene registros desconocidos.')
    return { items: value, total: value.length, paginated: false }
  }

  if (isRecord(value)) {
    const list = [value.items, value.results, value.data].find(Array.isArray)
    if (Array.isArray(list) && list.every(isRecord)) {
      return {
        items: list,
        total: typeof value.total === 'number' && Number.isFinite(value.total)
          ? value.total
          : null,
        paginated: true,
      }
    }
  }
  throw new Error('El servidor ha devuelto una lista de usuarios con un formato desconocido.')
}

function roleLabel(role: string | null): string {
  switch (role) {
    case 'ADMINISTRATOR': return 'Administración'
    case 'TEACHER': return 'Profesorado'
    case 'STUDENT': return 'Alumnado'
    default: return 'Desconocido'
  }
}

function fullName(record: UserRecord): string {
  const name = [getString(record, 'first_name'), getString(record, 'last_name')]
    .filter(Boolean).join(' ')
  return name || 'Sin nombre registrado'
}

/**
 * Listado, filtros y ficha de cuentas de acceso.
 * Los filtros se aplican a las cuentas recibidas. currentUserId permite deshabilitar la
 * desactivación de la propia cuenta. La ficha abre el editor para las acciones disponibles y
 * actualiza la lista cuando termina la operación.
 */
export default function AdminUsers({ currentUserId }: { currentUserId?: number }) {
  const [collection, setCollection] = useState<UserCollection | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [search, setSearch] = useState('')
  const [roleFilter, setRoleFilter] = useState<RoleFilter>('ALL')
  const [statusFilter, setStatusFilter] = useState<StatusFilter>('ALL')
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [refresh, setRefresh] = useState(0)
  const [editing, setEditing] = useState<{ action: ActionName; userId: number | null } | null>(null)
  const [notice, setNotice] = useState<string | null>(null)

  useEffect(() => {
    let active = true

    async function loadUsers() {
      setLoading(true)
      setError(null)
      setCollection(null)
      try {
        const data = await getAdminUsers()
        if (active) setCollection(parseUsers(data))
      } catch (reason) {
        if (active) {
          setError(reason instanceof Error ? reason.message : 'No se han podido consultar las cuentas.')
        }
      } finally {
        if (active) setLoading(false)
      }
    }

    void loadUsers()
    return () => { active = false }
  }, [refresh])

  const filtered = useMemo(() => (collection?.items ?? []).filter((user) => {
    const role = getString(user, 'role')
    const active = user.is_active === true
    if (roleFilter !== 'ALL' && role !== roleFilter) return false
    if (statusFilter === 'ACTIVE' && !active) return false
    if (statusFilter === 'INACTIVE' && active) return false

    const term = search.trim().toLocaleLowerCase('ca')
    if (!term) return true
    return [fullName(user), getString(user, 'email'), getId(user)?.toString()]
      .some((value) => value?.toLocaleLowerCase('ca').includes(term))
  }), [collection, search, roleFilter, statusFilter])

  const selected = (collection?.items ?? []).find((user) => getId(user) === selectedId) ?? null
  const editedUser = (collection?.items ?? []).find((user) => getId(user) === editing?.userId) ?? null

  function completed(message: string) {
    setEditing(null)
    setSelectedId(null)
    setNotice(message)
    setRefresh((v) => v + 1)
  }

  return (
    <section className="admin-users" aria-label="Cuentas de usuario">
      <div className="admin-users-header">
        <div>
          <h2>Gestión de usuarios</h2>
          <p>Consulta y gestión de cuentas de usuario con permisos verificados por el servidor.</p>
        </div>
        <div className="admin-editor-actions">
          {adminUserActions.create && (
            <button type="button" disabled={loading || editing !== null}
              onClick={() => { setNotice(null); setEditing({ action: 'create', userId: null }) }}>
              + Nueva cuenta
            </button>
          )}
          <button type="button" className="button-secondary" onClick={() => setRefresh((v) => v + 1)} disabled={loading || editing !== null}>
            Actualizar
          </button>
        </div>
      </div>

      {loading && <p role="status">Cargando cuentas...</p>}
      {error && <p role="alert" className="error-message">{error}</p>}
      {notice && <p role="status" className="karma-register-success">{notice}</p>}

      {collection && !loading && (
        <>
          <div className="admin-users-stats">
            <div><span>Cuentas cargadas</span><strong>{collection.items.length}</strong></div>
            <div><span>Activos cargados</span><strong>{collection.items.filter((u) => u.is_active === true).length}</strong></div>
            <div><span>Inactivos cargados</span><strong>{collection.items.filter((u) => u.is_active === false).length}</strong></div>
          </div>
          <p className="admin-users-note">
            {collection.paginated
              ? `La API ha devuelto una página de cuentas${collection.total !== null ? ` (total declarado: ${collection.total})` : ''}.`
              : 'La lista contiene los registros devueltos por la API.'}
            {' '}Los filtros solo se aplican a los registros cargados.
          </p>

          <div className="admin-users-filters">
            <label htmlFor="admin-user-search">Buscar por nombre, correo o identificador</label>
            <input id="admin-user-search" type="search" value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Escribe para buscar..." />
            <label htmlFor="admin-user-role">Rol</label>
            <select id="admin-user-role" value={roleFilter} onChange={(event) => setRoleFilter(event.target.value as RoleFilter)}>
              <option value="ALL">Todos</option>
              <option value="ADMINISTRATOR">Administración</option>
              <option value="TEACHER">Profesorado</option>
              <option value="STUDENT">Alumnado</option>
            </select>
            <label htmlFor="admin-user-status">Estado</label>
            <select id="admin-user-status" value={statusFilter} onChange={(event) => setStatusFilter(event.target.value as StatusFilter)}>
              <option value="ALL">Todos</option>
              <option value="ACTIVE">Activos</option>
              <option value="INACTIVE">Inactivos</option>
            </select>
          </div>

          <p className="admin-users-note">{filtered.length} coincidencias de las {collection.items.length} cuentas cargadas.</p>
          {filtered.length === 0 ? (
            <p className="groups-empty">Ninguna cuenta coincide con los filtros.</p>
          ) : (
            <div className="admin-users-table-scroll">
              <table className="admin-users-table">
                <thead>
                  <tr><th scope="col">Identificador</th><th scope="col">Nombre y correo</th><th scope="col">Rol</th><th scope="col">Estado</th><th scope="col">Contraseña</th><th scope="col">Acción</th></tr>
                </thead>
                <tbody>
                  {filtered.map((user, index) => {
                    const id = getId(user)
                    return (
                      <tr key={id ?? `row-${index}`}>
                        <td>{id ?? '—'}</td>
                        <td><strong>{fullName(user)}</strong><small>{getString(user, 'email') ?? '—'}</small></td>
                        <td>{roleLabel(getString(user, 'role'))}</td>
                        <td>{user.is_active === true ? 'Activo' : user.is_active === false ? 'Inactivo' : 'No disponible'}</td>
                        <td>{user.must_change_password === true ? 'Cambio obligatorio' : user.must_change_password === false ? 'Correcta' : 'No disponible'}</td>
                        <td>
                          {id !== null && (
                            <button type="button" className="button-secondary" disabled={editing !== null} onClick={() => setSelectedId((previous) => previous === id ? null : id)}>
                              {selectedId === id ? 'Cerrar ficha' : 'Ver ficha'}
                            </button>
                          )}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )}

          {selected && (
            <AppDialog className="admin-users-detail" label={`Ficha de la cuenta #${getId(selected)}`} onDismiss={() => setSelectedId(null)}>
              <div className="admin-users-header">
                <h3>Ficha de la cuenta #{getId(selected)}</h3>
                <button type="button" className="button-secondary" onClick={() => setSelectedId(null)}>Cerrar</button>
              </div>
              <dl>
                <div><dt>Nombre</dt><dd>{fullName(selected)}</dd></div>
                <div><dt>Correo electrónico</dt><dd>{getString(selected, 'email') ?? '—'}</dd></div>
                <div><dt>Rol</dt><dd>{roleLabel(getString(selected, 'role'))}</dd></div>
                <div><dt>Estado</dt><dd>{selected.is_active === true ? 'Activo' : selected.is_active === false ? 'Inactivo' : 'No disponible'}</dd></div>
                <div><dt>Cambio de contraseña</dt><dd>{selected.must_change_password === true ? 'Obligatorio' : selected.must_change_password === false ? 'No requerido' : 'No disponible'}</dd></div>
              </dl>
              <div className="admin-editor-actions admin-users-details-actions">
                {adminUserActions.edit && (
                  <button type="button" disabled={editing !== null}
                    onClick={() => { setNotice(null); setEditing({ action: 'edit', userId: getId(selected) }) }}>
                    Editar cuenta
                  </button>
                )}
                {selected.is_active === true && adminUserActions.deactivate && (
                  <button type="button" className="button-danger" disabled={editing !== null || getId(selected) === currentUserId}
                    title={getId(selected) === currentUserId ? 'No puedes desactivar tu propia cuenta' : undefined}
                    onClick={() => { setNotice(null); setEditing({ action: 'deactivate', userId: getId(selected) }) }}>
                    Desactivar
                  </button>
                )}
                {selected.is_active === false && adminUserActions.activate && (
                  <button type="button" disabled={editing !== null}
                    onClick={() => { setNotice(null); setEditing({ action: 'activate', userId: getId(selected) }) }}>
                    Activar
                  </button>
                )}
                {adminUserActions.reset && (
                  <button type="button" className="button-secondary" disabled={editing !== null}
                    onClick={() => { setNotice(null); setEditing({ action: 'reset', userId: getId(selected) }) }}>
                    Restablecer contraseña
                  </button>
                )}
              </div>
            </AppDialog>
          )}
        </>
      )}
      {editing && (
        <AdminUserEditor
          key={`${editing.action}-${editing.userId ?? 'new'}`}
          action={editing.action}
          user={editedUser}
          onCancel={() => setEditing(null)}
          onSuccess={completed}
        />
      )}
    </section>
  )
}
