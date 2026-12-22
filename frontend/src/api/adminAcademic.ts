/** Acceso a grupos, estudiantes, matrículas y asignaciones docentes. Normaliza los listados y prepara el estado esperado para las operaciones que lo admiten. */
import { PilotRequestError } from '../i18n'
import type { AcademicAction, AcademicEntityKey } from './adminAcademicConfig'
import { academicEntities } from './adminAcademicConfig'

export type AcademicRecord = Record<string, unknown>
export type AcademicCollection = { items: AcademicRecord[]; total: number | null; paginated: boolean }

/** Comprueba que el valor sea un objeto distinto de null y de un array. */
export function isRecord(value: unknown): value is AcademicRecord {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

/** Convierte una lista o una respuesta paginada al formato común de gestión académica. */
export function parseAcademicCollection(data: unknown): AcademicCollection {
  if (Array.isArray(data) && data.every(isRecord)) {
    return { items: data, total: data.length, paginated: false }
  }
  if (isRecord(data)) {
    const items = [data.items, data.results, data.data].find(Array.isArray)
    if (Array.isArray(items) && items.every(isRecord)) {
      const total = typeof data.total === 'number' && Number.isFinite(data.total) ? data.total : null
      return { items, total, paginated: true }
    }
  }
  throw new Error('La API ha devuelto un formato de lista desconocido.')
}

function errorMessage(data: unknown, fallback: string): string {
  if (isRecord(data)) {
    if (isRecord(data.error) && typeof data.error.message === 'string') return data.error.message
    if (typeof data.detail === 'string') return data.detail
    if (isRecord(data.detail) && typeof data.detail.message === 'string') return data.detail.message
    if (Array.isArray(data.detail)) {
      const errors = data.detail.map((entry: unknown) =>
        isRecord(entry) && typeof entry.msg === 'string' ? entry.msg : '',
      ).filter(Boolean).join('; ')
      if (errors) return errors
    }
  }
  return fallback
}

// La comprobación de permisos en el cliente orienta la interfaz. El servidor siempre valida el rol.
const allowedPath = /^\/api\/admin\/(?:groups|students|enrollments|teaching-assignments|teaching_assignments|users)(?:\/\d+)?(?:\/(?:activate|deactivate))?$/

async function request(path: string, method: 'GET' | 'POST' | 'PATCH' | 'PUT' | 'DELETE', body?: AcademicRecord): Promise<unknown> {
  if (!allowedPath.test(path)) throw new Error('Ruta no autorizada para el cliente académico.')
  const response = await fetch(path, {
    method,
    credentials: 'same-origin',
    headers: method === 'GET' ? undefined : {
      'Content-Type': 'application/json',
      'X-Karma-Request': '1',
    },
    body: method === 'GET' || method === 'DELETE' ? undefined : JSON.stringify(body ?? {}),
  })
  if (response.status === 204) return null
  const type = response.headers.get('content-type') ?? ''
  const value: unknown = type.includes('application/json') ? await response.json() : null
  if (!response.ok) {
    const error = isRecord(value) && isRecord(value.error) ? value.error : null
    const code = error?.code
    const fields = error?.fields
    const invalidYear = Array.isArray(fields) && fields.some(field =>
      isRecord(field) && typeof field.field === 'string' && field.field.endsWith('academic_year'))
    const key = invalidYear ? 'invalid_year'
      : response.status === 401 ? 'session_expired'
      : response.status === 403 ? 'not_authorized'
      : typeof code === 'string' ? 'error_' + code : undefined
    throw new PilotRequestError(errorMessage(value, 'No se ha podido guardar el registro.'), key)
  }
  return value
}

/** Consulta la ruta configurada para la entidad y normaliza su colección. */
export async function listAcademicEntity(key: AcademicEntityKey): Promise<AcademicCollection> {
  const path = academicEntities[key].listPath
  if (!path) throw new Error('La API no ofrece esta consulta administrativa.')
  return parseAcademicCollection(await request(path, 'GET'))
}

/** Consulta el listado administrativo de usuarios que utiliza el selector de docentes. */
export async function listAdminTeacherAccounts(): Promise<AcademicCollection> {
  return parseAcademicCollection(await request('/api/admin/users', 'GET'))
}

/** Envía el alta o la edición configurada. En las ediciones que lo requieren incluye el estado original junto con los cambios. */
export async function mutateAcademicEntity(action: AcademicAction, id: number | null, payload: AcademicRecord, original?: AcademicRecord | null): Promise<unknown> {
  const hasParam = /\{[a-zA-Z_][\w]*\}/.test(action.path)
  if (hasParam && (id === null || !Number.isSafeInteger(id) || id < 1)) {
    throw new Error('Identificador de registro no válido.')
  }
  const target = hasParam ? action.path.replace(/\{[^}]+\}/, String(id)) : action.path
  if (/[{}]/.test(target)) throw new Error('La ruta contiene parámetros pendientes.')
  if (action.method === 'PATCH') {
    if (action.path.includes('/groups/')) return request(target, action.method, payload)
    if (!original) throw new Error('Falta el estado original del registro.')
    const fields = action.path.includes('/students/')
      ? ['id', 'first_name', 'last_name', 'nia', 'user_id']
      : ['id', 'student_id', 'group_id', 'alias', 'initial_karma', 'is_active']
    return request(target, action.method, { expected: originalState(original, fields), changes: payload })
  }
  return request(target, action.method, payload)
}

function originalState(record: AcademicRecord, fields: string[]): AcademicRecord {
  const snapshot: AcademicRecord = {}
  for (const field of fields) {
    if (!(field in record)) throw new Error(`Falta el campo original «${field}». Actualiza la página.`)
    snapshot[field] = record[field]
  }
  return snapshot
}

/** Solicita activar o desactivar una matrícula o asignación a partir del estado mostrado. */
export async function setAcademicActive(entity: 'enrollments' | 'assignments', row: AcademicRecord): Promise<unknown> {
  const id = academicId(row)
  if (id === null || typeof row.is_active !== 'boolean') throw new Error('Registro incorrecto.')
  const path = entity === 'enrollments' ? `/api/admin/enrollments/${id}` : `/api/admin/teaching-assignments/${id}`
  const expected = entity === 'enrollments'
    ? originalState(row, ['id', 'student_id', 'group_id', 'alias', 'initial_karma', 'is_active'])
    : originalState(row, ['id', 'teacher_user_id', 'group_id', 'is_active'])
  // Las rutas de cambio de estado usan operaciones POST específicas.
  return request(`${path}/${row.is_active ? 'deactivate' : 'activate'}`, 'POST', { expected })
}

/** Devuelve el identificador si es un entero seguro positivo, o null en otro caso. */
export function academicId(item: AcademicRecord): number | null {
  return typeof item.id === 'number' && Number.isSafeInteger(item.id) && item.id > 0 ? item.id : null
}

/** Extrae texto sin espacios exteriores y devuelve null si el campo está vacío o no es texto. */
export function academicText(item: AcademicRecord, key: string): string | null {
  const v = item[key]
  return typeof v === 'string' && v.trim().length > 0 ? v.trim() : null
}


/** Solicita el cambio de estado del grupo con los valores esperados de la ficha. */
export async function setGroupActive(row: AcademicRecord): Promise<unknown> {
  const id = academicId(row)
  if (id === null || typeof row.is_active !== 'boolean') throw new Error('Grupo incorrecto.')
  const action = row.is_active ? 'deactivate' : 'activate'
  return request(`/api/admin/groups/${id}/${action}`, 'POST', {
    expected_active: row.is_active,
  })
}


/** Elimina un grupo o una asignación cuando el servidor confirma que es admisible. */
export async function deleteAcademicRecord(entity: 'groups' | 'assignments', id: number): Promise<void> {
  if (!Number.isSafeInteger(id) || id < 1) throw new Error('Identificador incorrecto.')
  await request(`/api/admin/${entity === 'groups' ? 'groups' : 'teaching-assignments'}/${id}`, 'DELETE')
}
