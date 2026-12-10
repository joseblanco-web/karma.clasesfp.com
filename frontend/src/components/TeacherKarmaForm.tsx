import AppDialog from './AppDialog'
import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'

import { ApiRequestError } from '../api/auth'
import { getTeacherBehaviors, registerTeacherKarma } from '../api/teacher'
import type { TeacherBehavior } from '../api/teacher'

type Props = {
  enrollmentId: number
  studentName: string
  onRegistered: () => void
  onClose: () => void
}

type Filter = 'ALL' | 'POSITIVE' | 'NEGATIVE'
type PendingRequest = { signature: string; key: string }

const signed = new Intl.NumberFormat('es-ES', { signDisplay: 'exceptZero' })

function message(cause: unknown): string {
  return cause instanceof Error ? cause.message : 'Error de conexión.'
}

function localNow(): string {
  const now = new Date()
  const offset = now.getTimezoneOffset() * 60_000
  return new Date(now.getTime() - offset).toISOString().slice(0, 16)
}

/**
 * Registro de una conducta para una matrícula.
 * Carga el catálogo docente y prepara la fecha de la conducta y la observación. Conserva una
 * clave de idempotencia para reintentar la misma petición cuando el resultado es incierto.
 * onRegistered permite refrescar la vista de origen.
 */
export default function TeacherKarmaForm({
  enrollmentId,
  studentName,
  onRegistered,
  onClose,
}: Props) {
  const [behaviors, setBehaviors] = useState<TeacherBehavior[]>([])
  const [loading, setLoading] = useState(true)
  const [listError, setListError] = useState<string | null>(null)
  const [filter, setFilter] = useState<Filter>('ALL')
  const [behaviorId, setBehaviorId] = useState<number | null>(null)
  const [observation, setObservation] = useState('')
  const [occurredLocal, setOccurredLocal] = useState(localNow)
  const [busy, setBusy] = useState(false)
  const [submitError, setSubmitError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)
  const [reload, setReload] = useState(0)

  // Reutilizamos la misma clave cuando se reintenta exactamente la misma
  // petición. Así el servidor evita movimientos duplicados.
  const pending = useRef<PendingRequest | null>(null)
  const submitting = useRef(false)

  useEffect(() => {
    let active = true
    async function load() {
      setLoading(true)
      setListError(null)
      try {
        const data = await getTeacherBehaviors()
        if (active) setBehaviors(data)
      } catch (cause) {
        if (active) {
          setListError(message(cause))
          setBehaviors([])
        }
      } finally {
        if (active) setLoading(false)
      }
    }
    void load()
    return () => { active = false }
  }, [reload])

  const available = behaviors.filter(
    (behavior) => filter === 'ALL' || behavior.type === filter,
  )
  const selected = behaviors.find((behavior) => behavior.id === behaviorId) ?? null

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!selected || submitting.current) return

    const note = observation.trim()
    const parsed = new Date(occurredLocal)
    if (!occurredLocal || !Number.isFinite(parsed.getTime()) ||
        parsed.getTime() > new Date().getTime()) {
      setSubmitError('Selecciona una fecha y una hora válidas que no sean futuras.')
      return
    }
    const occurredAt = parsed.toISOString()
    const signature = JSON.stringify([enrollmentId, selected.id, note, occurredAt])
    if (!pending.current || pending.current.signature !== signature) {
      pending.current = { signature, key: crypto.randomUUID() }
    }

    submitting.current = true
    setBusy(true)
    setSubmitError(null)
    setSuccess(null)

    try {
      const result = await registerTeacherKarma(
        enrollmentId, selected.id, note, pending.current.key, occurredAt,
      )
      pending.current = null
      setBehaviorId(null)
      setObservation('')
      setOccurredLocal(localNow())
      setSuccess(
        `Anotación registrada: ${result.behavior_name_applied} (${signed.format(result.points_applied)} puntos).`,
      )
      onRegistered()
    } catch (cause) {
      setSubmitError(message(cause))
      if (!(cause instanceof ApiRequestError)) {
        setSubmitError(
          'No se ha podido confirmar el resultado de la petición. ' +
          'Revisa el historial antes de reintentarla. Si repites exactamente ' +
          'la misma anotación, se reutilizará la clave de seguridad.',
        )
      }
    } finally {
      submitting.current = false
      setBusy(false)
    }
  }

  return (
    <AppDialog className="student-detail-block" label={`Registrar karma para ${studentName}`} busy={busy} onDismiss={onClose}>
      <div className="groups-toolbar">
        <h3>Registrar conducta</h3>
        <button type="button" className="button-secondary" disabled={busy} onClick={onClose}>Cerrar</button>
        <button
          type="button"
          className="button-secondary"
          disabled={loading || busy}
          onClick={() => setReload((previous) => previous + 1)}
        >
          Actualizar conductas
        </button>
      </div>
      <p className="students-note">
        Estás registrando una conducta para <strong>{studentName}</strong>. Los puntos se aplicarán automáticamente según el catálogo.
      </p>

      {loading && <p role="status">Cargando conductas...</p>}
      {listError && <p role="alert" className="error-message">{listError}</p>}
      {!loading && !listError && behaviors.length === 0 && (
        <p className="groups-empty">No hay conductas activas disponibles.</p>
      )}

      {!loading && !listError && behaviors.length > 0 && (
        <form className="karma-register-form" onSubmit={(event) => void handleSubmit(event)}>
          <fieldset className="karma-filter-fieldset" disabled={busy}>
            <legend>Tipo de conducta</legend>
            {([
              ['ALL', 'Todas'],
              ['POSITIVE', 'Positivas'],
              ['NEGATIVE', 'Negativas'],
            ] as const).map(([value, label]) => (
              <label key={value}>
                <input
                  type="radio"
                  name={`karma-filter-${enrollmentId}`}
                  value={value}
                  checked={filter === value}
                  onChange={() => {
                    setFilter(value)
                    setBehaviorId(null)
                    setSubmitError(null)
                    setSuccess(null)
                  }}
                />
                {label}
              </label>
            ))}
          </fieldset>

          <label htmlFor={`karma-behavior-${enrollmentId}`}>Conducta</label>
          <select
            id={`karma-behavior-${enrollmentId}`}
            value={behaviorId ?? ''}
            onChange={(event) => {
              setBehaviorId(event.target.value ? Number(event.target.value) : null)
              setSubmitError(null)
              setSuccess(null)
            }}
            disabled={busy || available.length === 0}
            required
          >
            <option value="">Selecciona una conducta...</option>
            {available.map((behavior) => (
              <option key={behavior.id} value={behavior.id}>
                {behavior.name} ({signed.format(behavior.points)} puntos)
              </option>
            ))}
          </select>

          {selected && (
            <p className="karma-register-preview" role="status">
              {selected.type === 'POSITIVE' ? 'Positiva' : 'Negativa'}:
              {' '}<strong>{signed.format(selected.points)} puntos</strong>
            </p>
          )}

          <div className="karma-retroactive">
            <label htmlFor={`karma-occurred-${enrollmentId}`}>Fecha y hora de la conducta</label>
            <input id={`karma-occurred-${enrollmentId}`} type="datetime-local"
              value={occurredLocal} required disabled={busy}
              onChange={(event) => { setOccurredLocal(event.target.value); setSubmitError(null) }} />
            <small className="students-note">Por defecto se utiliza el momento actual. Puedes indicar una fecha y hora anteriores. La fecha del registro se conserva por separado.</small>
          </div>

          <label htmlFor={`karma-observation-${enrollmentId}`}>
            Observaciones (opcional)
          </label>
          <textarea
            id={`karma-observation-${enrollmentId}`}
            value={observation}
            maxLength={500}
            rows={3}
            disabled={busy}
            onChange={(event) => {
              setObservation(event.target.value)
              setSubmitError(null)
              setSuccess(null)
            }}
            placeholder="Escribe una observación breve si es necesario..."
          />
          <small className="students-note">{observation.length}/500 caracteres</small>

          <button type="submit" disabled={busy || !selected}>
            {busy ? 'Registrando...' : 'Registrar Karma'}
          </button>
        </form>
      )}
      {submitError && <p role="alert" className="error-message">{submitError}</p>}
      {success && <p role="status" className="karma-register-success">{success}</p>}
    </AppDialog>
  )
}
