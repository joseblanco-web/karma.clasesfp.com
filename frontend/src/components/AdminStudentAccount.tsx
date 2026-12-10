import AppDialog from './AppDialog'
import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { availableStudentAccounts, linkStudentAccount } from '../api/studentAccountLink'
import type { StudentAccountUser } from '../api/studentAccountLink'

type Props = {
  studentId: number
  studentName: string
  currentUserId: number | null
  onClose: () => void
  onSaved: (message: string) => void
}

/**
 * Vinculación de una ficha académica con una cuenta de estudiante.
 * Compara la selección con currentUserId. Una selección vacía solicita la desvinculación; una
 * selección idéntica cierra la ficha. Tras guardar comunica el resultado a la vista académica
 * mediante onSaved.
 */
export default function AdminStudentAccount({ studentId, studentName, currentUserId, onClose, onSaved }: Props) {
  const [accounts, setAccounts] = useState<StudentAccountUser[]>([])
  const [partial, setPartial] = useState(false)
  const [selected, setSelected] = useState(currentUserId === null ? '' : String(currentUserId))
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  useEffect(() => {
    let live = true
    void availableStudentAccounts().then(({ accounts, partial }) => {
      if (live) { setAccounts(accounts); setPartial(partial) }
    }).catch((cause: unknown) => {
      if (live) setError(cause instanceof Error ? cause.message : 'No se pueden cargar las cuentas.')
    }).finally(() => { if (live) setLoading(false) })
    return () => { live = false }
  }, [])

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (busy || loading || error) return
    const chosen = selected === '' ? null : Number(selected)
    if (chosen !== null && (!Number.isSafeInteger(chosen) || chosen < 1)) return
    if (chosen === currentUserId) { onClose(); return }
    setBusy(true)
    try {
      await linkStudentAccount(studentId, chosen)
      onSaved(chosen === null ? 'Cuenta desvinculada correctamente.' : 'Cuenta vinculada correctamente.')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'No se ha podido guardar la vinculación.')
    } finally { setBusy(false) }
  }

  return <AppDialog className="academic-detail" label="Vincular cuenta de estudiante" busy={busy} onDismiss={onClose}>
    <h3>Cuenta de acceso: {studentName}</h3>
    <p>Asocia la ficha del alumno a una cuenta existente con el rol de estudiante. La matrícula se conserva.</p>
    {loading && <p role="status">Cargando cuentas...</p>}
    {error && <p className="error-message" role="alert">{error}</p>}
    {!loading && <form onSubmit={(event) => void submit(event)}>
      <div className="catalog-field">
        <label htmlFor="student-account-link">Cuenta del estudiante</label>
        <select id="student-account-link" value={selected} disabled={busy}
          onChange={(event) => { setSelected(event.target.value); setError(null) }}>
          <option value="">— Sin cuenta (desvincular) —</option>
          {currentUserId !== null && !accounts.some((u) => u.id === currentUserId) &&
            <option value={currentUserId}>Cuenta actual #{currentUserId} (fuera de la lista)</option>}
          {accounts.map((account) => <option key={account.id} value={account.id} disabled={!account.is_active && account.id !== currentUserId}>
            {account.email} (#{account.id}){account.is_active ? '' : ' — inactivo'}
          </option>)}
        </select>
      </div>
      {partial && <p className="academic-hint">La lista está paginada y puede que falten cuentas. Comprueba que has seleccionado la correcta.</p>}
      <p className="academic-hint">La vinculación se rechazará si la cuenta ya pertenece a otro alumno.</p>
      <div className="academic-toolbar">
        <button type="button" className="button-secondary" disabled={busy} onClick={onClose}>Cancelar</button>
        <button type="submit" disabled={busy || chosenDisabled(selected, accounts, currentUserId)}>{busy ? 'Guardando...' : 'Guardar vinculación'}</button>
      </div>
    </form>}
  </AppDialog>
}
function chosenDisabled(value: string, accounts: StudentAccountUser[], current: number | null): boolean {
  if (value === '') return current === null
  const id = Number(value)
  if (!Number.isSafeInteger(id) || id < 1 || current === id) return true
  return !accounts.some((account) => account.id === id && account.is_active)
}
