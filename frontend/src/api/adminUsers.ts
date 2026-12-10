/** Consulta del listado de cuentas de usuario para administración mediante el cliente tipado. */
import { api } from './client'
import { ApiRequestError } from './auth'

// Ruta generada a partir del contrato OpenAPI del backend.
const USERS_ROUTE = "/api/admin/users" as const

function errorMessage(value: unknown, fallback: string): string {
  if (typeof value !== 'object' || value === null) return fallback
  if ('error' in value) {
    const error = value.error
    if (typeof error === 'object' && error !== null &&
        'message' in error && typeof error.message === 'string') {
      return error.message
    }
  }
  if ('detail' in value && typeof value.detail === 'string') return value.detail
  return fallback
}

/** Recupera el listado administrativo de cuentas con el contrato tipado del backend. */
export async function getAdminUsers() {
  const { data, error, response } = await api.GET(USERS_ROUTE)
  if (!response.ok || !data) {
    throw new ApiRequestError(
      errorMessage(error, 'No se ha podido cargar la lista de usuarios.'),
      response.status,
    )
  }
  return data
}
