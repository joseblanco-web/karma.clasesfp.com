import { usePilotTranslation } from '../i18n'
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
  const { t, label } = usePilotTranslation()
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
      setError(t('roleWorkspace.reason_length', { min: MIN_REASON, max: MAX_REASON }))
      return
    }

    submitting.current = true
    setBusy(true)
    setError(null)

    try {
      await cancelTeacherKarmaTransaction(movement.id, cleanReason)
      onCancelled(t('roleWorkspace.movement_cancelled', { id: movement.id }))
    } catch (cause) {
      if (cause instanceof ApiRequestError && cause.status === 409) {
        // Otro proceso o docente puede haberlo anulado antes.
        onCancelled(t('roleWorkspace.movement_already_cancelled', { id: movement.id }))
      } else if (!(cause instanceof ApiRequestError)) {
        setError(
          t('roleWorkspace.no_se_ha_podido_confirmar_la_anulacion') + ' ' +
          t('roleWorkspace.antes_de_volver_a_enviarla_cierra_el_formulario') +
          t('roleWorkspace.actualiza_la_ficha_y_comprueba_el_estado_del_movimiento'),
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
    <AppDialog className="karma-cancel-panel" label={t('roleWorkspace.cancel_movement', { id: movement.id })} busy={busy} onDismiss={onClose}>
      <div className="groups-toolbar">
        <h4>{t('roleWorkspace.confirmar_la_anulacion')}</h4>
        <button type="button" className="button-secondary" disabled={busy} onClick={onClose}>
          {t('userEditor.close')}
        </button>
      </div>
      <p className="students-note">
        {t('roleWorkspace.alumno_a')}{" "} <strong>{studentName}</strong> {" "}{t('roleWorkspace.movimiento')}{movement.id}
      </p>
      <p className="karma-cancel-movement">
        <strong>{movement.behavior_name_applied}</strong>{' '}
        ({pointsFormat.format(movement.points_applied)} {" "}{t('roleWorkspace.puntos_2')}
      </p>
      <p className="karma-cancel-warning">
        {t('roleWorkspace.el_movimiento_seguira_en_el_historial_y_dejara_de_contar_para_el_saldo_la_anulacion_es_irreversible')}
      </p>

      <form className="karma-cancel-form" onSubmit={(event) => void submit(event)}>
        <label htmlFor={`cancel-reason-${movement.id}`}>{t('roleWorkspace.motivo_de_la_anulacion_obligatorio')}</label>
        <textarea
          ref={reasonInput}
          id={`cancel-reason-${movement.id}`}
          value={reason}
          onChange={(event) => {
            setReason(event.target.value)
            setError(null)
          }}
          placeholder={t('roleWorkspace.ej_anotacion_duplicada_por_error_durante_la_clase')}
          minLength={MIN_REASON}
          maxLength={MAX_REASON}
          rows={3}
          disabled={busy}
          required
          aria-describedby={`cancel-help-${movement.id}`}
        />
        <small id={`cancel-help-${movement.id}`} className="students-note">
          {cleanReason.length}/{MAX_REASON} {" "}{t('roleWorkspace.caracteres_minimo')}{" "} {MIN_REASON}).
        </small>
        {error && <p className="error-message" role="alert">{label(error)}</p>}
        <div className="karma-cancel-actions">
          <button type="button" className="button-secondary" disabled={busy} onClick={onClose}>
            {t('roleWorkspace.conservar_el_movimiento')}
          </button>
          <button type="submit" className="button-danger" disabled={busy || !valid}>
            {busy ? t('roleWorkspace.anulando') : t('roleWorkspace.confirmar_anulacion')}
          </button>
        </div>
      </form>
    </AppDialog>
  )
}
