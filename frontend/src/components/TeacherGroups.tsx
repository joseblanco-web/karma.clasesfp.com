import { usePilotTranslation } from '../i18n'
import { useEffect, useState } from 'react'
import TeacherStudentDetail from './TeacherStudentDetail'
import TeacherKarmaForm from './TeacherKarmaForm'
import TeacherKarmaBulkForm from './TeacherKarmaBulkForm'
import ClassroomCredentialsExport from './ClassroomCredentialsExport'
import TeacherGroupSummary from './TeacherGroupSummary'
import GroupHistoryExport from './GroupHistoryExport'
import {
  getTeacherGroups,
  getTeacherGroupStudents,
} from '../api/teacher'
import type { TeacherGroup, TeacherStudent } from '../api/teacher'

// Lectura defensiva de los nombres. Los tipos se definen en schema.d.ts.
// El backend puede exponer el nombre desglosado o el nombre completo en un solo campo.
function textField(value: object, key: string): string | null {
  if (!(key in value)) return null
  const field = value[key]
  return typeof field === 'string' && field.trim() ? field.trim() : null
}

function numberField(value: object, key: string): number | null {
  if (!(key in value)) return null
  const field = value[key]
  return typeof field === 'number' ? field : null
}

function studentName(student: TeacherStudent): string {
  const full = [
    textField(student, 'first_name'),
    textField(student, 'last_name'),
  ].filter(Boolean).join(' ')

  return (
    textField(student, 'student_full_name') ??
    textField(student, 'student_name') ??
    textField(student, 'full_name') ??
    (full || null) ??
    textField(student, 'name') ??
    textField(student, 'alias') ??
    'Estudiante'
  )
}

// Ordenación alfabética por apellidos, con independencia del orden de la respuesta de la API.
const studentCollator = new Intl.Collator('es-ES', { sensitivity: 'base', numeric: true })

function sortedStudents(students: TeacherStudent[]): TeacherStudent[] {
  // El campo se muestra como «apellidos nombre». Usamos ese mismo valor
  // como clave para que el orden coincida con lo que muestra la tabla.
  return [...students].sort((a, b) =>
    studentCollator.compare(studentName(a), studentName(b)),
  )
}

function errorText(cause: unknown): string {
  return cause instanceof Error ? cause.message : 'Se ha producido un error de conexión.'
}

/**
 * Selección de grupo y punto de entrada al trabajo de aula.
 * Carga el alumnado del grupo elegido y coordina fichas, estadísticas, exportaciones y registros
 * individuales o múltiples. onBulkLockChanged comunica al panel principal cuándo debe mantener al
 * docente en la sección.
 */
export default function TeacherGroups({ onBulkLockChanged }: { onBulkLockChanged?: (locked: boolean) => void }) {
  const { t, label, i18n } = usePilotTranslation()
  const [groups, setGroups] = useState<TeacherGroup[]>([])
  const [students, setStudents] = useState<TeacherStudent[]>([])
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [loadingGroups, setLoadingGroups] = useState(true)
  const [loadingStudents, setLoadingStudents] = useState(false)
  const [groupError, setGroupError] = useState<string | null>(null)
  const [studentError, setStudentError] = useState<string | null>(null)
  const [refreshGroups, setRefreshGroups] = useState(0)
  const [refreshStudents, setRefreshStudents] = useState(0)
  const [openEnrollmentId, setOpenEnrollmentId] = useState<number | null>(null)
  const [quickEnrollmentId, setQuickEnrollmentId] = useState<number | null>(null)
  const [bulkOpen, setBulkOpen] = useState(false)
  const [bulkLocked, setBulkLocked] = useState(false)
  const [groupTab, setGroupTab] = useState<'students' | 'statistics'>('students')

  useEffect(() => {
    let active = true
    async function loadGroups() {
      setLoadingGroups(true)
      setGroupError(null)
      try {
        const found = await getTeacherGroups()
        if (!active) return
        setGroups(found)
        setSelectedId((previous) => {
          if (previous !== null && !found.some((group) => group.id === previous)) {
            return null
          }
          return previous
        })
      } catch (cause) {
        if (active) {
          setGroups([])
          setStudents([])
          setSelectedId(null)
          setOpenEnrollmentId(null)
          setQuickEnrollmentId(null)
          setGroupError(errorText(cause))
        }
      } finally {
        if (active) setLoadingGroups(false)
      }
    }
    void loadGroups()
    return () => { active = false }
  }, [refreshGroups])

  useEffect(() => {
    if (selectedId === null) return
    let active = true
    const groupId = selectedId

    async function loadStudents() {
      setLoadingStudents(true)
      setStudentError(null)
      try {
        const found = await getTeacherGroupStudents(groupId)
        if (active) setStudents(sortedStudents(found))
      } catch (cause) {
        if (active) {
          setStudents([])
          setStudentError(errorText(cause))
        }
      } finally {
        if (active) setLoadingStudents(false)
      }
    }

    void loadStudents()
    return () => { active = false }
  }, [selectedId, refreshStudents])

  function selectGroup(id: number) {
    if (id === selectedId || bulkLocked) return
    setBulkOpen(false)
    setStudents([])
    setStudentError(null)
    setOpenEnrollmentId(null)
    setQuickEnrollmentId(null)
    setGroupTab('students')
    setSelectedId(id)
  }

  const selected = groups.find((group) => group.id === selectedId)
  const selectedStudent = openEnrollmentId === null
    ? null
    : students.find((student) => numberField(student, 'enrollment_id') === openEnrollmentId) ?? null
  const quickStudent = quickEnrollmentId === null
    ? null
    : students.find((student) => numberField(student, 'enrollment_id') === quickEnrollmentId) ?? null
  const formatPoints = new Intl.NumberFormat(i18n.language)

  return (
    <section className="teacher-groups-panel" aria-label={t('my_groups')}>
      <div className="groups-toolbar">
        <h2>{t('roleWorkspace.grupos_asignados')}</h2>
        <button
          type="button"
          className="button-secondary"
          onClick={() => setRefreshGroups((n) => n + 1)}
          disabled={loadingGroups || bulkLocked}
        >
          {t('roleWorkspace.actualizar_grupos')}
        </button>
      </div>

      {groupError && <p role="alert" className="error-message">{label(groupError)}</p>}
      {loadingGroups && <p role="status">{t('roleWorkspace.cargando_tus_grupos')}</p>}
      {!loadingGroups && !groupError && groups.length === 0 && (
        <p className="groups-empty">
          {t('roleWorkspace.no_tienes_grupos_docentes_activos_asignados_en_el_curso_actual')}
        </p>
      )}

      {!loadingGroups && groups.length > 0 && (
        <div className="groups-picker" aria-label={t('roleWorkspace.selecciona_un_grupo')}>
          {groups.map((group) => (
            <button
              key={group.id}
              type="button"
              className={`group-choice${group.id === selectedId ? ' group-choice-active' : ''}`}
              aria-pressed={group.id === selectedId}
              disabled={bulkLocked}
              onClick={() => selectGroup(group.id)}
            >
              <strong>{group.name}</strong>
              <span>{t('roleWorkspace.curso')}{" "} {group.academic_year}</span>
              <small>{group.active_students} {" "}{t('roleWorkspace.alumnos_activos_2')}</small>
            </button>
          ))}
        </div>
      )}

      {!loadingGroups && groups.length > 0 && selectedId === null && (
        <p className="groups-empty">{t('roleWorkspace.selecciona_un_grupo_para_consultar_su_alumnado')}</p>
      )}

      {selected && selectedStudent && openEnrollmentId !== null && (
        <TeacherStudentDetail
          key={openEnrollmentId}
          enrollmentId={openEnrollmentId}
          studentName={studentName(selectedStudent)}
          alias={textField(selectedStudent, 'alias')}
          groupName={selected.name}
          onBack={() => {
            setOpenEnrollmentId(null)
            setRefreshStudents((previous) => previous + 1)
          }}
        />
      )}
      {selected && (
        <>
        <div className="group-view-tabs" role="tablist" aria-label={t('roleWorkspace.vista_del_grupo')}>
          <button type="button" role="tab" aria-selected={groupTab === 'students'} className={groupTab === 'students' ? 'button-primary' : 'button-secondary'} disabled={bulkLocked} onClick={() => setGroupTab('students')}>{t('userEditor.student')}</button>
          <button type="button" role="tab" aria-selected={groupTab === 'statistics'} className={groupTab === 'statistics' ? 'button-primary' : 'button-secondary'} disabled={bulkLocked || bulkOpen} onClick={() => setGroupTab('statistics')}>{t('roleWorkspace.estadisticas')}</button>
        </div>
        {groupTab === 'statistics' ? (
          <TeacherGroupSummary groupId={selected.id} revision={refreshStudents} />
        ) : <div className="students-card">
          <div className="groups-toolbar">
            <div>
              <h2>{t('roleWorkspace.alumnado_de')}{" "} {selected.name}</h2>
              <p className="students-note">{t('roleWorkspace.puntuacion_actual_segun_el_registro_del_servidor')}</p>
            </div>
            <div className="bulk-actions">
              <button
                type="button" className="button-secondary"
                disabled={loadingStudents || bulkLocked}
                onClick={() => setRefreshStudents((n) => n + 1)}
              >{t('roleWorkspace.actualizar_alumnado')}</button>
              <GroupHistoryExport groupId={selected.id} disabled={loadingStudents || bulkLocked || bulkOpen} />
              <ClassroomCredentialsExport groupId={selected.id} groupName={selected.name}
                disabled={loadingStudents || bulkLocked || bulkOpen || students.length === 0} />
              <button
                type="button" disabled={loadingStudents || bulkLocked || students.length === 0}
                onClick={() => setBulkOpen((previous) => !previous)}
              >{bulkOpen ? t('roleWorkspace.cerrar_registro_multiple') : t('roleWorkspace.registro_multiple_de_karma')}</button>
            </div>
          </div>

          {bulkOpen && (students.length > 0 || bulkLocked) && (
            <TeacherKarmaBulkForm
              groupName={selected.name}
              students={students}
              onClose={() => setBulkOpen(false)}
              onLockedChange={(locked) => {
                setBulkLocked(locked)
                onBulkLockChanged?.(locked)
              }}
              onDataChanged={() => setRefreshStudents((previous) => previous + 1)}
            />
          )}
          {studentError && <p role="alert" className="error-message">{label(studentError)}</p>}
          {loadingStudents && <p role="status">{t('roleWorkspace.cargando_el_alumnado')}</p>}
          {!loadingStudents && !studentError && students.length === 0 && (
            <p className="groups-empty">{t('roleWorkspace.este_grupo_no_tiene_matriculas_activas')}</p>
          )}
          {!studentError && students.length > 0 && (
            <div className="student-table-scroll">
              <table className="student-table">
                <thead>
                  <tr><th scope="col">{t('rankingView.student')}</th><th scope="col">{t('rankingView.alias')}</th><th scope="col">{t('roleWorkspace.karma_actual')}</th><th scope="col">{t('rankingView.level')}</th><th scope="col">{t('catalog.actions')}</th></tr>
                </thead>
                <tbody>
                  {students.map((student, index) => (
                    <tr key={numberField(student, 'enrollment_id') ?? numberField(student, 'id') ?? index}>
                      <td>{studentName(student)}</td>
                      <td>{textField(student, 'alias') ?? '—'}</td>
                      <td className="karma-value">{formatPoints.format(student.current_karma)}</td>
                      <td>{textField(student, 'level_indicator') ? <span aria-hidden="true">{textField(student, 'level_indicator')} </span> : null}{textField(student, 'level_name') ?? t('metrics.unavailable')}</td>
                      <td>
                        {numberField(student, 'enrollment_id') !== null ? (
                          <div className="student-row-actions">
                            <button type="button" disabled={bulkOpen || bulkLocked}
                              onClick={() => setQuickEnrollmentId(numberField(student, 'enrollment_id'))}
                              aria-label={t('roleWorkspace.register_for', { name: studentName(student) })}>
                              + Karma
                            </button>
                          <button
                            type="button"
                            className="button-secondary student-detail-button"
                            disabled={bulkOpen || bulkLocked}
                            onClick={() => setOpenEnrollmentId(numberField(student, 'enrollment_id'))}
                          >
                            {t('open_detail')}
                          </button>
                          </div>
                        ) : (
                          <span title={t('roleWorkspace.falta_el_identificador_de_matricula_en_la_respuesta_de_la_api')}>{t('metrics.unavailable')}</span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>}
        {quickStudent && quickEnrollmentId !== null && (
          <TeacherKarmaForm key={quickEnrollmentId} enrollmentId={quickEnrollmentId}
            studentName={studentName(quickStudent)} onClose={() => setQuickEnrollmentId(null)}
            onRegistered={() => {
              setRefreshStudents((previous) => previous + 1)
              setQuickEnrollmentId(null)
            }} />
        )}
        </>
      )}
    </section>
  )
}
