/** Consulta y modificación de conductas y niveles. El editor de intervalos envía el conjunto de cambios en una sola petición. */
import { adminCatalogs } from './adminCatalogConfig'
import type { CatalogKey, CatalogAction } from './adminCatalogConfig'

export type CatalogRecord = Record<string, unknown>
export type CatalogCollection = { items: CatalogRecord[]; total: number | null; paginated: boolean }

/** Comprueba que el valor sea un objeto distinto de null y de un array. */
export function isRecord(item: unknown): item is CatalogRecord {
  return typeof item === 'object' && item !== null && !Array.isArray(item)
}
/** Extrae un identificador entero seguro positivo o devuelve null. */
export function recordId(item: CatalogRecord): number | null {
  return typeof item.id === 'number' && Number.isSafeInteger(item.id) && item.id > 0 ? item.id : null
}
/** Normaliza listas simples y colecciones paginadas del catálogo. */
export function parseCollection(value: unknown): CatalogCollection {
  if (Array.isArray(value) && value.every(isRecord)) {
    return { items: value, total: value.length, paginated: false }
  }
  if (isRecord(value)) {
    const items = [value.items, value.results, value.data].find(Array.isArray)
    if (Array.isArray(items) && items.every(isRecord)) {
      return {
        items,
        total: typeof value.total === 'number' && Number.isFinite(value.total) ? value.total : null,
        paginated: true,
      }
    }
  }
  throw new Error('El formato de la lista recibida es desconocido.')
}
function getError(value: unknown, fallback: string): string {
  if (!isRecord(value)) return fallback
  if (isRecord(value.error) && typeof value.error.message === 'string') return value.error.message
  if (typeof value.detail === 'string') return value.detail
  if (isRecord(value.detail) && typeof value.detail.message === 'string') return value.detail.message
  if (Array.isArray(value.detail)) {
    const messages = value.detail.map((item) => isRecord(item) && typeof item.msg === 'string' ? item.msg : '').filter(Boolean)
    if (messages.length) return messages.join('; ')
  }
  return fallback
}

const safePath = /^\/api\/admin\/(?:behaviors|levels)(?:\/(?:\d+|intervals))?(?:\/(?:activate|deactivate))?$/
async function request(path: string, method: 'GET' | 'POST' | 'PUT' | 'PATCH', body?: CatalogRecord): Promise<unknown> {
  if (!safePath.test(path)) throw new Error('Ruta desconocida para el módulo de catálogos.')
  const response = await fetch(path, {
    method, credentials: 'same-origin',
    headers: method === 'GET' ? undefined : { 'Content-Type': 'application/json', 'X-Karma-Request': '1' },
    body: method === 'GET' ? undefined : JSON.stringify(body ?? {}),
  })
  const contentType = response.headers.get('content-type') ?? ''
  const data: unknown = contentType.includes('application/json') ? await response.json() : null
  if (!response.ok) throw new Error(getError(data, `Operación incompleta (HTTP ${response.status}).`))
  return data
}

/** Lee el catálogo seleccionado y adapta la respuesta al formato de colección. */
export async function listCatalog(key: CatalogKey): Promise<CatalogCollection> {
  const path = adminCatalogs[key].listPath
  if (!path) throw new Error('No se ha confirmado la consulta en OpenAPI.')
  return parseCollection(await request(path, 'GET'))
}
/** Ejecuta la operación configurada y adjunta los valores originales cuando la edición requiere comprobarlos. */
export async function mutateCatalog(action: CatalogAction, id: number | null, body: CatalogRecord, original?: CatalogRecord | null): Promise<unknown> {
  const needsId = /\{[a-zA-Z_][a-zA-Z0-9_]*\}/.test(action.path)
  if (needsId && (id === null || !Number.isSafeInteger(id) || id < 1)) {
    throw new Error('Identificador de registro incorrecto.')
  }
  const path = needsId ? action.path.replace(/\{[^}]+\}/, String(id)) : action.path
  if (/[{}]/.test(path)) throw new Error('La ruta contiene parámetros pendientes.')
  if (action.method === 'PATCH' && needsId) {
    if (!original) throw new Error('Falta el estado original para verificar el cambio.')
    const expected = action.path.includes('/behaviors/')
      ? snapshot(original, ['id', 'name', 'type', 'points', 'is_active'])
      : snapshot(original, ['id', 'name', 'description', 'min_points', 'max_points', 'visual_indicator', 'privileges'])
    return request(path, action.method, { expected, changes: body })
  }
  return request(path, action.method, body)
}

function snapshot(row: CatalogRecord, keys: string[]): CatalogRecord {
  const expected: CatalogRecord = {}
  for (const key of keys) {
    if (!(key in row)) throw new Error(`La lista no incluye el campo original «${key}». Actualiza los datos.`)
    expected[key] = row[key]
  }
  return expected
}

/** Cambia el estado de una conducta a partir de la fila que se está editando. */
export async function setBehaviorActive(row: CatalogRecord): Promise<unknown> {
  const id = recordId(row)
  if (id === null || typeof row.is_active !== 'boolean') throw new Error('Conducta incorrecta.')
  const target = row.is_active ? 'deactivate' : 'activate'
  return request(`/api/admin/behaviors/${id}/${target}`, 'POST', {
    expected: snapshot(row, ['id', 'name', 'type', 'points', 'is_active']),
  })
}


export type LevelIntervalData = { id: number; min_points: number | null; max_points: number | null }
export type LevelAdditionData = {
  name: string
  description: string | null
  min_points: number | null
  max_points: number | null
  visual_indicator: string
  privileges: string | null
}

/** Reconfiguración conjunta y atómica que permite incorporar nuevos niveles. */
/** Envía juntos los intervalos esperados, sus modificaciones y las altas. */
export async function updateLevelIntervals(
  expected: LevelIntervalData[],
  changes: LevelIntervalData[],
  additions: LevelAdditionData[],
): Promise<unknown> {
  return request('/api/admin/levels/intervals', 'PUT', { expected, changes, additions })
}
