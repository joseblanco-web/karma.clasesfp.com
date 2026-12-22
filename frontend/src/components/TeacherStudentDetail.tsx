import { usePilotTranslation } from '../i18n'
import AppDialog from './AppDialog'
import { useEffect, useState } from 'react'
import TeacherKarmaForm from './TeacherKarmaForm'
import TeacherKarmaCancellation from './TeacherKarmaCancellation'
import {
  getTeacherEnrollmentSummary,
  getTeacherEnrollmentHistory,
} from '../api/teacher'
import type { TeacherKarmaHistory, TeacherKarmaSummary } from '../api/teacher'

const PAGE_SIZES = [10, 25, 50] as const
const pointsFormat = new Intl.NumberFormat('es-ES', { signDisplay: 'exceptZero' })
const numberFormat = new Intl.NumberFormat('es-ES')

type Props = {
  enrollmentId: number
  studentName: string
  alias: string | null
  groupName: string
  onBack: () => void
}

function errorText(cause: unknown): string {
  return cause instanceof Error ? cause.message : 'Se ha producido un error de conexión.'
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function readString(value: unknown, key: string): string | null {
  if (!isRecord(value)) return null
  const field = value[key]
  return typeof field === 'string' && field.trim() ? field.trim() : null
}

function readBoolean(value: unknown, key: string): boolean {
  return isRecord(value) && value[key] === true
}

// Mostramos el nivel solo si el backend lo proporciona.
function currentLevel(summary: TeacherKarmaSummary): string | null {
  for (const field of ['level_name', 'current_level_name']) {
    const name = readString(summary, field)
    if (name) return name
  }

  for (const field of ['level', 'current_level', 'karma_level']) {
    const direct = readString(summary, field)
    if (direct) return direct
    if (isRecord(summary) && isRecord(summary[field])) {
      const nested = readString(summary[field], 'name')
      if (nested) return nested
    }
  }
  return null
}

function formatTimestamp(value: unknown, language: string): string {
  if (typeof value !== 'string' || !value) return 'Fecha no disponible'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return new Intl.DateTimeFormat(language, {
    dateStyle: 'short',
    timeStyle: 'short',
  }).format(date)
}

function formatSignedPoints(value: number): string {
  return pointsFormat.format(value)
}

/**
 * Ficha de la matrícula con saldo, nivel e historial paginado.
 * Utiliza enrollmentId para consultar el resumen y los movimientos. Desde el historial puede
 * abrir el registro o la anulación sin perder la ficha; al confirmar un cambio actualiza los
 * datos y vuelve al inicio del historial.
 */
export default function TeacherStudentDetail({
  enrollmentId,
  studentName,
  alias,
  groupName,
  onBack,
}: Props) {
  const { t, label, i18n } = usePilotTranslation()
  const [summary, setSummary] = useState<TeacherKarmaSummary | null>(null)
  const [history, setHistory] = useState<TeacherKarmaHistory | null>(null)
  const [summaryLoading, setSummaryLoading] = useState(true)
  const [historyLoading, setHistoryLoading] = useState(true)
  const [summaryError, setSummaryError] = useState<string | null>(null)
  const [historyError, setHistoryError] = useState<string | null>(null)
  const [registerOpen, setRegisterOpen] = useState(false)
  const [offset, setOffset] = useState(0)
  const [pageSize, setPageSize] = useState<number>(10)
  const [refresh, setRefresh] = useState(0)
  const [selectedMovement, setSelectedMovement] = useState<TeacherKarmaHistory['items'][number] | null>(null)
  const [cancellationNotice, setCancellationNotice] = useState<string | null>(null)

  useEffect(() => {
    let active = true
    async function loadSummary() {
      setSummaryLoading(true)
      setSummaryError(null)
      try {
        const result = await getTeacherEnrollmentSummary(enrollmentId)
        if (active) setSummary(result)
      } catch (cause) {
        if (active) {
          setSummary(null)
          setSummaryError(errorText(cause))
        }
      } finally {
        if (active) setSummaryLoading(false)
      }
    }
    void loadSummary()
    return () => { active = false }
  }, [enrollmentId, refresh])

  useEffect(() => {
    let active = true
    async function loadHistory() {
      setHistoryLoading(true)
      setHistoryError(null)
      try {
        const result = await getTeacherEnrollmentHistory(enrollmentId, offset, pageSize)
        if (active) setHistory(result)
      } catch (cause) {
        if (active) {
          setHistory(null)
          setHistoryError(errorText(cause))
        }
      } finally {
        if (active) setHistoryLoading(false)
      }
    }
    void loadHistory()
    return () => { active = false }
  }, [enrollmentId, offset, pageSize, refresh])

  const level = summary ? currentLevel(summary) : null
  const levelIndicator = summary ? readString(summary, 'level_indicator') : null
  const levelPrivileges = summary ? readString(summary, 'level_privileges') : null
  const total = history?.total ?? 0
  const from = total === 0 ? 0 : offset + 1
  const to = Math.min(offset + pageSize, total)

  return (
    <AppDialog className="student-detail" label={t('roleWorkspace.student_detail', { name: studentName })} onDismiss={onBack}>
      <div className="groups-toolbar">
        <button type="button" className="button-secondary" onClick={onBack}>
          {t('roleWorkspace.volver_al_grupo')}
        </button>
        <button
          type="button"
          className="button-secondary"
          onClick={() => setRefresh((previous) => previous + 1)}
          disabled={summaryLoading || historyLoading}
        >
          {t('roleWorkspace.actualizar_ficha')}
        </button>
      </div>

      <header className="student-detail-heading">
        <p className="eyebrow">{groupName} {t('roleWorkspace.enrollment_heading')} {enrollmentId}</p>
        <h2>{studentName}</h2>
        {(summary?.alias ?? alias) && <p className="students-note">{t('roleWorkspace.alias')}{" "} {summary?.alias ?? alias}</p>}
      </header>

      <div className="student-detail-block">
        <h3>{t('roleWorkspace.resumen_de_karma')}</h3>
        {summaryLoading && <p role="status">{t('roleWorkspace.cargando_el_resumen')}</p>}
        {summaryError && <p role="alert" className="error-message">{label(summaryError)}</p>}
        {summary && !summaryLoading && (
          <>
            <div className="karma-summary-grid">
              <div className="karma-stat karma-stat-primary">
                <span>{t('roleWorkspace.karma_actual')}</span>
                <strong>{numberFormat.format(summary.current_karma)}</strong>
              </div>
              <div className="karma-stat">
                <span>{t('system.initialShort')}</span>
                <strong>{numberFormat.format(summary.initial_karma)}</strong>
              </div>
              <div className="karma-stat">
                <span>{t('roleWorkspace.variacion_neta')}</span>
                <strong>{formatSignedPoints(summary.net_points)}</strong>
              </div>
              <div className="karma-stat">
                <span>{t('rankingView.level')}</span>
                <strong className="karma-level">{levelIndicator ? `${levelIndicator} ` : ''}{level ?? t('roleWorkspace.sin_informar')}</strong>
              </div>
            </div>
            <p className="students-note">
              {numberFormat.format(summary.valid_movements)} {" "}{t('roleWorkspace.anotaciones_validas')}{' '}
              {numberFormat.format(summary.cancelled_movements)} {" "}{t('roleWorkspace.anuladas')}
            </p>
            {levelPrivileges && <p className="students-note"><strong>{t('roleWorkspace.privilegios_del_nivel')}</strong> {levelPrivileges}</p>}
            {!level && (
              <p className="students-note">
                {t('roleWorkspace.no_se_ha_podido_determinar_el_nivel_revisa_la_configuracion_de_niveles')}
              </p>
            )}
          </>
        )}
      </div>

      <button type="button" className="button-primary" onClick={() => setRegisterOpen(true)}>{t('roleWorkspace.registrar_karma')}</button>
      {registerOpen && (
          <TeacherKarmaForm
            enrollmentId={enrollmentId}
            studentName={studentName}
            onClose={() => setRegisterOpen(false)}
            onRegistered={() => {
              setRegisterOpen(false)
              setSelectedMovement(null)
              setCancellationNotice(null)
              setOffset(0)
              setRefresh((previous) => previous + 1)
            }}
          />
      )}

      <div className="student-detail-block">
        <div className="groups-toolbar">
          <h3>{t('roleWorkspace.historial_de_movimientos')}</h3>
          {history && !historyLoading && (
            <span className="history-count">{numberFormat.format(total)} {t('roleWorkspace.total_suffix')}</span>
          )}
          <label className="students-note" htmlFor={`history-page-size-${enrollmentId}`}>
            {t('roleWorkspace.por_pagina')}{' '}
            <select
              id={`history-page-size-${enrollmentId}`}
              value={pageSize}
              disabled={historyLoading || selectedMovement !== null}
              onChange={(event) => {
                setOffset(0)
                setPageSize(Number(event.target.value))
              }}
            >
              {PAGE_SIZES.map((size) => <option key={size} value={size}>{size}</option>)}
            </select>
          </label>
        </div>

        {cancellationNotice && (
          <p className="karma-register-success" role="status">{cancellationNotice}</p>
        )}

        {selectedMovement && (
          <TeacherKarmaCancellation
            key={selectedMovement.id}
            movement={selectedMovement}
            studentName={studentName}
            onClose={() => setSelectedMovement(null)}
            onCancelled={(message) => {
              setSelectedMovement(null)
              setCancellationNotice(message)
              setOffset(0)
              setRefresh((previous) => previous + 1)
            }}
          />
        )}

        {historyLoading && <p role="status">{t('roleWorkspace.cargando_el_historial')}</p>}
        {historyError && <p role="alert" className="error-message">{label(historyError)}</p>}
        {history && !historyLoading && history.items.length === 0 && (
          <p className="groups-empty">{t('roleWorkspace.no_hay_movimientos_en_esta_pagina')}</p>
        )}
        {history && !historyLoading && history.items.length > 0 && (
          <p className="students-note">{t('roleWorkspace.la_fecha_de_la_conducta_indica_cuando_ocurrio_la_fecha_del_registro_indica_cuando_la_guardo_el_profesorado_pueden_diferir_en_los_registros_retroactivos')}</p>
        )}
        {history && !historyLoading && history.items.length > 0 && (
          <div className="student-table-scroll">
            <table className="student-table history-table">
              <thead>
                <tr>
                  <th scope="col">{t('roleWorkspace.fecha_de_la_conducta')}</th>
                  <th scope="col">{t('roleWorkspace.fecha_del_registro')}</th>
                  <th scope="col">{t('catalog.behavior')}</th>
                  <th scope="col">{t('catalog.points')}</th>
                  <th scope="col">{t('catalog.status')}</th>
                  <th scope="col">{t('catalog.actions')}</th>
                </tr>
              </thead>
              <tbody>
                {history.items.map((item) => {
                  const cancelled = readBoolean(item, 'is_cancelled')
                  const occurredAt = readString(item, 'occurred_at')
                  const createdAt = readString(item, 'created_at')
                  const observation = readString(item, 'observation')
                  const cancellationReason = readString(item, 'cancellation_reason')
                  const cancelledAt = readString(item, 'cancelled_at')
                  return (
                    <tr key={item.id} className={cancelled ? 'movement-cancelled' : undefined}>
                      <td>{formatTimestamp(occurredAt, i18n.language)}</td>
                      <td>{formatTimestamp(createdAt, i18n.language)}</td>
                      <td>
                        <strong>{item.behavior_name_applied}</strong>
                        {observation && <small className="movement-observation">{observation}</small>}
                        {cancelled && cancellationReason && (
                          <small className="movement-observation">
                            {t('roleWorkspace.motivo_de_la_anulacion')}{" "} {cancellationReason}
                          </small>
                        )}
                        {cancelled && cancelledAt && (
                          <small className="movement-observation">
                            {t('roleWorkspace.anulado_el')}{" "} {formatTimestamp(cancelledAt, i18n.language)}
                          </small>
                        )}
                      </td>
                      <td className="karma-value">{formatSignedPoints(item.points_applied)}</td>
                      <td>
                        {cancelled ? <span className="history-status-cancelled">{t('reports_void_item')}</span> : t('reports_valid_item')}
                      </td>
                      <td>
                        {!cancelled ? (
                          <button
                            type="button"
                            className="button-danger-outline student-detail-button"
                            disabled={selectedMovement !== null}
                            onClick={() => {
                              setCancellationNotice(null)
                              setSelectedMovement(item)
                            }}
                            aria-label={t('roleWorkspace.cancel_named_movement', { id: item.id, name: item.behavior_name_applied })}
                          >
                            {t('audit_action_CANCEL')}
                          </button>
                        ) : '—'}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}

        {history && !historyLoading && !historyError && total > 0 && (
          <nav className="history-pagination" aria-label={t('roleWorkspace.paginacion_del_historial')}>
            <span>{t('roleWorkspace.movimientos')}{" "} {numberFormat.format(from)}–{numberFormat.format(to)} de {numberFormat.format(total)}</span>
            <div>
              <button
                type="button"
                className="button-secondary"
                disabled={offset === 0}
                onClick={() => {
                  setSelectedMovement(null)
                  setOffset((previous) => Math.max(0, previous - pageSize))
                }}
              >
                {t('roleWorkspace.anteriores')}
              </button>
              <button
                type="button"
                className="button-secondary"
                disabled={offset + pageSize >= total}
                onClick={() => {
                  setSelectedMovement(null)
                  setOffset((previous) => previous + pageSize)
                }}
              >
                {t('roleWorkspace.siguientes')}
              </button>
            </div>
          </nav>
        )}
      </div>
    </AppDialog>
  )
}
