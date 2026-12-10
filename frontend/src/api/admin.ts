/** Consultas paginadas de movimientos de karma, registros de auditoría y anulaciones para administración. */
import { api } from './client'
import { ApiRequestError } from './auth'

function extractError(value: unknown, fallback: string): string {
  if (typeof value !== 'object' || value === null) return fallback
  if ('error' in value && typeof value.error === 'object' && value.error !== null &&
      'message' in value.error && typeof value.error.message === 'string') {
    return value.error.message
  }
  if ('detail' in value && typeof value.detail === 'string') return value.detail
  return fallback
}

/**
 * Consultas globales de administración. Las rutas se declaran
 * en schema.d.ts, generado automáticamente a partir de FastAPI.
 * Aquí no se implementan operaciones de escritura.
 */
/** Consulta una página de movimientos con el desplazamiento y el límite indicados. */
export async function getAdminMovements() {
  const { data, error, response } = await api.GET('/api/admin/karma-transactions')
  if (!response.ok || !data) {
    throw new ApiRequestError(
      extractError(error, 'No se han podido consultar las anotaciones.'),
      response.status,
    )
  }
  return data
}

/** Recupera una página del registro de auditoría. */
export async function getAdminAuditLogs() {
  const { data, error, response } = await api.GET('/api/admin/audit-logs')
  if (!response.ok || !data) {
    throw new ApiRequestError(
      extractError(error, 'No se ha podido consultar la auditoría.'),
      response.status,
    )
  }
  return data
}

export type AdminMovementsResponse = Awaited<ReturnType<typeof getAdminMovements>>
export type AdminAuditResponse = Awaited<ReturnType<typeof getAdminAuditLogs>>


/** CU21: todas las anulaciones, filtradas y paginadas en el servidor. */
/** Recupera una página de anulaciones para su revisión administrativa. */
export async function getAdminCancellations(offset = 0, limit = 20) {
  const { data, error, response } = await api.GET('/api/admin/karma-transactions', {
    params: { query: { is_cancelled: true, offset, limit } },
  })
  if (!response.ok || !data) {
    throw new ApiRequestError(
      extractError(error, 'No se han podido consultar las anulaciones.'),
      response.status,
    )
  }
  return data
}

export type AdminCancellation = Awaited<ReturnType<typeof getAdminCancellations>>['items'][number]
