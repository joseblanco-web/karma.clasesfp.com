import AppDialog from './AppDialog'
import { useState } from 'react'
import type { FormEvent } from 'react'
import { changeOwnAlias } from '../api/studentAlias'
import './StudentAliasDialog.css'

type Props = { currentAlias: string; onClose: () => void; onSaved: (alias: string) => void }

/**
 * Modificación del alias de la matrícula propia.
 * Valida longitud y caracteres y envía el alias propuesto junto con currentAlias para detectar
 * ediciones concurrentes. onSaved recibe el alias confirmado por el servidor; un error mantiene
 * abierto el formulario.
 */
export default function StudentAliasDialog({ currentAlias, onClose, onSaved }: Props) {
  const [alias, setAlias] = useState(currentAlias)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)


  const valid = /^[A-Za-z0-9]{3,20}$/.test(alias)

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!valid || busy) return
    setBusy(true)
    setError(null)
    try {
      const result = await changeOwnAlias(alias, currentAlias)
      onSaved(result.alias)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Error desconocido.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <AppDialog className="student-alias-dialog" label="Cambiar mi alias" busy={busy} onDismiss={onClose}>
      <form onSubmit={(event) => void submit(event)}>
        <h2 id="student-alias-heading">Cambiar mi alias</h2>
        <p>El alias aparece en la clasificación del grupo. Tu nombre real y las anotaciones de karma se conservan.</p>
        <label htmlFor="new-student-alias">Alias nuevo</label>
        <input id="new-student-alias" autoFocus required minLength={3} maxLength={20}
          pattern="[A-Za-z0-9]{3,20}" value={alias} disabled={busy}
          autoComplete="off" onChange={(event) => setAlias(event.target.value)} />
        <small>De 3 a 20 letras sin acentos o números, sin espacios. Debe ser único en el grupo.</small>
        {error && <p role="alert" className="error-message">{error}</p>}
        <div className="student-alias-actions">
          <button type="button" className="button-secondary" onClick={onClose} disabled={busy}>Cancelar</button>
          <button type="submit" disabled={busy || !valid || alias === currentAlias}>
            {busy ? 'Guardando…' : 'Guardar alias'}
          </button>
        </div>
      </form>
    </AppDialog>
  )
}
