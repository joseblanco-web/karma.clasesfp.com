/** Consulta de grupos y clasificaciones según el rol y el modo de proyección. Comprueba el formato de la respuesta antes de entregarla a la vista. */
export type Role = 'ADMINISTRATOR' | 'TEACHER' | 'STUDENT'
export type RankingGroup = { id: number; name: string; academic_year: string }
export type RankingEntry = {
  position: number
  display_name: string
  alias: string
  points: number
  level_name: string | null
  visual_indicator: string | null
}
export type RankingData = {
  group: RankingGroup
  visibility: 'NOMINAL' | 'PSEUDONYMIZED'
  projector: boolean
  entries: RankingEntry[]
}

const ROOT = '/api/rankings'
const isObject = (x: unknown): x is Record<string, unknown> => x !== null && typeof x === 'object' && !Array.isArray(x)
const integer = (x: unknown): x is number => typeof x === 'number' && Number.isSafeInteger(x)

async function get(path: string, signal?: AbortSignal): Promise<unknown> {
  const response = await fetch(path, {
    credentials: 'same-origin',
    method: 'GET',
    headers: { Accept: 'application/json' },
    cache: 'no-store',
    signal,
  })
  let body: unknown = null
  if ((response.headers.get('content-type') ?? '').includes('application/json')) {
    body = await response.json()
  }
  if (!response.ok) {
    const detail = isObject(body) && typeof body.detail === 'string'
      ? body.detail : `No se puede consultar la clasificación (HTTP ${response.status}).`
    throw new Error(detail)
  }
  return body
}

function group(value: unknown): RankingGroup {
  if (!isObject(value) || !integer(value.id) || typeof value.name !== 'string' ||
      typeof value.academic_year !== 'string') throw new Error('El grupo tiene un formato desconocido.')
  return { id: value.id, name: value.name, academic_year: value.academic_year }
}

function parseRanking(data: unknown, requiresAlias: boolean): RankingData {
  if (!isObject(data) || !Array.isArray(data.entries) ||
      (data.visibility !== 'NOMINAL' && data.visibility !== 'PSEUDONYMIZED') ||
      typeof data.projector !== 'boolean') throw new Error('La respuesta de la clasificación no es válida.')
  // Protección visual adicional: las vistas del alumnado y del proyector ocultan los datos nominales.
  if (requiresAlias && data.visibility !== 'PSEUDONYMIZED') {
    throw new Error('La respuesta no cumple la seudonimización requerida.')
  }
  const entries: RankingEntry[] = data.entries.map((item: unknown) => {
    if (!isObject(item) || !integer(item.position) || item.position < 1 ||
        !integer(item.points) || typeof item.display_name !== 'string' ||
        typeof item.alias !== 'string' ||
        !(typeof item.level_name === 'string' || item.level_name === null) ||
        !(typeof item.visual_indicator === 'string' || item.visual_indicator === null)) {
      throw new Error('Un registro de la clasificación tiene un formato inesperado.')
    }
    if (requiresAlias && item.display_name !== item.alias) {
      throw new Error('La respuesta de la clasificación no utiliza los alias.')
    }
    return {
      position: item.position,
      display_name: item.display_name,
      alias: item.alias,
      points: item.points,
      level_name:
        typeof item.level_name === 'string'
          ? item.level_name
          : null,

      visual_indicator:
        typeof item.visual_indicator === 'string'
          ? item.visual_indicator
          : null,
    }
  })
  return { group: group(data.group), visibility: data.visibility,
    projector: data.projector, entries }
}

/** Recupera los grupos disponibles para consultar su clasificación. Admite cancelación mediante AbortSignal. */
export async function rankingGroups(signal?: AbortSignal): Promise<RankingGroup[]> {
  const data = await get(`${ROOT}/available-groups`, signal)
  if (!Array.isArray(data)) throw new Error('La lista de grupos tiene un formato no válido.')
  return data.map(group)
}

/** Consulta el grupo propio o el grupo seleccionado según el rol y adapta la respuesta al modo de visualización. */
export async function readRanking(
  role: Role, groupId: number | null, projector: boolean, signal?: AbortSignal,
): Promise<RankingData> {
  if (role === 'STUDENT') {
    if (projector) throw new Error('El modo proyector está reservado al profesorado.')
    return parseRanking(await get(`${ROOT}/my-group`, signal), true)
  }
  if (!integer(groupId) || groupId <= 0) throw new Error('Selecciona un grupo.')
  const suffix = projector ? '/projector' : ''
  return parseRanking(await get(`${ROOT}/groups/${groupId}${suffix}`, signal), projector)
}
