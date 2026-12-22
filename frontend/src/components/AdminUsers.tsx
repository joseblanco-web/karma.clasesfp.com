import { usePilotTranslation } from '../i18n'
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
  const { t, label, formatError } = usePilotTranslation()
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
    <section className="admin-users" aria-label={t('user_accounts')}>
      <div className="admin-users-header">
        <div>
          <h2>{t('user_management')}</h2>
          <p>{t('user_intro')}</p>
        </div>
        <div className="admin-editor-actions">
          {adminUserActions.create && (
            <button type="button" disabled={loading || editing !== null}
              onClick={() => { setNotice(null); setEditing({ action: 'create', userId: null }) }}>
              {t('user_add')}
            </button>
          )}
          <button type="button" className="button-secondary" onClick={() => setRefresh((v) => v + 1)} disabled={loading || editing !== null}>
            {t('reload')}
          </button>
        </div>
      </div>

      {loading && <p role="status">{t('user_loading')}</p>}
      {error && <p role="alert" className="error-message">{formatError(error)}</p>}
      {notice && <p role="status" className="karma-register-success">{label(notice)}</p>}

      {collection && !loading && (
        <>
          <div className="admin-users-stats">
            <div><span>{t('user_loaded')}</span><strong>{collection.items.length}</strong></div>
            <div><span>{t('user_active')}</span><strong>{collection.items.filter((u) => u.is_active === true).length}</strong></div>
            <div><span>{t('user_inactive')}</span><strong>{collection.items.filter((u) => u.is_active === false).length}</strong></div>
          </div>
          <p className="admin-users-note">
            {collection.paginated
              ? collection.total === null ? t('user_page') : t('user_page_total', { total: collection.total })
              : t('user_rows')}
            {' '}{t('user_rows_filter')}
          </p>

          <div className="admin-users-filters">
            <label htmlFor="admin-user-search">{t('user_filter')}</label>
            <input id="admin-user-search" type="search" value={search} onChange={(event) => setSearch(event.target.value)} placeholder={t('user_placeholder')} />
            <label htmlFor="admin-user-role">Rol</label>
            <select id="admin-user-role" value={roleFilter} onChange={(event) => setRoleFilter(event.target.value as RoleFilter)}>
              <option value="ALL">{t('all')}</option>
              <option value="ADMINISTRATOR">{t('administration')}</option>
              <option value="TEACHER">{t('teachers')}</option>
              <option value="STUDENT">{t('students')}</option>
            </select>
            <label htmlFor="admin-user-status">{t('status')}</label>
            <select id="admin-user-status" value={statusFilter} onChange={(event) => setStatusFilter(event.target.value as StatusFilter)}>
              <option value="ALL">{t('all')}</option>
              <option value="ACTIVE">{t('actives')}</option>
              <option value="INACTIVE">{t('inactives')}</option>
            </select>
          </div>

          <p className="admin-users-note">{t('matched_records', { matches: t('matches', { count: filtered.length }), loaded: t('loaded_accounts', { count: collection.items.length }) })}</p>
          {filtered.length === 0 ? (
            <p className="groups-empty">{t('user_no_rows')}</p>
          ) : (
            <div className="admin-users-table-scroll">
              <table className="admin-users-table">
                <thead>
                  <tr><th scope="col">{t('identifier')}</th><th scope="col">{t('name_email')}</th><th scope="col">Rol</th><th scope="col">{t('status')}</th><th scope="col">{t('password')}</th><th scope="col">{t('reports_action')}</th></tr>
                </thead>
                <tbody>
                  {filtered.map((user, index) => {
                    const id = getId(user)
                    return (
                      <tr key={id ?? `row-${index}`}>
                        <td>{id ?? '—'}</td>
                        <td><strong>{fullName(user)}</strong><small>{getString(user, 'email') ?? '—'}</small></td>
                        <td>{label(roleLabel(getString(user, 'role')))}</td>
                        <td>{label(user.is_active === true ? 'Activo' : user.is_active === false ? 'Inactivo' : 'No disponible')}</td>
                        <td>{label(user.must_change_password === true ? 'Cambio obligatorio' : user.must_change_password === false ? 'Correcta' : 'No disponible')}</td>
                        <td>
                          {id !== null && (
                            <button type="button" className="button-secondary" disabled={editing !== null} onClick={() => setSelectedId((previous) => previous === id ? null : id)}>
                              {label(selectedId === id ? 'Cerrar ficha' : 'Ver ficha')}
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
            <AppDialog className="admin-users-detail" label={t('user_detail', { id: getId(selected) })} onDismiss={() => setSelectedId(null)}>
              <div className="admin-users-header">
                <h3>{t('user_detail', { id: getId(selected) })}</h3>
                <button type="button" className="button-secondary" onClick={() => setSelectedId(null)}>{t('close')}</button>
              </div>
              <dl>
                <div><dt>{t('name')}</dt><dd>{fullName(selected)}</dd></div>
                <div><dt>{t('email')}</dt><dd>{getString(selected, 'email') ?? '—'}</dd></div>
                <div><dt>Rol</dt><dd>{label(roleLabel(getString(selected, 'role')))}</dd></div>
                <div><dt>{t('status')}</dt><dd>{label(selected.is_active === true ? 'Activo' : selected.is_active === false ? 'Inactivo' : 'No disponible')}</dd></div>
                <div><dt>{t('password_change')}</dt><dd>{label(selected.must_change_password === true ? 'Obligatorio' : selected.must_change_password === false ? 'No requerido' : 'No disponible')}</dd></div>
              </dl>
              <div className="admin-editor-actions admin-users-details-actions">
                {adminUserActions.edit && (
                  <button type="button" disabled={editing !== null}
                    onClick={() => { setNotice(null); setEditing({ action: 'edit', userId: getId(selected) }) }}>
                    {t('edit_account')}
                  </button>
                )}
                {selected.is_active === true && adminUserActions.deactivate && (
                  <button type="button" className="button-danger" disabled={editing !== null || getId(selected) === currentUserId}
                    title={getId(selected) === currentUserId ? t('lock_self') : undefined}
                    onClick={() => { setNotice(null); setEditing({ action: 'deactivate', userId: getId(selected) }) }}>
                    {t('deactivate')}
                  </button>
                )}
                {selected.is_active === false && adminUserActions.activate && (
                  <button type="button" disabled={editing !== null}
                    onClick={() => { setNotice(null); setEditing({ action: 'activate', userId: getId(selected) }) }}>
                    {t('activate')}
                  </button>
                )}
                {adminUserActions.reset && (
                  <button type="button" className="button-secondary" disabled={editing !== null}
                    onClick={() => { setNotice(null); setEditing({ action: 'reset', userId: getId(selected) }) }}>
                    {t('reset_password')}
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
