/** Describe las rutas de ajustes y copia de seguridad, el método de actualización y los campos del formulario. */
export type SettingsUpdate = { path: string; method: 'PATCH' | 'PUT'; required: string[]; fields: string[] }
export type AdminSystemConfig = { settingsPath: string | null; update: SettingsUpdate | null; backupPath: string | null }
export const adminSystemConfig: AdminSystemConfig = {
  "settingsPath": "/api/admin/system-settings",
  "update": {"path":"/api/admin/system-settings","method":"PATCH","required":[],"fields":["initial_karma","ranking_mode"]},
  "backupPath": "/api/admin/backup/download"
}
