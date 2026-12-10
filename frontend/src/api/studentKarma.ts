/** Consultas de karma del estudiante autenticado. Adapta el resumen y las distintas formas del historial para las vistas del portal. */
import { studentKarmaConfig } from './studentKarmaConfig'

export type DataRow = Record<string, unknown>
export type HistoryPage = { items: DataRow[]; paginated: boolean; total: number | null; offset: number; limit: number }

/** Comprueba que el valor pueda leerse como una fila con campos por nombre. */
export function isRow(data: unknown): data is DataRow {
  return typeof data === 'object' && data !== null && !Array.isArray(data)
}
/** Devuelve el primer campo propio presente entre los nombres indicados. */
export function field(row: DataRow | null, ...names: string[]): unknown {
  if (!row) return undefined
  for (const name of names) {
    if (Object.prototype.hasOwnProperty.call(row, name)) return row[name]
  }
  return undefined
}
/** Devuelve el valor si es un entero seguro, o null en otro caso. */
export function num(value: unknown): number | null {
  return typeof value === 'number' && Number.isSafeInteger(value) ? value : null
}
/** Devuelve texto sin espacios exteriores, o null si falta contenido. */
export function str(value: unknown): string | null {
  return typeof value === 'string' && value.trim() ? value.trim() : null
}

// Solo rutas personales, sin identificadores ni parámetros de otros estudiantes.
const ALLOWED = /^\/api\/student\/(?:me(?:\/(?:karma-summary|karma|karma-transactions|transactions))?|karma-summary|my-karma|karma|dashboard|karma-transactions|transactions|my-transactions|karma-history)$/
async function fetchMine(path: string): Promise<unknown> {
  const url = new URL(path, window.location.origin)
  if (!ALLOWED.test(url.pathname) || (() => { let invalid = false; url.searchParams.forEach((_value, key) => { if (key !== 'offset' && key !== 'limit') invalid = true }); return invalid })()) throw new Error('Ruta de consulta personal no autorizada para el cliente.')
  const response = await fetch(path, { method: 'GET', credentials: 'same-origin', headers: { Accept: 'application/json' } })
  const contentType = response.headers.get('content-type') ?? ''
  const body: unknown = contentType.includes('application/json') ? await response.json() : null
  if (!response.ok) {
    let message = `No se puede consultar tu karma (HTTP ${response.status}).`
    if (isRow(body) && typeof body.detail === 'string') message = body.detail
    throw new Error(message)
  }
  return body
}

/** Lee el resumen personal e incorpora los campos del resumen anidado cuando existe. */
export async function fetchStudentSummary(): Promise<DataRow> {
  if (!studentKarmaConfig.summaryPath) throw new Error('El servidor aún no ofrece una consulta personal de karma compatible.')
  const response = await fetchMine(studentKarmaConfig.summaryPath)
  if (!isRow(response)) throw new Error('El resumen personal de karma tiene un formato desconocido.')
  const nested = field(response, 'karma_summary', 'summary')
  return isRow(nested) ? { ...response, ...nested } : response
}
/** Consulta el historial propio y normaliza los movimientos y sus datos de paginación. */
export async function fetchStudentHistory(offset = 0, limit = 25): Promise<HistoryPage> {
  if (!studentKarmaConfig.historyPath) throw new Error('La consulta del historial personal no está publicada en OpenAPI.')
  const path = `${studentKarmaConfig.historyPath}?offset=${offset}&limit=${limit}`
  const response = await fetchMine(path)
  if (Array.isArray(response) && response.every(isRow)) return { items: response, paginated: false, total: response.length, offset: 0, limit: response.length }
  if (isRow(response)) {
    const candidates = [response.items, response.results, response.data, response.transactions]
    const list = candidates.find(Array.isArray)
    if (Array.isArray(list) && list.every(isRow)) {
      return { items: list, paginated: response.paginated === true || (num(response.total) !== null && (num(response.total) ?? 0) > list.length), total: num(response.total), offset: num(response.offset) ?? offset, limit: num(response.limit) ?? limit }
    }
  }
  throw new Error('El servidor ha devuelto un historial con un formato desconocido.')
}
