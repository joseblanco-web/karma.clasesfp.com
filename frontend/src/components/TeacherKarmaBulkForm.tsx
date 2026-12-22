import { usePilotTranslation } from '../i18n'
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
  const { t, label } = usePilotTranslation()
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
                    : t('roleWorkspace.resultado_sin_confirmar_conexion_o_servidor_reintenta_con_la_misma_clave'),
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
    <AppDialog className="student-detail-block bulk-panel" label={t('roleWorkspace.registro_multiple_de_karma')} busy={busy} requireExplicitClose={batch !== null} onDismiss={finish}>
      <div className="groups-toolbar">
        <div>
          <h3>{t('roleWorkspace.registrar_una_conducta_para_varios_alumnos')}</h3>
          <p className="students-note">{t('roleWorkspace.grupo')}{" "} <strong>{groupName}</strong></p>
        </div>
        <button type="button" className="button-secondary" disabled={busy} onClick={finish}>
          {batch ? t('roleWorkspace.finalizar') : t('roleWorkspace.cerrar_registro_multiple')}
        </button>
      </div>

      {!batch ? (
        <>
          <p className="students-note">
            {t('roleWorkspace.selecciona_los_destinatarios_la_conducta_y_las_observaciones_antes_de_registrar_la_conducta_veras_el_numero_de_alumnos_y_los_puntos_por_persona')}
          </p>
          <form className="bulk-form" onSubmit={submitReview}>
            <fieldset disabled={review} className="bulk-students-fieldset">
              <legend>{t('roleWorkspace.1_alumnado_destinatario')}{chosen.length} {" "}{t('roleWorkspace.seleccionados')}</legend>
              <div className="bulk-selection-actions">
                <button
                  type="button" className="button-secondary"
                  onClick={() => setSelectedIds(candidates.map((student) => student.id))}
                >{t('roleWorkspace.seleccionar_todo_el_grupo')}</button>
                <button type="button" className="button-secondary" onClick={() => setSelectedIds([])}>
                  {t('roleWorkspace.limpiar_seleccion')}
                </button>
              </div>
              {candidates.length === 0 ? (
                <p>{t('roleWorkspace.no_hay_matriculas_validas_para_registrar_karma')}</p>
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
              <legend>{t('roleWorkspace.2_conducta_comun')}</legend>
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
              {loading && <p role="status">{t('roleWorkspace.cargando_conductas')}</p>}
              {catalogError && <p role="alert" className="error-message">{label(catalogError)}</p>}
              {!loading && !catalogError && (
                <>
                  <label htmlFor="bulk-behavior">{t('roleWorkspace.selecciona_una_conducta')}</label>
                  <select
                    id="bulk-behavior" value={behaviorId ?? ''} required
                    onChange={(event) => setBehaviorId(event.target.value ? Number(event.target.value) : null)}
                  >
                    <option value="">{t('roleWorkspace.selecciona_una_conducta_2')}</option>
                    {available.map((entry) => (
                      <option key={entry.id} value={entry.id}>
                        {entry.name} ({signed.format(entry.points)} {" "}{t('roleWorkspace.puntos_2')}
                      </option>
                    ))}
                  </select>
                </>
              )}
            </fieldset>

            <div className="bulk-observation">
              <label htmlFor="bulk-occurred-at">{t('roleWorkspace.3_fecha_y_hora_comunes_de_la_conducta')}</label>
              <input id="bulk-occurred-at" type="datetime-local" required
                value={occurredLocal} disabled={review}
                onChange={(event) => {
                  setOccurredLocal(event.target.value)
                  setDateError(null)
                }} />
              <small className="students-note">{t('roleWorkspace.por_defecto_se_utiliza_el_momento_actual_puedes_indicar_una_fecha_y_hora_anteriores')}</small>
              {dateError && <p role="alert" className="error-message">{label(dateError)}</p>}
            </div>
            <div className="bulk-observation">
              <label htmlFor="bulk-observation">{t('roleWorkspace.4_observaciones_comunes_opcional')}</label>
              <textarea
                id="bulk-observation" rows={3} maxLength={500}
                disabled={review} value={observation}
                onChange={(event) => setObservation(event.target.value)}
                placeholder={t('roleWorkspace.observacionn_que_aparecera_en_cada_movimiento')}
              />
              <small>{observation.length}{t('roleWorkspace.500_caracteres')}</small>
            </div>

            {!review ? (
              <button type="submit" disabled={!canReview}>{t('roleWorkspace.revisar_anotacion_multiple')}</button>
            ) : (
              <div className="bulk-confirmation" role="group" aria-label={t('roleWorkspace.confirmar_el_registro_multiple')}>
                <h4>{t('roleWorkspace.confirmacion_antes_de_registrar')}</h4>
                <p><strong>{chosen.length} {" "}{t('roleWorkspace.alumnos')}</strong> {" "}{t('roleWorkspace.recibiran_la_conducta')}{' '}
                  <strong>{behavior?.name}</strong> {" "}{t('roleWorkspace.con')}{' '}
                  <strong>{behavior && signed.format(behavior.points)} {" "}{t('roleWorkspace.puntos_por_alumno')}</strong>{t('roleWorkspace.text')}
                </p>
                {occurredLocal && <p>{t('roleWorkspace.fecha_de_la_conducta_2')}{" "} <strong>{occurredLocal.replace('T', ' ')}</strong></p>}
                {observation.trim() && <p>{t('roleWorkspace.observacionn_comun')}{" "} {observation.trim()}</p>}
                <p className="students-note">{t('roleWorkspace.cada_anotacion_se_registra_y_se_audita_individualmente_si_se_produce_un_error_algunas_pueden_haberse_guardado')}</p>
                <div className="bulk-actions">
                  <button type="button" className="button-secondary" onClick={() => setReview(false)}>
                    {t('roleWorkspace.modificar_seleccion')}
                  </button>
                  <button type="button" onClick={confirm}>{t('roleWorkspace.confirmar_registro_para')}{" "} {chosen.length} {" "}{t('roleWorkspace.alumnos')}</button>
                </div>
              </div>
            )}
          </form>
        </>
      ) : (
        <div className="bulk-result" aria-live="polite">
          <h4>{busy ? t('roleWorkspace.registrando_anotaciones') : t('roleWorkspace.resultado_del_registro_multiple')}</h4>
          <p>
            <strong>{okCount} de {batch.rows.length}</strong> {" "}{t('roleWorkspace.anotaciones_confirmadas')}{' '}
            {t('roleWorkspace.behavior_heading')} <strong>{batch.behaviorName}</strong> ({signed.format(batch.points)} {" "}{t('roleWorkspace.puntos_por_alumno_2')}
          </p>
          <div className="student-table-scroll">
            <table className="student-table">
              <thead><tr><th scope="col">{t('rankingView.student')}</th><th scope="col">{t('catalog.status')}</th><th scope="col">{t('roleWorkspace.detalle')}</th></tr></thead>
              <tbody>
                {batch.rows.map((row) => (
                  <tr key={row.enrollmentId}>
                    <td>{row.name}</td>
                    <td>{row.status === 'ok' ? t('roleWorkspace.confirmado') : row.status === 'pending'
                      ? t('roleWorkspace.pendiente') : row.status === 'failed' ? 'Error' : t('roleWorkspace.sin_confirmar')}</td>
                    <td>{row.message ?? '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {!busy && unresolved.length > 0 && (
            <>
              <p className="bulk-warning">
                {t('roleWorkspace.hay')}{" "} {unresolved.length} {" "}{t('roleWorkspace.anotaciones_pendientes_o_sin_confirmar_puedes_reintentarlas_con_las_mismas_claves_de_idempotencia_las_anotaciones_confirmadas_no_se_volveran_a_enviar')}
              </p>
              <button type="button" onClick={() => void execute(batch)}>
                {t('roleWorkspace.reintentar')}{" "} {unresolved.length} {" "}{t('roleWorkspace.anotaciones_pendientes')}
              </button>
            </>
          )}
          {!busy && unresolved.length === 0 && (
            <p className="karma-register-success" role="status">
              {t('roleWorkspace.todas_las_anotaciones_estan_confirmadas_puedes_finalizar_y_comprobar_los_nuevos_saldos')}
            </p>
          )}
          <button type="button" className="button-secondary" disabled={busy} onClick={finish}>
            {t('roleWorkspace.finalizar_y_volver_al_grupo')}
          </button>
        </div>
      )}
    </AppDialog>
  )
}
