/** Cliente HTTP compartido basado en openapi-fetch. Utiliza el origen de la página y envía las credenciales de sesión. */
import createClient from 'openapi-fetch'
import type { paths } from './schema'

export const api = createClient<paths>({
  baseUrl: window.location.origin,
  credentials: 'same-origin',
})
