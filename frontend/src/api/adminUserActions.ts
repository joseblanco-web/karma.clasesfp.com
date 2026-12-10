/** Define las acciones administrativas sobre cuentas y construye la petición asociada a la acción seleccionada. */
export type ActionName = 'create' | 'edit' | 'activate' | 'deactivate' | 'reset'
export type FieldSpec = {
  name: string
  label: string
  kind: 'text' | 'email' | 'password' | 'boolean' | 'select'
  required: boolean
  minLength?: number
  maxLength?: number
  options?: string[]
}
export type ActionSpec = {
  method: 'POST' | 'PATCH' | 'PUT'
  path: string
  fields: FieldSpec[]
  required: string[]
  fixed?: Record<string, string | number | boolean>
  bodyRequired: boolean
}
export const adminUserActions: Partial<Record<ActionName, ActionSpec>> = {
  "reset": {"method":"POST","path":"/api/admin/users/{user_id}/reset-password","fields":[],"required":[],"bodyRequired":true},
  "create": {
    "method": "POST",
    "path": "/api/admin/users",
    "fields": [
      {
        "name": "confirm_password",
        "label": "Confirma la contraseña",
        "kind": "password",
        "required": true,
        "minLength": 12,
        "maxLength": 128
      },
      {
        "name": "email",
        "label": "Correo electrónico",
        "kind": "email",
        "required": true,
        "maxLength": 254
      },
      {
        "name": "first_name",
        "label": "Nombre",
        "kind": "text",
        "required": false,
        "minLength": 1,
        "maxLength": 100
      },
      {
        "name": "last_name",
        "label": "Apellidos",
        "kind": "text",
        "required": false,
        "minLength": 1,
        "maxLength": 150
      },
      {
        "name": "password",
        "label": "Contraseña inicial",
        "kind": "password",
        "required": true,
        "minLength": 12,
        "maxLength": 128
      },
      {
        "name": "role",
        "label": "Rol",
        "kind": "select",
        "required": true,
        "options": [
          "TEACHER",
          "STUDENT"
        ]
      }
    ],
    "required": [
      "email",
      "role",
      "password",
      "confirm_password"
    ],
    "bodyRequired": true
  }
}

function extractError(value: unknown, fallback: string): string {
  if (typeof value !== 'object' || value === null) return fallback
  if ('error' in value && value.error !== null && typeof value.error === 'object' &&
    'message' in value.error && typeof value.error.message === 'string') {
    return value.error.message
  }
  if ('detail' in value) {
    if (typeof value.detail === 'string') return value.detail
    if (Array.isArray(value.detail)) {
      return value.detail
        .map((e: unknown) => e !== null && typeof e === 'object' && 'msg' in e ? String(e.msg) : '')
        .filter(Boolean).join('; ') || fallback
    }
  }
  return fallback
}

/** Envía la operación de cuenta con el método y la ruta de la acción seleccionada. */
export async function submitAdminUserAction(
  action: ActionSpec,
  userId: number | null,
  body: Record<string, unknown>,
): Promise<unknown> {
  if (!action.path.startsWith('/api/admin/users')) {
    throw new Error('Ruta administrativa no admitida.')
  }
  const hasParam = /\{[^{}]+\}/.test(action.path)
  if (hasParam && (userId === null || !Number.isSafeInteger(userId) || userId < 1)) {
    throw new Error('Identificador de cuenta no válido.')
  }
  const path = action.path.replace(/\{[^{}]+\}/g, String(userId))
  if (/\{[^{}]+\}/.test(path)) throw new Error('Ruta incompleta.')

  const response = await fetch(path, {
    method: action.method,
    credentials: 'same-origin',
    headers: {
      'Content-Type': 'application/json',
      'X-Karma-Request': '1',
    },
    body: action.bodyRequired ? JSON.stringify(action.path.endsWith('/reset-password') ? { expected_is_active: body.expected_is_active } : body) : undefined,
  })
  const contentType = response.headers.get('content-type') ?? ''
  const value: unknown = contentType.includes('application/json')
    ? await response.json()
    : null
  if (!response.ok) throw new Error(extractError(value, `Operación incompleta (HTTP ${response.status}).`))
  return value
}
