/** Consultas del portal docente y operaciones de registro y anulación de movimientos de karma. */
import { api } from './client'
import { ApiRequestError } from './auth'

// Esta capa conserva el tipado inferido del contrato OpenAPI.
// No duplicamos las entidades en TypeScript.
function errorMessage(value: unknown, fallback: string): string {
  if (typeof value !== 'object' || value === null) return fallback

  if ('error' in value) {
    const detail = value.error
    if (
      typeof detail === 'object' && detail !== null &&
      'message' in detail && typeof detail.message === 'string'
    ) {
      return detail.message
    }
  }

  if ('detail' in value && typeof value.detail === 'string') {
    return value.detail
  }

  return fallback
}

/** Consulta los grupos disponibles para el docente autenticado. */
export async function getTeacherGroups() {
  const { data, error, response } = await api.GET('/api/teacher/groups')

  if (!response.ok || !data) {
    throw new ApiRequestError(
      errorMessage(error, 'No se han podido cargar los grupos.'),
      response.status,
    )
  }

  return data
}

/** Consulta el alumnado del grupo identificado por groupId. */
export async function getTeacherGroupStudents(groupId: number) {
  const { data, error, response } = await api.GET(
    '/api/teacher/groups/{group_id}/students',
    { params: { path: { group_id: groupId } } },
  )

  if (!response.ok || !data) {
    throw new ApiRequestError(
      errorMessage(error, 'No se ha podido cargar el alumnado.'),
      response.status,
    )
  }

  return data
}

export type TeacherGroup = Awaited<ReturnType<typeof getTeacherGroups>>[number]
export type TeacherStudent = Awaited<ReturnType<typeof getTeacherGroupStudents>>[number]

// Ficha individual de una matrícula del grupo, de solo lectura.
/** Recupera el resumen de karma de una matrícula. */
export async function getTeacherEnrollmentSummary(enrollmentId: number) {
  const { data, error, response } = await api.GET(
    '/api/teacher/enrollments/{enrollment_id}/karma-summary',
    { params: { path: { enrollment_id: enrollmentId } } },
  )

  if (!response.ok || !data) {
    throw new ApiRequestError(
      errorMessage(error, 'No se ha podido cargar el resumen de karma.'),
      response.status,
    )
  }

  return data
}

/** Consulta el historial de movimientos de la matrícula indicada. */
export async function getTeacherEnrollmentHistory(
  enrollmentId: number,
  offset = 0,
  limit = 10,
) {
  const { data, error, response } = await api.GET(
    '/api/teacher/enrollments/{enrollment_id}/karma-transactions',
    {
      params: {
        path: { enrollment_id: enrollmentId },
        query: { offset, limit },
      },
    },
  )

  if (!response.ok || !data) {
    throw new ApiRequestError(
      errorMessage(error, 'No se ha podido cargar el historial de karma.'),
      response.status,
    )
  }

  return data
}

export type TeacherKarmaSummary = Awaited<ReturnType<typeof getTeacherEnrollmentSummary>>
export type TeacherKarmaHistory = Awaited<ReturnType<typeof getTeacherEnrollmentHistory>>

// Paso 31. Catálogo visible para el profesorado y alta de movimientos.
/** Obtiene las conductas disponibles para el registro docente. */
export async function getTeacherBehaviors() {
  const { data, error, response } = await api.GET('/api/teacher/behaviors')

  if (!response.ok || !data) {
    throw new ApiRequestError(
      errorMessage(error, 'No se ha podido cargar el catálogo de conductas.'),
      response.status,
    )
  }

  return data
}

export type TeacherBehavior = Awaited<ReturnType<typeof getTeacherBehaviors>>[number]

/** Envía el movimiento de karma y devuelve la respuesta confirmada por el backend. */
export async function registerTeacherKarma(
  enrollmentId: number,
  behaviorId: number,
  observation: string,
  idempotencyKey: string,
  occurredAt: string | null = null,
) {
  const { data, error, response } = await api.POST(
    '/api/teacher/karma-transactions',
    {
      headers: { 'X-Karma-Request': '1' },
      body: {
        enrollment_id: enrollmentId,
        behavior_id: behaviorId,
        observation: observation.trim() || null,
        idempotency_key: idempotencyKey,
        ...(occurredAt ? { occurred_at: occurredAt } : {}),
      },
    },
  )

  if (!response.ok || !data) {
    throw new ApiRequestError(
      errorMessage(error, 'No se ha podido registrar el movimiento de karma.'),
      response.status,
    )
  }

  return data
}

// Paso 32. Anular sin borrar. El backend guarda el motivo y audita la acción.
// La anulación no se reintenta automáticamente porque no es idempotente.
/** Solicita la anulación del movimiento identificado y devuelve el resultado del servidor. */
export async function cancelTeacherKarmaTransaction(
  transactionId: number,
  reason: string,
) {
  const { data, error, response } = await api.POST(
    '/api/teacher/karma-transactions/{transaction_id}/cancel',
    {
      headers: { 'X-Karma-Request': '1' },
      params: { path: { transaction_id: transactionId } },
      body: { reason: reason.trim() },
    },
  )

  if (!response.ok || !data) {
    throw new ApiRequestError(
      errorMessage(error, 'No se ha podido anular el movimiento de karma.'),
      response.status,
    )
  }

  return data
}
