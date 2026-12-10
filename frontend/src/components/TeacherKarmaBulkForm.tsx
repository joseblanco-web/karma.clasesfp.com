import AppDialog from './AppDialog'
import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'

import { ApiRequestError } from '../api/auth'
import { getTeacherBehaviors, registerTeacherKarma } from '../api/teacher'
import type { TeacherBehavior, TeacherStudent } from '../api/teacher'

type Props = {
  groupName: string
  students: TeacherStudent[]
  onClose: () => void
  onLockedChange: (locked: boolean) => void
  onDataChanged: () => void
}

type BehaviorFilter = 'ALL' | 'POSITIVE' | 'NEGATIVE'
type ResultStatus = 'pending' | 'ok' | 'failed' | 'uncertain'

type BatchRow = {
  enrollmentId: number
  name: string
  idempotencyKey: string
  status: ResultStatus
  message: string | null
}

type Batch = {
  behaviorId: number
  behaviorName: string
  points: number
  observation: string
  occurredAt: string | null
  rows: BatchRow[]
}

const signed = new Intl.NumberFormat('es-ES', { signDisplay: 'exceptZero' })

function nameOf(student: TeacherStudent): string {
  const text = (field: string): string | null => {
    const value = (student as unknown as Record<string, unknown>)[field]
    return typeof value === 'string' && value.trim() ? value.trim() : null
  }

  const firstAndLast = [text('first_name'), text('last_name')]
    .filter(Boolean)
    .join(' ')

  return text('student_full_name') ?? text('student_name') ??
    text('full_name') ?? (firstAndLast || null) ??
    text('name') ?? text('alias') ?? 'Estudiante'
}

function enrollmentIdOf(student: TeacherStudent): number | null {
  if (!('enrollment_id' in student)) return null
  const value = student.enrollment_id
  return typeof value === 'number' && Number.isInteger(value) && value > 0
    ? value
    : null
}

function errorText(cause: unknown): string {
  return cause instanceof Error ? cause.message : 'Se ha producido un error inesperado.'
}

function localNow(): string {
  const now = new Date()
  const offset = now.getTimezoneOffset() * 60_000
  return new Date(now.getTime() - offset).toISOString().slice(0, 16)
}

/**
 * Registro de una conducta para varias matrículas del grupo.
 * Al confirmar fija los destinatarios y asigna una clave por matrícula. Conserva el resultado
 * individual para reintentar las anotaciones pendientes. onDataChanged solicita la recarga de
 * datos y onLockedChange controla la navegación mientras se revisa el lote.
 */
export default function TeacherKarmaBulkForm({
  groupName,
  students,
  onClose,
  onLockedChange,
  onDataChanged,
}: Props) {
  const [behaviors, setBehaviors] = useState<TeacherBehavior[]>([])
  const [loading, setLoading] = useState(true)
  const [catalogError, setCatalogError] = useState<string | null>(null)
  const [selectedIds, setSelectedIds] = useState<number[]>([])
  const [filter, setFilter] = useState<BehaviorFilter>('ALL')
  const [behaviorId, setBehaviorId] = useState<number | null>(null)
  const [observation, setObservation] = useState('')
  const [occurredLocal, setOccurredLocal] = useState(localNow)
  const [dateError, setDateError] = useState<string | null>(null)
  const [review, setReview] = useState(false)
  const [batch, setBatch] = useState<Batch | null>(null)
  const [busy, setBusy] = useState(false)
  const sendingRef = useRef(false)
  const mountedRef = useRef(true)

  useEffect(() => {
    mountedRef.current = true
    let active = true
    async function loadCatalog() {
      try {
        const found = await getTeacherBehaviors()
        if (active) setBehaviors(found)
      } catch (cause) {
        if (active) setCatalogError(errorText(cause))
      } finally {
        if (active) setLoading(false)
      }
    }
    void loadCatalog()
    return () => {
      active = false
      mountedRef.current = false
    }
  }, [])

  // Evitamos que se cierre o se recargue la página mientras se envían los registros.
  useEffect(() => {
    if (!busy) return
    const warn = (event: BeforeUnloadEvent) => {
      event.preventDefault()
      event.returnValue = ''
    }
    window.addEventListener('beforeunload', warn)
    return () => window.removeEventListener('beforeunload', warn)
  }, [busy])

  const candidates = students
    .map((student) => ({ id: enrollmentIdOf(student), name: nameOf(student) }))
    .filter((student): student is { id: number; name: string } => student.id !== null)
  const chosen = candidates.filter((student) => selectedIds.includes(student.id))
  const available = behaviors.filter((behavior) => filter === 'ALL' || behavior.type === filter)
  const behavior = behaviors.find((entry) => entry.id === behaviorId) ?? null
  const canReview = !loading && !catalogError && chosen.length > 0 && behavior !== null
  const okCount = batch?.rows.filter((row) => row.status === 'ok').length ?? 0
  const unresolved = batch?.rows.filter((row) => row.status !== 'ok') ?? []

  function updateSelection(id: number, checked: boolean) {
    setSelectedIds((previous) => checked
      ? [...new Set([...previous, id])]
      : previous.filter((selectedId) => selectedId !== id))
    setReview(false)
  }

  function submitReview(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!canReview || batch) return
    setReview(true)
  }

  async function execute(currentBatch: Batch) {
    if (sendingRef.current) return
    sendingRef.current = true
    setBusy(true)
    let nextBatch = currentBatch

    try {
      // Las peticiones son secuenciales. Si una falla, todavía podemos
      // consultar y mostrar el estado de las matrículas siguientes.
      for (const row of currentBatch.rows) {
        if (!mountedRef.current) break
        if (row.status === 'ok') continue

        try {
          await registerTeacherKarma(
            row.enrollmentId,
            currentBatch.behaviorId,
            currentBatch.observation,
            row.idempotencyKey,
            currentBatch.occurredAt,
          )
          nextBatch = {
            ...nextBatch,
            rows: nextBatch.rows.map((item) => item.enrollmentId === row.enrollmentId
              ? { ...item, status: 'ok' as const, message: null }
              : item),
          }
        } catch (cause) {
          const knownHttpError = cause instanceof ApiRequestError && cause.status < 500
          nextBatch = {
            ...nextBatch,
            rows: nextBatch.rows.map((item) => item.enrollmentId === row.enrollmentId
              ? {
                  ...item,
                  status: (knownHttpError ? 'failed' : 'uncertain') as ResultStatus,
                  message: knownHttpError
                    ? errorText(cause)
                    : 'Resultado sin confirmar (conexión o servidor). Reintenta con la misma clave.',
                }
              : item),
          }
        }
        if (mountedRef.current) setBatch(nextBatch)
      }
    } finally {
      sendingRef.current = false
      if (mountedRef.current) {
        setBusy(false)
        setBatch(nextBatch)
        // Actualizamos los saldos aunque solo se registre una parte de los movimientos.
        onDataChanged()
      }
    }
  }

  function confirm() {
    if (sendingRef.current || !review || !behavior || chosen.length === 0 || batch) return

    const parsed = new Date(occurredLocal)
    if (!occurredLocal || !Number.isFinite(parsed.getTime()) ||
        parsed.getTime() > new Date().getTime()) {
      setDateError('Selecciona una fecha y una hora válidas que no sean futuras.')
      return
    }
    const occurredAt = parsed.toISOString()
    setDateError(null)
    const snapshot: Batch = {
      behaviorId: behavior.id,
      behaviorName: behavior.name,
      points: behavior.points,
      observation: observation.trim(),
      occurredAt,
      rows: chosen.map((student) => ({
        enrollmentId: student.id,
        name: student.name,
        idempotencyKey: crypto.randomUUID(),
        status: 'pending',
        message: null,
      })),
    }

    // A partir de aquí quedan fijados los destinatarios y la conducta.
    setBatch(snapshot)
    onLockedChange(true)
    void execute(snapshot)
  }

  function finish() {
    if (sendingRef.current) return
    onLockedChange(false)
    onClose()
  }

  return (
    <AppDialog className="student-detail-block bulk-panel" label="Registro múltiple de karma" busy={busy} requireExplicitClose={batch !== null} onDismiss={finish}>
      <div className="groups-toolbar">
        <div>
          <h3>Registrar una conducta para varios alumnos</h3>
          <p className="students-note">Grupo: <strong>{groupName}</strong></p>
        </div>
        <button type="button" className="button-secondary" disabled={busy} onClick={finish}>
          {batch ? 'Finalizar' : 'Cerrar registro múltiple'}
        </button>
      </div>

      {!batch ? (
        <>
          <p className="students-note">
            Selecciona los destinatarios, la conducta y las observaciones. Antes de registrar la conducta verás el número de alumnos y los puntos por persona.
          </p>
          <form className="bulk-form" onSubmit={submitReview}>
            <fieldset disabled={review} className="bulk-students-fieldset">
              <legend>1. Alumnado destinatario ({chosen.length} seleccionados)</legend>
              <div className="bulk-selection-actions">
                <button
                  type="button" className="button-secondary"
                  onClick={() => setSelectedIds(candidates.map((student) => student.id))}
                >Seleccionar todo el grupo</button>
                <button type="button" className="button-secondary" onClick={() => setSelectedIds([])}>
                  Limpiar selección
                </button>
              </div>
              {candidates.length === 0 ? (
                <p>No hay matrículas válidas para registrar karma.</p>
              ) : (
                <div className="bulk-student-list">
                  {candidates.map((student) => (
                    <label key={student.id} className="bulk-student-choice">
                      <input
                        type="checkbox"
                        checked={selectedIds.includes(student.id)}
                        onChange={(event) => updateSelection(student.id, event.target.checked)}
                      />
                      {student.name}
                    </label>
                  ))}
                </div>
              )}
            </fieldset>

            <fieldset disabled={review || loading || catalogError !== null} className="bulk-behaviors-fieldset">
              <legend>2. Conducta común</legend>
              <div className="bulk-filter">
                {([['ALL', 'Todas'], ['POSITIVE', 'Positivas'], ['NEGATIVE', 'Negativas']] as const)
                  .map(([value, title]) => (
                    <label key={value}>
                      <input type="radio" name="bulk-filter" checked={filter === value}
                        onChange={() => { setFilter(value); setBehaviorId(null) }} />
                      {title}
                    </label>
                  ))}
              </div>
              {loading && <p role="status">Cargando conductas...</p>}
              {catalogError && <p role="alert" className="error-message">{catalogError}</p>}
              {!loading && !catalogError && (
                <>
                  <label htmlFor="bulk-behavior">Selecciona una conducta</label>
                  <select
                    id="bulk-behavior" value={behaviorId ?? ''} required
                    onChange={(event) => setBehaviorId(event.target.value ? Number(event.target.value) : null)}
                  >
                    <option value="">Selecciona una conducta...</option>
                    {available.map((entry) => (
                      <option key={entry.id} value={entry.id}>
                        {entry.name} ({signed.format(entry.points)} puntos)
                      </option>
                    ))}
                  </select>
                </>
              )}
            </fieldset>

            <div className="bulk-observation">
              <label htmlFor="bulk-occurred-at">3. Fecha y hora comunes de la conducta</label>
              <input id="bulk-occurred-at" type="datetime-local" required
                value={occurredLocal} disabled={review}
                onChange={(event) => {
                  setOccurredLocal(event.target.value)
                  setDateError(null)
                }} />
              <small className="students-note">Por defecto se utiliza el momento actual. Puedes indicar una fecha y hora anteriores.</small>
              {dateError && <p role="alert" className="error-message">{dateError}</p>}
            </div>
            <div className="bulk-observation">
              <label htmlFor="bulk-observation">4. Observaciones comunes (opcional)</label>
              <textarea
                id="bulk-observation" rows={3} maxLength={500}
                disabled={review} value={observation}
                onChange={(event) => setObservation(event.target.value)}
                placeholder="Observaciónn que aparecerá en cada movimiento..."
              />
              <small>{observation.length}/500 caracteres</small>
            </div>

            {!review ? (
              <button type="submit" disabled={!canReview}>Revisar anotación múltiple</button>
            ) : (
              <div className="bulk-confirmation" role="group" aria-label="Confirmar el registro múltiple">
                <h4>Confirmación antes de registrar</h4>
                <p><strong>{chosen.length} alumnos</strong> recibirán la conducta{' '}
                  <strong>{behavior?.name}</strong> con{' '}
                  <strong>{behavior && signed.format(behavior.points)} puntos por alumno</strong>.
                </p>
                {occurredLocal && <p>Fecha de la conducta: <strong>{occurredLocal.replace('T', ' ')}</strong></p>}
                {observation.trim() && <p>Observaciónn común: {observation.trim()}</p>}
                <p className="students-note">Cada anotación se registra y se audita individualmente. Si se produce un error, algunas pueden haberse guardado.</p>
                <div className="bulk-actions">
                  <button type="button" className="button-secondary" onClick={() => setReview(false)}>
                    Modificar selección
                  </button>
                  <button type="button" onClick={confirm}>Confirmar registro para {chosen.length} alumnos</button>
                </div>
              </div>
            )}
          </form>
        </>
      ) : (
        <div className="bulk-result" aria-live="polite">
          <h4>{busy ? 'Registrando anotaciones...' : 'Resultado del registro múltiple'}</h4>
          <p>
            <strong>{okCount} de {batch.rows.length}</strong> anotaciones confirmadas.{' '}
            Conducta: <strong>{batch.behaviorName}</strong> ({signed.format(batch.points)} puntos por alumno).
          </p>
          <div className="student-table-scroll">
            <table className="student-table">
              <thead><tr><th scope="col">Alumno/a</th><th scope="col">Estado</th><th scope="col">Detalle</th></tr></thead>
              <tbody>
                {batch.rows.map((row) => (
                  <tr key={row.enrollmentId}>
                    <td>{row.name}</td>
                    <td>{row.status === 'ok' ? 'Confirmado' : row.status === 'pending'
                      ? 'Pendiente' : row.status === 'failed' ? 'Error' : 'Sin confirmar'}</td>
                    <td>{row.message ?? '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {!busy && unresolved.length > 0 && (
            <>
              <p className="bulk-warning">
                Hay {unresolved.length} anotaciones pendientes o sin confirmar. Puedes reintentarlas con las mismas claves de idempotencia. Las anotaciones confirmadas no se volverán a enviar.
              </p>
              <button type="button" onClick={() => void execute(batch)}>
                Reintentar {unresolved.length} anotaciones pendientes
              </button>
            </>
          )}
          {!busy && unresolved.length === 0 && (
            <p className="karma-register-success" role="status">
              Todas las anotaciones están confirmadas. Puedes finalizar y comprobar los nuevos saldos.
            </p>
          )}
          <button type="button" className="button-secondary" disabled={busy} onClick={finish}>
            Finalizar y volver al grupo
          </button>
        </div>
      )}
    </AppDialog>
  )
}
