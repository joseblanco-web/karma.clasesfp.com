import { usePilotTranslation } from '../i18n'
import AppDialog from './AppDialog'
import { useState } from 'react'

type Props = { groupId: number; groupName: string; disabled?: boolean }

/**
 * Emisión y descarga de credenciales temporales de un grupo.
 * La confirmación identifica el grupo y advierte de la rotación de contraseñas. Solo entonces
 * solicita el CSV al servidor; disabled permite al listado impedir la operación mientras cambia
 * el contexto.
 */
export default function ClassroomCredentialsExport({ groupId, groupName, disabled = false }: Props) {
  const { t, label } = usePilotTranslation()
  const [confirming, setConfirming] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function exportCredentials() {
    if (busy) return
    setBusy(true)
    setError(null)
    try {
      const response = await fetch(`/api/groups/${groupId}/classroom-credentials`, {
        method: 'POST',
        credentials: 'same-origin',
        headers: { Accept: 'text/csv', 'X-Karma-Request': '1' },
        cache: 'no-store',
      })
      if (!response.ok) {
        let message = `Error HTTP ${response.status}`
        try {
          const data: unknown = await response.json()
          if (data && typeof data === 'object' && 'detail' in data) {
            const detail = data.detail
            if (typeof detail === 'string') message = detail
          }
        } catch { /* Respuesta sin JSON */ }
        throw new Error(message)
      }
      const csv = await response.blob()
      const url = URL.createObjectURL(csv)
      const link = document.createElement('a')
      link.href = url
      link.download = `credenciales-grupo-${groupId}.csv`
      document.body.appendChild(link)
      link.click()
      link.remove()
      URL.revokeObjectURL(url)
      setConfirming(false)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : t('roleWorkspace.no_se_ha_podido_descargar_el_csv'))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="classroom-credentials-export">
        <button type="button" className="button-secondary"
          disabled={disabled || busy} onClick={() => { setError(null); setConfirming(true) }}>
          {t('roleWorkspace.exportar_credenciales_de_aula')}
        </button>
      {confirming && (
        <AppDialog className="system-confirm" label={t('roleWorkspace.exportar_credenciales_de_aula')} busy={busy} onDismiss={() => setConfirming(false)}>
          <p role="alert"><strong>{t('roleWorkspace.atencion_operacion_irreversible')}</strong> {" "}{t('roleWorkspace.se_generaran_contrasenas_nuevas_para_todo_el_alumnado_activo_de')}{" "} <strong>{groupName}</strong>{t('roleWorkspace.las_contrasenas_anteriores_y_las_sesiones_abiertas_dejaran_de_funcionar_descarga_el_archivo_una_sola_vez_entrega_cada_credencial_individualmente_y_elimina_el_csv_al_terminar')}</p>
          <div className="bulk-actions">
            <button type="button" className="button-secondary" disabled={busy}
              onClick={() => { setConfirming(false); setError(null) }}>{t('userEditor.cancel')}</button>
            <button type="button" disabled={busy || disabled}
              onClick={() => void exportCredentials()}>
              {busy ? t('roleWorkspace.generando_credenciales') : t('roleWorkspace.confirmar_y_descargar_csv')}
            </button>
          </div>
          {error && <p role="alert" className="error-message">{label(error)}</p>}
        </AppDialog>
      )}
    </div>
  )
}
