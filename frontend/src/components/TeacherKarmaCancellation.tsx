import AppDialog from './AppDialog'
import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'

import { ApiRequestError } from '../api/auth'
import { cancelTeacherKarmaTransaction } from '../api/teacher'
import type { TeacherKarmaHistory } from '../api/teacher'

type Movement = TeacherKarmaHistory['items'][number]

type Props = {
  movement: Movement
  studentName: string
  onClose: () => void
  onCancelled: (message: string) => void
}

const MIN_REASON = 10
const MAX_REASON = 500
const pointsFormat = new Intl.NumberFormat('es-ES', { signDisplay: 'exceptZero' })

function errorText(cause: unknown): string {
  return cause instanceof Error ? cause.message : 'Se ha producido un error de conexión.'
}

/**
 * Confirmación de la anulación de un movimiento del historial.
 * Recibe el movimiento y el nombre del estudiante, exige un motivo y comunica el resultado
 * mediante onCancelled. Distingue la anulación confirmada, un movimiento ya anulado y una
 * respuesta cuyo resultado debe comprobarse en la ficha.
 */
export default function TeacherKarmaCancellation({
  movement,
  studentName,
  onClose,
  onCancelled,
}: Props) {
  const [reason, setReason] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const submitting = useRef(false)
  const reasonInput = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    reasonInput.current?.focus()
  }, [])

  const cleanReason = reason.trim()
  const valid = cleanReason.length >= MIN_REASON && cleanReason.length <= MAX_REASON

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (submitting.current) return

    if (!valid) {
      setError(`El motivo debe tener entre ${MIN_REASON} i ${MAX_REASON} caracteres.`)
      return
    }

    submitting.current = true
    setBusy(true)
    setError(null)

    try {
      await cancelTeacherKarmaTransaction(movement.id, cleanReason)
      onCancelled(`Movimiento #${movement.id} anulado correctamente. Se ha actualizado el saldo.`)
    } catch (cause) {
      if (cause instanceof ApiRequestError && cause.status === 409) {
        // Otro proceso o docente puede haberlo anulado antes.
        onCancelled(`El movimiento #${movement.id} ya estaba anulado. Historial actualizado.`)
      } else if (!(cause instanceof ApiRequestError)) {
        setError(
          'No se ha podido confirmar la anulación. ' +
          'Antes de volver a enviarla, cierra el formulario, ' +
          'actualiza la ficha y comprueba el estado del movimiento.',
        )
      } else {
        setError(errorText(cause))
      }
    } finally {
      submitting.current = false
      setBusy(false)
    }
  }

  return (
    <AppDialog className="karma-cancel-panel" label={`Anular movimiento ${movement.id}`} busy={busy} onDismiss={onClose}>
      <div className="groups-toolbar">
        <h4>Confirmar la anulación</h4>
        <button type="button" className="button-secondary" disabled={busy} onClick={onClose}>
          Cerrar
        </button>
      </div>
      <p className="students-note">
        Alumno/a: <strong>{studentName}</strong> · Movimiento #{movement.id}
      </p>
      <p className="karma-cancel-movement">
        <strong>{movement.behavior_name_applied}</strong>{' '}
        ({pointsFormat.format(movement.points_applied)} puntos)
      </p>
      <p className="karma-cancel-warning">
        El movimiento seguirá en el historial y dejará de contar para el saldo. La anulación es irreversible.
      </p>

      <form className="karma-cancel-form" onSubmit={(event) => void submit(event)}>
        <label htmlFor={`cancel-reason-${movement.id}`}>Motivo de la anulación (obligatorio)</label>
        <textarea
          ref={reasonInput}
          id={`cancel-reason-${movement.id}`}
          value={reason}
          onChange={(event) => {
            setReason(event.target.value)
            setError(null)
          }}
          placeholder="Ej.: Anotación duplicada por error durante la clase"
          minLength={MIN_REASON}
          maxLength={MAX_REASON}
          rows={3}
          disabled={busy}
          required
          aria-describedby={`cancel-help-${movement.id}`}
        />
        <small id={`cancel-help-${movement.id}`} className="students-note">
          {cleanReason.length}/{MAX_REASON} caracteres (mínimo {MIN_REASON}).
        </small>
        {error && <p className="error-message" role="alert">{error}</p>}
        <div className="karma-cancel-actions">
          <button type="button" className="button-secondary" disabled={busy} onClick={onClose}>
            Conservar el movimiento
          </button>
          <button type="submit" className="button-danger" disabled={busy || !valid}>
            {busy ? 'Anulando...' : 'Confirmar anulación'}
          </button>
        </div>
      </form>
    </AppDialog>
  )
}
