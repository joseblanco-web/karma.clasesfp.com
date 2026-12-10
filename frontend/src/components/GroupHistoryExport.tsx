import AppDialog from './AppDialog'
import { useState } from 'react'

/**
 * Descarga del historial del grupo en CSV con filtro de fechas.
 * groupId determina el historial. Admite periodos abiertos y comprueba el orden de las fechas
 * cuando se indican ambas. Una respuesta correcta inicia la descarga; un fallo conserva el
 * formulario para revisarlo.
 */
export default function GroupHistoryExport({ groupId, disabled = false }: { groupId: number; disabled?: boolean }) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [open, setOpen] = useState(false)
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')

  async function download() {
    if (busy) return
    if (startDate && endDate && startDate > endDate) {
      setError('La fecha inicial no puede ser posterior a la final.')
      return
    }
    setBusy(true)
    setError(null)
    try {
      const query = new URLSearchParams()
      if (startDate) query.set('start_date', startDate)
      if (endDate) query.set('end_date', endDate)
      const suffix = query.toString() ? `?${query.toString()}` : ''
      const response = await fetch(`/api/teacher/groups/${groupId}/karma-history.csv${suffix}`, {
        credentials: 'same-origin',
        cache: 'no-store',
      })
      if (!response.ok) throw new Error(`No se ha podido exportar el historial (HTTP ${response.status}).`)
      const blob = await response.blob()
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `karma-grupo-${groupId}${startDate ? '-desde-' + startDate : ''}${endDate ? '-hasta-' + endDate : ''}.csv`
      document.body.appendChild(link)
      link.click()
      link.remove()
      setOpen(false)
      setTimeout(() => URL.revokeObjectURL(url), 1000)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "No se ha podido exportar el historial.")
    } finally {
      setBusy(false)
    }
  }

  return <>
    <button type="button" className="button-secondary" disabled={disabled} onClick={() => { setError(null); setOpen(true) }}>Exportar historial de karma (CSV)</button>
    {open && <AppDialog className="student-detail-block" label="Exportar historial de karma" busy={busy} onDismiss={() => setOpen(false)}>
      <h3>Exportar historial de karma</h3>
      <div className="catalog-filters">
        <label htmlFor={`export-from-${groupId}`}>Exportar desde</label>
        <input id={`export-from-${groupId}`} type="date" value={startDate}
          disabled={disabled || busy} onChange={(event) => setStartDate(event.target.value)} />
        <label htmlFor={`export-to-${groupId}`}>hasta</label>
        <input id={`export-to-${groupId}`} type="date" value={endDate}
          disabled={disabled || busy} onChange={(event) => setEndDate(event.target.value)} />
        <button type="button" className="button-secondary"
          disabled={disabled || busy || (!startDate && !endDate)}
          onClick={() => { setStartDate(''); setEndDate(''); setError(null) }}>Todo el historial</button>
      </div>
      <button type="button" className="button-secondary" disabled={disabled || busy}
        onClick={() => void download()}>
        {busy ? 'Exportando…' : 'Exportar historial de karma (CSV)'}
      </button>
      {error && <p role="alert" className="error-message">{error}</p>}
      <button type="button" className="button-secondary" disabled={busy} onClick={() => setOpen(false)}>Cerrar</button>
    </AppDialog>}
  </>
}
