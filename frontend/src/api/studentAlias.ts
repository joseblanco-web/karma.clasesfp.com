/** Cambio del alias de la matrícula propia con comprobación del valor anterior. */
export type StudentAliasResult = { alias: string; changed: boolean }

/** Envía el alias solicitado y el esperado. Devuelve el alias confirmado y si se produjo un cambio. */
export async function changeOwnAlias(alias: string, expectedAlias: string): Promise<StudentAliasResult> {
  const response = await fetch('/api/student/me/alias', {
    method: 'PATCH',
    credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json', Accept: 'application/json', 'X-Karma-Request': '1' },
    body: JSON.stringify({ alias, expected_alias: expectedAlias }),
  })
  const body: unknown = await response.json().catch(() => null)
  if (!response.ok) {
    let message = 'No se ha podido cambiar el alias.'
    if (body && typeof body === 'object' && 'detail' in body && typeof body.detail === 'string') message = body.detail
    if (body && typeof body === 'object' && 'error' in body && body.error && typeof body.error === 'object' &&
      'message' in body.error && typeof body.error.message === 'string') message = body.error.message
    throw new Error(message)
  }
  if (!body || typeof body !== 'object' || !('alias' in body) || typeof body.alias !== 'string' ||
      !('changed' in body) || typeof body.changed !== 'boolean') {
    throw new Error('La respuesta del servidor tiene un formato inesperado.')
  }
  return { alias: body.alias, changed: body.changed }
}
