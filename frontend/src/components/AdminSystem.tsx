import AppDialog from './AppDialog'
import AdminHostMetrics from './AdminHostMetrics'
import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { adminSystemConfig } from '../api/adminSystemConfig'
import {
  downloadSystemBackup,
  getSystemSettings,
  updateSystemSettings,
} from '../api/adminSystem'
import type { SystemSettings } from '../api/adminSystem'
import './AdminSystem.css'

const modes = [
  { id: 'NOMINAL', name: 'Nominal (según los permisos del servidor)' },
  { id: 'PSEUDONYMIZED', name: 'Seudonimizada (alias)' },
  { id: 'DISABLED', name: 'Desactivada' },
] as const

function message(error: unknown): string {
  return error instanceof Error ? error.message : 'Se ha producido un error.'
}

/**
 * Configuración global y descarga de la copia de seguridad.
 * Lee los parámetros vigentes para preparar la edición del karma inicial y del modo de
 * clasificación. El guardado y la descarga de la copia tienen confirmaciones y estados de espera
 * independientes.
 */
export default function AdminSystem() {
  const [settings, setSettings] = useState<SystemSettings | null>(null)
  const [initial, setInitial] = useState('')
  const [ranking, setRanking] = useState<SystemSettings['ranking_mode']>('DISABLED')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [backupBusy, setBackupBusy] = useState(false)
  const [confirmSave, setConfirmSave] = useState(false)
  const [confirmBackup, setConfirmBackup] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [info, setInfo] = useState<string | null>(null)
  const [version, setVersion] = useState(0)

  useEffect(() => {
    let mounted = true
    setLoading(true)
    setError(null)
    if (!adminSystemConfig.settingsPath) {
      setLoading(false)
      setSettings(null)
      return () => { mounted = false }
    }
    void getSystemSettings()
      .then((data) => {
        if (!mounted) return
        setSettings(data)
        setInitial(String(data.initial_karma))
        setRanking(data.ranking_mode)
        setConfirmSave(false)
      })
      .catch((cause: unknown) => { if (mounted) { setError(message(cause)); setSettings(null) } })
      .finally(() => { if (mounted) setLoading(false) })
    return () => { mounted = false }
  }, [version])

  const parsed = /^\d+$/.test(initial.trim()) ? Number(initial.trim()) : NaN
  const valid = Number.isSafeInteger(parsed) && parsed >= 0
  const changes = settings !== null && (settings.initial_karma !== parsed || settings.ranking_mode !== ranking)
  const editable = Boolean(adminSystemConfig.update && settings && !loading)

  function prepare(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!editable || !settings || !changes || !valid) return
    setInfo(null)
    setError(null)
    setConfirmSave(true)
  }

  async function save() {
    if (!settings || saving || !confirmSave || !valid) return
    setSaving(true)
    setError(null)
    try {
      await updateSystemSettings(settings, { initial_karma: parsed, ranking_mode: ranking })
      setConfirmSave(false)
      setInfo('Cambios guardados. Se ha vuelto a consultar la configuración del servidor.')
      setVersion((count) => count + 1)
    } catch (cause) {
      setError(message(cause))
    } finally {
      setSaving(false)
    }
  }

  async function backup() {
    if (!confirmBackup || backupBusy) return
    setBackupBusy(true)
    setError(null)
    setInfo(null)
    try {
      await downloadSystemBackup()
      setInfo('Descarga iniciada. Guarda la copia en un lugar seguro y de acceso restringido.')
      setConfirmBackup(false)
    } catch (cause) {
      setError(message(cause))
    } finally {
      setBackupBusy(false)
    }
  }

  return (
    <section className="admin-system" aria-label="Configuración global y copias de seguridad">
      <header className="system-title">
        <div>
          <h2>Configuración del sistema</h2>
          <p>Preferencias generales, visibilidad de la clasificación y protección de datos.</p>
        </div>
        <button className="button-secondary" type="button" disabled={saving || loading}
          onClick={() => { setInfo(null); setVersion((count) => count + 1) }}>
          Actualizar
        </button>
      </header>

      {error && !confirmSave && !confirmBackup && <p role="alert" className="error-message">{error}</p>}
      {info && <p role="status" className="system-notice">{info}</p>}

      <AdminHostMetrics />

      <section className="system-card">
        <h3>Parámetros generales</h3>
        {!adminSystemConfig.settingsPath ? (
          <p role="status" className="system-muted">
            El contrato OpenAPI actual no incluye la consulta de configuración.
          </p>
        ) : loading ? (
          <p role="status">Cargando la configuración...</p>
        ) : settings ? (
          <>
            <div className="system-readonly">
              <strong>Curso académico actual</strong>
              <span>{settings.current_academic_year}</span>
              <small>
                El cambio de curso requiere un procedimiento administrativo específico que comprueba las matrículas. Esta opción está fuera del formulario general.
              </small>
            </div>
            <form className="system-form" onSubmit={prepare}>
              <div className="system-field">
                <label htmlFor="system-initial-karma">Karma inicial de las nuevas matrículas</label>
                <input id="system-initial-karma" type="number" min="0" step="1" required
                  value={initial} disabled={!editable || saving || confirmSave}
                  onChange={(event) => { setInitial(event.target.value); setConfirmSave(false) }} />
                <small>Cambiar este valor no debería alterar los saldos iniciales de las matrículas existentes.</small>
              </div>
              <div className="system-field">
                <label htmlFor="system-ranking-mode">Modo de clasificación</label>
                <select id="system-ranking-mode" value={ranking} disabled={!editable || saving || confirmSave}
                  onChange={(event) => { setRanking(event.target.value as SystemSettings['ranking_mode']); setConfirmSave(false) }}>
                  {modes.map((mode) => <option key={mode.id} value={mode.id}>{mode.name}</option>)}
                </select>
                <small>El servidor debe aplicar las reglas de privacidad según el rol y el modo proyector.</small>
              </div>
              {!adminSystemConfig.update && (
                <p className="system-muted">La configuración está disponible para consulta. OpenAPI no ofrece una operación de edición compatible.</p>
              )}
              {editable && <button type="submit" disabled={!changes || !valid || saving}>Revisar cambios</button>}
            </form>
            {confirmSave && (
              <AppDialog className="system-confirm" label="Confirmar los cambios de configuración" busy={saving} onDismiss={() => setConfirmSave(false)}>
                {error && <p role="alert" className="error-message">{error}</p>}
                <h4>Confirmar configuración</h4>
                <p>Karma inicial: <strong>{settings.initial_karma} → {parsed}</strong></p>
                <p>Modo de clasificación: <strong>{modes.find(mode => mode.id === settings.ranking_mode)?.name ?? settings.ranking_mode} → {modes.find(mode => mode.id === ranking)?.name ?? ranking}</strong></p>
                <p>Cambiar la clasificación puede afectar a la información visible para los usuarios.</p>
                <div className="system-actions">
                  <button type="button" className="button-secondary" disabled={saving} onClick={() => setConfirmSave(false)}>Modificar</button>
                  <button type="button" disabled={saving} onClick={() => void save()}>{saving ? 'Guardando...' : 'Confirmar y guardar'}</button>
                </div>
              </AppDialog>
            )}
          </>
        ) : (
          <p className="system-muted">No se ha podido obtener la configuración.</p>
        )}
      </section>

      <section className="system-card">
        <h3>Auditoría</h3>
        <p>El registro de auditoría sigue disponible en <strong>Registros → Auditoría</strong>.</p>
        <p className="system-muted">El mantenimiento de cuentas, la configuración y las anotaciones deben seguir auditándose en el servidor.</p>
      </section>

      <section className="system-card">
        <h3>Copia de seguridad de SQLite</h3>
        <p>La copia puede contener datos personales del alumnado, cuentas e historial de karma. Guárdala en una ubicación protegida.</p>
        {adminSystemConfig.backupPath ? (
          <>
            <button type="button" onClick={() => { setError(null); setConfirmBackup(true) }}>Preparar descarga</button>
            {confirmBackup && (
              <AppDialog className="system-confirm" label="Confirmación de la copia de seguridad" busy={backupBusy} onDismiss={() => setConfirmBackup(false)}>
                {error && <p role="alert" className="error-message">{error}</p>}
                <p>¿Confirmas que guardarás el archivo en un dispositivo seguro sin compartirlo públicamente?</p>
                <div className="system-actions">
                  <button type="button" className="button-secondary" disabled={backupBusy} onClick={() => setConfirmBackup(false)}>Cancelar</button>
                  <button type="button" disabled={backupBusy} onClick={() => void backup()}>
                    {backupBusy ? 'Preparando copia...' : 'Descargar copia'}
                  </button>
                </div>
              </AppDialog>
            )}
          </>
        ) : (
          <p className="system-muted">No hay una operación compatible para descargar el archivo de copia de seguridad.</p>
        )}
      </section>
    </section>
  )
}
