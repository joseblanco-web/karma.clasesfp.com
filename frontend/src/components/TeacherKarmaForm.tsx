import { usePilotTranslation } from '../i18n'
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
  const { t, label } = usePilotTranslation()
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
        t('roleWorkspace.points_registered', { behavior: result.behavior_name_applied, points: signed.format(result.points_applied) }),
      )
      onRegistered()
    } catch (cause) {
      setSubmitError(message(cause))
      if (!(cause instanceof ApiRequestError)) {
        setSubmitError(
          t('roleWorkspace.no_se_ha_podido_confirmar_el_resultado_de_la_peticion') + ' ' +
          t('roleWorkspace.revisa_el_historial_antes_de_reintentarla_si_repites_exactamente') +
          t('roleWorkspace.la_misma_anotacion_se_reutilizara_la_clave_de_seguridad'),
        )
      }
    } finally {
      submitting.current = false
      setBusy(false)
    }
  }

  return (
    <AppDialog className="student-detail-block" label={t('roleWorkspace.register_for', { name: studentName })} busy={busy} onDismiss={onClose}>
      <div className="groups-toolbar">
        <h3>{t('roleWorkspace.registrar_conducta')}</h3>
        <button type="button" className="button-secondary" disabled={busy} onClick={onClose}>{t('userEditor.close')}</button>
        <button
          type="button"
          className="button-secondary"
          disabled={loading || busy}
          onClick={() => setReload((previous) => previous + 1)}
        >
          {t('roleWorkspace.actualizar_conductas')}
        </button>
      </div>
      <p className="students-note">
        {t('roleWorkspace.estas_registrando_una_conducta_para')}{" "} <strong>{studentName}</strong>{t('roleWorkspace.los_puntos_se_aplicaran_automaticamente_segun_el_catalogo')}
      </p>

      {loading && <p role="status">{t('roleWorkspace.cargando_conductas')}</p>}
      {listError && <p role="alert" className="error-message">{label(listError)}</p>}
      {!loading && !listError && behaviors.length === 0 && (
        <p className="groups-empty">{t('roleWorkspace.no_hay_conductas_activas_disponibles')}</p>
      )}

      {!loading && !listError && behaviors.length > 0 && (
        <form className="karma-register-form" onSubmit={(event) => void handleSubmit(event)}>
          <fieldset className="karma-filter-fieldset" disabled={busy}>
            <legend>{t('roleWorkspace.tipo_de_conducta')}</legend>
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

          <label htmlFor={`karma-behavior-${enrollmentId}`}>{t('catalog.behavior')}</label>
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
            <option value="">{t('roleWorkspace.selecciona_una_conducta_2')}</option>
            {available.map((behavior) => (
              <option key={behavior.id} value={behavior.id}>
                {behavior.name} ({signed.format(behavior.points)} {" "}{t('roleWorkspace.puntos_2')}
              </option>
            ))}
          </select>

          {selected && (
            <p className="karma-register-preview" role="status">
              {selected.type === 'POSITIVE' ? t('catalog.positive') : t('catalog.negative')}:
              {' '}<strong>{signed.format(selected.points)} {" "}{t('roleWorkspace.puntos')}</strong>
            </p>
          )}

          <div className="karma-retroactive">
            <label htmlFor={`karma-occurred-${enrollmentId}`}>{t('roleWorkspace.fecha_y_hora_de_la_conducta')}</label>
            <input id={`karma-occurred-${enrollmentId}`} type="datetime-local"
              value={occurredLocal} required disabled={busy}
              onChange={(event) => { setOccurredLocal(event.target.value); setSubmitError(null) }} />
            <small className="students-note">{t('roleWorkspace.por_defecto_se_utiliza_el_momento_actual_puedes_indicar_una_fecha_y_hora_anteriores_la_fecha_del_registro_se_conserva_por_separado')}</small>
          </div>

          <label htmlFor={`karma-observation-${enrollmentId}`}>
            {t('roleWorkspace.observaciones_opcional')}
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
            placeholder={t('roleWorkspace.escribe_una_observacion_breve_si_es_necesario')}
          />
          <small className="students-note">{observation.length}{t('roleWorkspace.500_caracteres')}</small>

          <button type="submit" disabled={busy || !selected}>
            {busy ? t('roleWorkspace.registrando') : t('roleWorkspace.registrar_karma')}
          </button>
        </form>
      )}
      {submitError && <p role="alert" className="error-message">{label(submitError)}</p>}
      {success && <p role="status" className="karma-register-success">{success}</p>}
    </AppDialog>
  )
}
