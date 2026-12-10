/** Gestión administrativa del vínculo entre la ficha académica de un estudiante y su cuenta de acceso. */
export type StudentAccountUser = { id: number; email: string; is_active: boolean }

function isRow(item: unknown): item is Record<string, unknown> {
  return item !== null && typeof item === 'object' && !Array.isArray(item)
}
function errorMessage(body: unknown, status: number): string {
  if (isRow(body) && typeof body.detail === 'string') return body.detail
  return `No se ha completado la operación (HTTP ${status}).`
}

/** Obtiene cuentas de estudiante e indica si el listado recibido es parcial. */
export async function availableStudentAccounts(): Promise<{ accounts: StudentAccountUser[]; partial: boolean }> {
  const response = await fetch('/api/admin/users', { credentials: 'same-origin', headers: { Accept: 'application/json' } })
  const body: unknown = await response.json().catch(() => null)
  if (!response.ok) throw new Error(errorMessage(body, response.status))
  const list = Array.isArray(body) ? body : isRow(body) ? [body.items, body.results, body.data].find(Array.isArray) : null
  if (!Array.isArray(list) || !list.every(isRow)) throw new Error('Formato de cuentas desconocido.')
  const partial = !Array.isArray(body) && isRow(body) &&
    (body.paginated === true || (typeof body.total === 'number' && body.total > list.length))
  return {
    accounts: list.flatMap((row): StudentAccountUser[] =>
      row.role === 'STUDENT' && typeof row.id === 'number' && Number.isSafeInteger(row.id) && row.id > 0 && typeof row.email === 'string'
        ? [{ id: row.id, email: row.email, is_active: row.is_active === true }]
        : []),
    partial,
  }
}

/** Vincula la ficha con la cuenta indicada. Un userId nulo solicita la desvinculación. */
export async function linkStudentAccount(studentId: number, userId: number | null): Promise<void> {
  if (!Number.isSafeInteger(studentId) || studentId < 1 ||
    (userId !== null && (!Number.isSafeInteger(userId) || userId < 1))) {
    throw new Error('Identificador no válido.')
  }
  const response = await fetch(`/api/admin/students/${studentId}/account`, {
    method: 'PUT',
    credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json', 'X-Karma-Request': '1' },
    body: JSON.stringify({ user_id: userId }),
  })
  if (!response.ok) {
    const body: unknown = await response.json().catch(() => null)
    throw new Error(errorMessage(body, response.status))
  }
}
