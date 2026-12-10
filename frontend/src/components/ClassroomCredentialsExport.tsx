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
      setError(cause instanceof Error ? cause.message : 'No se ha podido descargar el CSV.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="classroom-credentials-export">
        <button type="button" className="button-secondary"
          disabled={disabled || busy} onClick={() => { setError(null); setConfirming(true) }}>
          Exportar credenciales de aula
        </button>
      {confirming && (
        <AppDialog className="system-confirm" label="Exportar credenciales de aula" busy={busy} onDismiss={() => setConfirming(false)}>
          <p role="alert"><strong>Atención: operación irreversible.</strong> Se generarán contraseñas nuevas para todo el alumnado activo de <strong>{groupName}</strong>. Las contraseñas anteriores y las sesiones abiertas dejarán de funcionar. Descarga el archivo una sola vez, entrega cada credencial individualmente y elimina el CSV al terminar.</p>
          <div className="bulk-actions">
            <button type="button" className="button-secondary" disabled={busy}
              onClick={() => { setConfirming(false); setError(null) }}>Cancelar</button>
            <button type="button" disabled={busy || disabled}
              onClick={() => void exportCredentials()}>
              {busy ? 'Generando credenciales…' : 'Confirmar y descargar CSV'}
            </button>
          </div>
          {error && <p role="alert" className="error-message">{error}</p>}
        </AppDialog>
      )}
    </div>
  )
}
