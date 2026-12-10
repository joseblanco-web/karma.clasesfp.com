/** Define las operaciones y los campos disponibles en los catálogos de conductas y niveles. */
export type CatalogKey = 'behaviors' | 'levels'
export type CatalogField = {
  name: string
  label: string
  kind: 'text' | 'number' | 'boolean' | 'select' | 'textarea'
  required: boolean
  nullable?: boolean
  options?: string[]
  minLength?: number
  maxLength?: number
  minimum?: number
  maximum?: number
}
export type CatalogAction = {
  path: string
  method: 'POST' | 'PATCH' | 'PUT'
  fields: CatalogField[]
}
export type CatalogEntity = {
  title: string
  listPath: string | null
  create?: CatalogAction
  edit?: CatalogAction
  canSetActive?: boolean
}
/** Configuración real, contrastada con el contrato OpenAPI del 23-10-2026. */
export const adminCatalogs: Record<CatalogKey, CatalogEntity> = {
  behaviors: {
    title: 'Conductas', listPath: '/api/admin/behaviors',
    create: { path: '/api/admin/behaviors', method: 'POST', fields: [
      { name: 'name', label: 'Conducta', kind: 'text', required: true, minLength: 1, maxLength: 150 },
      { name: 'type', label: 'Tipo', kind: 'select', required: true, options: ['POSITIVE', 'NEGATIVE'] },
      { name: 'points', label: 'Puntos', kind: 'number', required: true },
    ] },
    edit: { path: '/api/admin/behaviors/{behavior_id}', method: 'PATCH', fields: [
      { name: 'name', label: 'Conducta', kind: 'text', required: true, minLength: 1, maxLength: 150 },
      { name: 'type', label: 'Tipo', kind: 'select', required: true, options: ['POSITIVE', 'NEGATIVE'] },
      { name: 'points', label: 'Puntos', kind: 'number', required: true },
    ] },
    canSetActive: true,
  },
  levels: {
    title: 'Niveles de Karma', listPath: '/api/admin/levels',
    create: { path: '/api/admin/levels', method: 'POST', fields: [
      { name: 'name', label: 'Nombre', kind: 'text', required: true, minLength: 1, maxLength: 100 },
      { name: 'min_points', label: 'Mínimo de puntos', kind: 'number', required: false, nullable: true },
      { name: 'max_points', label: 'Máximo de puntos', kind: 'number', required: false, nullable: true },
      { name: 'visual_indicator', label: 'Indicador visual', kind: 'text', required: true, minLength: 1, maxLength: 50 },
      { name: 'description', label: 'Descripción', kind: 'textarea', required: false, nullable: true, maxLength: 500 },
      { name: 'privileges', label: 'Privilegios', kind: 'textarea', required: false, nullable: true, maxLength: 1000 },
    ] },
    edit: { path: '/api/admin/levels/{level_id}', method: 'PATCH', fields: [
      { name: 'name', label: 'Nombre', kind: 'text', required: true, minLength: 1, maxLength: 100 },
      // Los límites se editan juntos para evitar huecos y solapamientos.
      { name: 'visual_indicator', label: 'Indicador visual', kind: 'text', required: true, minLength: 1, maxLength: 50 },
      { name: 'description', label: 'Descripción', kind: 'textarea', required: false, nullable: true, maxLength: 500 },
      { name: 'privileges', label: 'Privilegios', kind: 'textarea', required: false, nullable: true, maxLength: 1000 },
    ] },
  },
}
