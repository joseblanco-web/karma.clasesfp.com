import { usePilotTranslation } from '../i18n'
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
  { id: 'NOMINAL' },
  { id: 'PSEUDONYMIZED' },
  { id: 'DISABLED' },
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
  const { t, formatError } = usePilotTranslation()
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
      setInfo('system.saved')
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
      setInfo('system.downloaded')
      setConfirmBackup(false)
    } catch (cause) {
      setError(message(cause))
    } finally {
      setBackupBusy(false)
    }
  }

  return (
    <section className="admin-system" aria-label={t('system.section')}>
      <header className="system-title">
        <div>
          <h2>{t('system.title')}</h2>
          <p>{t('system.intro')}</p>
        </div>
        <button className="button-secondary" type="button" disabled={saving || loading}
          onClick={() => { setInfo(null); setVersion((count) => count + 1) }}>
          {t('system.refresh')}
        </button>
      </header>

      {error && !confirmSave && !confirmBackup && <p role="alert" className="error-message">{formatError(error)}</p>}
      {info && <p role="status" className="system-notice">{t(info)}</p>}

      <AdminHostMetrics />

      <section className="system-card">
        <h3>{t('system.general')}</h3>
        {!adminSystemConfig.settingsPath ? (
          <p role="status" className="system-muted">
            {t('system.missing')}
          </p>
        ) : loading ? (
          <p role="status">{t('system.loading')}</p>
        ) : settings ? (
          <>
            <div className="system-readonly">
              <strong>{t('system.year')}</strong>
              <span>{settings.current_academic_year}</span>
              <small>
                {t('system.yearHelp')}
              </small>
            </div>
            <form className="system-form" onSubmit={prepare}>
              <div className="system-field">
                <label htmlFor="system-initial-karma">{t('system.initial')}</label>
                <input id="system-initial-karma" type="number" min="0" step="1" required
                  value={initial} disabled={!editable || saving || confirmSave}
                  onChange={(event) => { setInitial(event.target.value); setConfirmSave(false) }} />
                <small>{t('system.initialHelp')}</small>
              </div>
              <div className="system-field">
                <label htmlFor="system-ranking-mode">{t('system.ranking')}</label>
                <select id="system-ranking-mode" value={ranking} disabled={!editable || saving || confirmSave}
                  onChange={(event) => { setRanking(event.target.value as SystemSettings['ranking_mode']); setConfirmSave(false) }}>
                  {modes.map((mode) => <option key={mode.id} value={mode.id}>{t('system.mode.' + mode.id)}</option>)}
                </select>
                <small>{t('system.rankingHelp')}</small>
              </div>
              {!adminSystemConfig.update && (
                <p className="system-muted">{t('system.readOnly')}</p>
              )}
              {editable && <button type="submit" disabled={!changes || !valid || saving}>{t('system.review')}</button>}
            </form>
            {confirmSave && (
              <AppDialog className="system-confirm" label={t('system.reviewLabel')} busy={saving} onDismiss={() => setConfirmSave(false)}>
                {error && <p role="alert" className="error-message">{formatError(error)}</p>}
                <h4>{t('system.confirm')}</h4>
                <p>{t('system.initialShort')}: <strong>{settings.initial_karma} → {parsed}</strong></p>
                <p>{t('system.ranking')}: <strong>{t('system.mode.' + settings.ranking_mode)} → {t('system.mode.' + ranking)}</strong></p>
                <p>{t('system.rankingWarning')}</p>
                <div className="system-actions">
                  <button type="button" className="button-secondary" disabled={saving} onClick={() => setConfirmSave(false)}>{t('system.modify')}</button>
                  <button type="button" disabled={saving} onClick={() => void save()}>{saving ? t('system.saving') : t('system.save')}</button>
                </div>
              </AppDialog>
            )}
          </>
        ) : (
          <p className="system-muted">{t('system.unavailable')}</p>
        )}
      </section>

      <section className="system-card">
        <h3>{t('system.audit')}</h3>
        <p>{t('system.auditWhere')}{' '}<strong>{t('system.auditPath')}</strong>.</p>
        <p className="system-muted">{t('system.auditHelp')}</p>
      </section>

      <section className="system-card">
        <h3>{t('system.backup')}</h3>
        <p>{t('system.backupHelp')}</p>
        {adminSystemConfig.backupPath ? (
          <>
            <button type="button" onClick={() => { setError(null); setConfirmBackup(true) }}>{t('system.prepare')}</button>
            {confirmBackup && (
              <AppDialog className="system-confirm" label={t('system.backupLabel')} busy={backupBusy} onDismiss={() => setConfirmBackup(false)}>
                {error && <p role="alert" className="error-message">{formatError(error)}</p>}
                <p>{t('system.backupConfirm')}</p>
                <div className="system-actions">
                  <button type="button" className="button-secondary" disabled={backupBusy} onClick={() => setConfirmBackup(false)}>{t('system.cancel')}</button>
                  <button type="button" disabled={backupBusy} onClick={() => void backup()}>
                    {backupBusy ? t('system.preparing') : t('system.download')}
                  </button>
                </div>
              </AppDialog>
            )}
          </>
        ) : (
          <p className="system-muted">{t('system.noBackup')}</p>
        )}
      </section>
    </section>
  )
}
