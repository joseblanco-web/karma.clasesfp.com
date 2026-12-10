/** Operaciones de sesión y cambio de contraseña. Los fallos de la API se comunican mediante ApiRequestError. */
import { api } from './client'
import type { components } from './schema'

export type AuthUser = components['schemas']['UserRead']

/** Error de petición que conserva el estado HTTP para que la vista pueda decidir cómo responder. */
export class ApiRequestError extends Error {
  readonly status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiRequestError'
    this.status = status
  }
}

function errorMessage(value: unknown, fallback: string): string {
  if (typeof value !== 'object' || value === null) return fallback

  if ('error' in value) {
    const error = value.error
    if (
      typeof error === 'object' &&
      error !== null &&
      'message' in error &&
      typeof error.message === 'string'
    ) {
      return error.message
    }
  }

  if ('detail' in value) {
    const detail = value.detail
    if (typeof detail === 'string') return detail
    if (
      typeof detail === 'object' &&
      detail !== null &&
      'message' in detail &&
      typeof detail.message === 'string'
    ) {
      return detail.message
    }
  }

  return fallback
}

/** Devuelve el usuario de la sesión o null si el servidor responde con HTTP 401. */
export async function getCurrentUser(): Promise<AuthUser | null> {
  const { data, error, response } = await api.GET('/api/auth/me')

  if (response.status === 401) return null

  if (!response.ok || !data) {
    throw new ApiRequestError(
      errorMessage(error, 'No se ha podido comprobar la sesión.'),
      response.status,
    )
  }

  return data
}

/** Envía las credenciales al backend y devuelve el resultado del inicio de sesión. */
export async function signIn(
  email: string,
  password: string,
): Promise<AuthUser> {
  const { data, error, response } = await api.POST('/api/auth/login', {
    headers: { 'X-Karma-Request': '1' },
    body: { email: email.trim(), password },
  })

  if (!response.ok || !data) {
    throw new ApiRequestError(
      response.status === 401
        ? 'Correo electrónico o contraseña incorrectos.'
        : errorMessage(error, 'No se ha podido iniciar sesión.'),
      response.status,
    )
  }

  return data
}

/** Solicita el cambio de contraseña de la cuenta autenticada. */
export async function changePassword(
  currentPassword: string,
  newPassword: string,
  confirmPassword: string,
): Promise<AuthUser> {
  const { data, error, response } = await api.POST(
    '/api/auth/change-password',
    {
      headers: { 'X-Karma-Request': '1' },
      body: {
        current_password: currentPassword,
        new_password: newPassword,
        confirm_password: confirmPassword,
      },
    },
  )

  if (!response.ok || !data) {
    throw new ApiRequestError(
      errorMessage(error, 'No se ha podido cambiar la contraseña.'),
      response.status,
    )
  }

  // FastAPI emite una nueva cookie y el navegador la guarda automáticamente.
  return data
}

/** Solicita al servidor el cierre de la sesión actual. */
export async function signOut(): Promise<void> {
  const { error, response } = await api.POST('/api/auth/logout', {
    headers: { 'X-Karma-Request': '1' },
  })

  if (!response.ok) {
    throw new ApiRequestError(
      errorMessage(error, 'No se ha podido cerrar la sesión.'),
      response.status,
    )
  }
}
