import AppDialog from './AppDialog'
import { useState } from 'react'
import type { FormEvent } from 'react'
import {
  adminUserActions,
  submitAdminUserAction,
} from '../api/adminUserActions'
import type { ActionName, ActionSpec, FieldSpec } from '../api/adminUserActions'

type UserRecord = Record<string, unknown>

type Props = {
  action: ActionName
  user: UserRecord | null
  onCancel: () => void
  onSuccess: (message: string) => void
}

const titles: Record<ActionName, string> = {
  create: 'Crear una cuenta',
  edit: 'Editar cuenta',
  activate: 'Activar cuenta',
  deactivate: 'Desactivar cuenta',
  reset: 'Restablecer la contraseña',
}

function idOf(user: UserRecord | null): number | null {
  const id = user?.id
  return typeof id === 'number' && Number.isSafeInteger(id) && id > 0 ? id : null
}

function initialValues(spec: ActionSpec, user: UserRecord | null): Record<string, string | boolean> {
  const initial: Record<string, string | boolean> = {}
  for (const field of spec.fields) {
    const original = user?.[field.name]
    initial[field.name] = field.kind === 'boolean'
      ? original === true
      : field.kind === 'password'
        ? ''
        : typeof original === 'string' ? original : ''
  }
  return initial
}

/**
 * Formulario para una acción administrativa sobre una cuenta.
 * action determina los campos y el método de la operación; user identifica la cuenta existente.
 * Si la respuesta incluye una contraseña temporal, la muestra en el diálogo para su entrega antes
 * de volver al listado.
 */
export default function AdminUserEditor({ action, user, onCancel, onSuccess }: Props) {
  const spec = adminUserActions[action]
  // key={...} en el componente padre reinicia el formulario para cada operación.
  const [values, setValues] = useState<Record<string, string | boolean>>(
    () => spec ? initialValues(spec, user) : {},
  )
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [resultSecret, setResultSecret] = useState<string | null>(null)
  const [finished, setFinished] = useState(false)

  if (!spec) return <p role="alert">Operación no disponible en el contrato OpenAPI.</p>

  const userId = idOf(user)
  const name = user ? [user.first_name, user.last_name].filter((x) => typeof x === 'string').join(' ') : ''
  const identity = name || (typeof user?.email === 'string' ? user.email : `#${userId}`)

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!spec || busy || finished) return
    setBusy(true)
    setError(null)
    try {
      const payload: Record<string, unknown> = { ...spec.fixed }
      if (action === 'reset') payload.expected_is_active = user?.is_active
      for (const field of spec.fields) {
        const value = values[field.name]
        if (field.kind === 'boolean') {
          if (typeof value === 'boolean') {
            if (action !== 'edit' || value !== user?.[field.name]) payload[field.name] = value
            if (action === 'create' || spec.method === 'PUT') payload[field.name] = value
          }
          continue
        }
        if (typeof value !== 'string') continue
        const clean = field.kind === 'password' ? value : value.trim()
        if (!clean && !field.required) continue
        if (action === 'edit' && spec?.method === 'PATCH' && clean === user?.[field.name]) continue
        payload[field.name] = clean
      }
      // En PATCH, solo generamos una entrada de auditoría si el usuario ha hecho cambios.
      if (action === 'edit' && spec?.method === 'PATCH' && Object.keys(payload).length === 0) {
        setError('No hay cambios que guardar.')
        return
      }
      for (const field of spec.fields) {
        if (!field.required) continue
        const value = payload[field.name]
        if (value === null || value === undefined || value === '') {
          // PATCH puede omitir los campos obligatorios del modelo que no hayan cambiado.
          if (action === 'edit' && spec?.method === 'PATCH') continue
          throw new Error(`Falta el campo obligatorio: ${field.label}.`)
        }
      }
      const response = await submitAdminUserAction(spec, userId, payload)
      // Las contraseñas temporales solo se muestran si la API las proporciona.
      // El listado, localStorage y los registros quedan libres de secretos.
      if (action === 'reset' || action === 'create') {
        const output = response && typeof response === 'object' && !Array.isArray(response)
          ? response as Record<string, unknown> : null
        const secret = output?.temporary_password ?? output?.initial_password
        if (typeof secret === 'string' && secret.length > 0) {
          setResultSecret(secret)
          setFinished(true)
          return
        }
      }
      setFinished(true)
      onSuccess(`Operación completada: ${titles[action].toLocaleLowerCase('ca')}.`)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Se ha producido un error inesperado.')
    } finally {
      setBusy(false)
    }
  }

  function renderField(field: FieldSpec) {
    const inputId = `admin-edit-${action}-${field.name}`
    const value = values[field.name]
    if (field.kind === 'boolean') {
      return (
        <label key={field.name} className="admin-editor-checkbox" htmlFor={inputId}>
          <input id={inputId} type="checkbox" checked={value === true} disabled={busy || finished}
            onChange={(event) => setValues((current) => ({ ...current, [field.name]: event.target.checked }))} />
          {field.label}
        </label>
      )
    }
    return (
      <div key={field.name} className="admin-editor-field">
        <label htmlFor={inputId}>{field.label}{field.required ? ' *' : ''}</label>
        {field.kind === 'select' ? (
          <select id={inputId} required={field.required} value={typeof value === 'string' ? value : ''}
            disabled={busy || finished}
            onChange={(event) => setValues((current) => ({ ...current, [field.name]: event.target.value }))}>
            <option value="">Selecciona una opción...</option>
            {field.options?.map((option) => <option key={option} value={option}>{option === 'TEACHER' ? 'Profesorado' : option === 'STUDENT' ? 'Alumnado' : option}</option>)}
          </select>
        ) : (
          <input id={inputId} type={field.kind} value={typeof value === 'string' ? value : ''}
            autoComplete={field.kind === 'password' ? 'new-password' : field.kind === 'email' ? 'email' : 'off'}
            required={field.required && !(action === 'edit' && spec?.method === 'PATCH')}
            minLength={field.minLength} maxLength={field.maxLength}
            disabled={busy || finished}
            onChange={(event) => setValues((current) => ({ ...current, [field.name]: event.target.value }))} />
        )}
      </div>
    )
  }

  return (
    <AppDialog className="admin-editor" label={titles[action]} busy={busy} onDismiss={onCancel}>
      <div className="admin-users-header">
        <div>
          <h3>{titles[action]}</h3>
          {user && <p>Cuenta: <strong>{identity}</strong></p>}
        </div>
        <button type="button" className="button-secondary" disabled={busy} onClick={onCancel}>Cerrar</button>
      </div>
      {action === 'deactivate' && (
        <p className="admin-editor-warning">¿Quieres desactivar esta cuenta? El usuario perderá el acceso a Karma FPGB.</p>
      )}
      {action === 'reset' && (
        <p className="admin-editor-warning">El restablecimiento puede invalidar las sesiones existentes. Confírmalo solo si es necesario.</p>
      )}
      {finished && resultSecret ? (
        <div className="admin-editor-secret" role="status">
          <p><strong>Operación completada.</strong> Contraseña temporal proporcionada por el servidor:</p>
          <output>{resultSecret}</output>
          <p>Muéstrala únicamente a la persona autorizada. No se guardará en el navegador.</p>
          <button type="button" onClick={() => onSuccess(`Operación completada: ${titles[action].toLocaleLowerCase('ca')}.`)}>He guardado la contraseña. Cerrar</button>
        </div>
      ) : (
        <form className="admin-editor-form" onSubmit={(event) => void submit(event)}>
          {spec.fields.filter((field) => field.kind !== 'password').map(renderField)}
          {spec.fields.some((field) => field.kind === 'password') && (
            <fieldset className="admin-password-group">
              <legend>Contraseñas</legend>
              <div className="admin-password-grid">
                {spec.fields.filter((field) => field.kind === 'password').map(renderField)}
              </div>
            </fieldset>
          )}
          {spec.fields.length === 0 && <p>Confirma esta operación administrativa sobre la cuenta seleccionada.</p>}
          {error && <p className="error-message" role="alert">{error}</p>}
          <div className="admin-editor-actions">
            <button type="button" className="button-secondary" disabled={busy} onClick={onCancel}>Cancelar</button>
            <button type="submit" disabled={busy || finished} className={action === 'deactivate' ? 'button-danger' : undefined}>
              {busy ? 'Guardando...' : titles[action]}
            </button>
          </div>
        </form>
      )}
    </AppDialog>
  )
}
