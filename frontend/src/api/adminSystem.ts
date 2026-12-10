/** Lectura y edición de ajustes del sistema y descarga de la copia de seguridad desde el navegador. */
import { adminSystemConfig } from './adminSystemConfig'

type Data = Record<string, unknown>

function isObject(value: unknown): value is Data {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function errorMessage(value: unknown, fallback: string): string {
  if (!isObject(value)) return fallback
  if (typeof value.detail === 'string') return value.detail
  if (isObject(value.detail) && typeof value.detail.message === 'string') return value.detail.message
  if (isObject(value.error) && typeof value.error.message === 'string') return value.error.message
  return fallback
}

// Lista adicional de operaciones permitidas. El servidor comprueba los permisos.
function safeUrl(path: string) {
  if (!/^\/api\/admin\/(?:settings|system-settings)(?:\/current)?$/.test(path) &&
      !/^\/api\/admin\/(?:backup|backups\/download|backup\/download)$/.test(path)) {
    throw new Error('Ruta administrativa no autorizada para este módulo.')
  }
  return path
}

async function readJson(response: Response): Promise<unknown> {
  const type = response.headers.get('content-type') ?? ''
  return type.includes('application/json') ? response.json() : null
}

export type SystemSettings = {
  current_academic_year: string
  initial_karma: number
  ranking_mode: 'NOMINAL' | 'PSEUDONYMIZED' | 'DISABLED'
}

/** Consulta los ajustes y comprueba la estructura que necesita el formulario. */
export async function getSystemSettings(): Promise<SystemSettings> {
  const path = adminSystemConfig.settingsPath
  if (!path) throw new Error('La consulta de configuración no aparece en OpenAPI.')
  const res = await fetch(safeUrl(path), { credentials: 'same-origin', cache: 'no-store' })
  const data: unknown = await readJson(res)
  if (!res.ok) throw new Error(errorMessage(data, `No se ha podido consultar la configuración (HTTP ${res.status}).`))
  const candidate = isObject(data) && isObject(data.settings) ? data.settings : data
  if (!isObject(candidate) ||
      typeof candidate.current_academic_year !== 'string' ||
      typeof candidate.initial_karma !== 'number' ||
      !Number.isSafeInteger(candidate.initial_karma) ||
      (candidate.ranking_mode !== 'NOMINAL' && candidate.ranking_mode !== 'PSEUDONYMIZED' && candidate.ranking_mode !== 'DISABLED')) {
    throw new Error('La configuración recibida no contiene los campos esperados.')
  }
  return {
    current_academic_year: candidate.current_academic_year,
    initial_karma: candidate.initial_karma,
    ranking_mode: candidate.ranking_mode,
  }
}

/** Valida el karma inicial y la visibilidad de la clasificación antes de enviar los cambios. */
export async function updateSystemSettings(
  original: SystemSettings,
  edited: Pick<SystemSettings, 'initial_karma' | 'ranking_mode'>,
): Promise<void> {
  const action = adminSystemConfig.update
  if (!action) throw new Error('El servidor no ofrece una operación de configuración compatible.')
  if (!Number.isSafeInteger(edited.initial_karma) || edited.initial_karma < 0) {
    throw new Error('El karma inicial debe ser un entero no negativo.')
  }
  if (!['NOMINAL', 'PSEUDONYMIZED', 'DISABLED'].includes(edited.ranking_mode)) {
    throw new Error('Modo de clasificación no válido.')
  }
  const modified: Data = {}
  if (original.initial_karma !== edited.initial_karma) modified.initial_karma = edited.initial_karma
  if (original.ranking_mode !== edited.ranking_mode) modified.ranking_mode = edited.ranking_mode
  if (Object.keys(modified).length === 0) throw new Error('No hay cambios que guardar.')
  // PUT exige la representación completa. PATCH se limita a los campos que cambian,
  // pero también respeta los campos obligatorios del contrato que aquí no se pueden modificar.
  const existing: Data = { ...original }
  const body: Data = action.method === 'PUT' ? existing : { ...modified }
  if (action.method === 'PUT') Object.assign(body, modified)
  for (const field of action.required) {
    if (!(field in body)) body[field] = existing[field]
  }
  for (const key of Object.keys(body)) {
    if (!action.fields.includes(key)) delete body[key]
  }
  for (const field of action.required) {
    if (body[field] === undefined || body[field] === null) {
      throw new Error(`No se puede completar el campo obligatorio «${field}».`)
    }
  }
  // El servidor comprueba todos los valores de la instantánea antes de escribir.
  body.expected = original
  const res = await fetch(safeUrl(action.path), {
    method: action.method,
    credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json', 'X-Karma-Request': '1' },
    body: JSON.stringify(body),
  })
  const result = await readJson(res)
  if (!res.ok) throw new Error(errorMessage(result, `Error al guardar (HTTP ${res.status}).`))
}

/** Comprueba el tipo y el contenido de la respuesta antes de iniciar la descarga en el navegador. */
export async function downloadSystemBackup(): Promise<void> {
  const path = adminSystemConfig.backupPath
  if (!path) throw new Error('No hay ninguna copia de seguridad disponible para descargar.')
  const response = await fetch(safeUrl(path), { credentials: 'same-origin', cache: 'no-store' })
  if (!response.ok) {
    const result: unknown = await readJson(response)
    throw new Error(errorMessage(result, `No se ha podido descargar la copia (HTTP ${response.status}).`))
  }
  const type = response.headers.get('content-type') ?? ''
  if (type.includes('text/html') || type.includes('application/json')) {
    throw new Error('La respuesta no contiene un archivo de copia de seguridad reconocido.')
  }
  const blob = await response.blob()
  if (blob.size === 0) throw new Error('El servidor ha devuelto una copia vacía.')
  const header = response.headers.get('content-disposition') ?? ''
  const matched = /filename="?([A-Za-z0-9_.-]+)"?/i.exec(header)
  const name = matched?.[1] ?? (type.includes('zip') ? 'karma-fpgb-copia.zip' : 'karma-fpgb-copia.db')
  const objectUrl = URL.createObjectURL(blob)
  try {
    const link = document.createElement('a')
    link.href = objectUrl
    link.download = name
    document.body.appendChild(link)
    link.click()
    link.remove()
  } finally {
    // URL local temporal. El contenido permanece en el navegador.
    setTimeout(() => URL.revokeObjectURL(objectUrl), 10000)
  }
}
