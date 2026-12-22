import { usePilotTranslation } from '../i18n'
import { useEffect, useRef, useState } from 'react'
import { rankingGroups, readRanking } from '../api/groupRanking'
import type { RankingData, RankingGroup, Role } from '../api/groupRanking'
import { fetchStudentSummary, field, isRow, str } from '../api/studentKarma'
import './GroupRanking.css'

type Props = { role: Role }

/**
 * Clasificación del grupo y proyección en el aula.
 * role determina qué consulta utiliza el cliente. El alumnado consulta su grupo; el personal
 * autorizado selecciona un grupo. La proyección solicita al servidor la vista con alias y
 * gestiona la entrada y salida de pantalla completa.
 */
export default function GroupRanking({ role }: Props) {
  const { t, formatError } = usePilotTranslation()
  const [groups, setGroups] = useState<RankingGroup[]>([])
  const [selectedGroupId, setSelectedGroupId] = useState<number | null>(null)
  const [ranking, setRanking] = useState<RankingData | null>(null)
  const [loadingGroups, setLoadingGroups] = useState(role !== 'STUDENT')
  const [loadingRanking, setLoadingRanking] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [projector, setProjector] = useState(false)
  const [refresh, setRefresh] = useState(0)
  const [myAlias, setMyAlias] = useState<string | null>(null)
  const rootRef = useRef<HTMLElement>(null)
  const canProject = role === 'TEACHER' || role === 'ADMINISTRATOR'

  useEffect(() => {
    if (role !== 'STUDENT') return
    let active = true
    void fetchStudentSummary().then((data) => {
      const enrollment = isRow(data.enrollment) ? data.enrollment : null
      if (active) setMyAlias(str(field(data, 'alias')) ?? str(field(enrollment, 'alias')))
    }).catch(() => {
      if (active) setMyAlias(null)
    })
    return () => { active = false }
  }, [role, refresh])

  useEffect(() => {
    if (role === 'STUDENT') return
    const controller = new AbortController()
    setLoadingGroups(true)
    setError(null)
    void rankingGroups(controller.signal).then((data) => {
      if (controller.signal.aborted) return
      setGroups(data)
      setSelectedGroupId((old) => data.some((g) => g.id === old) ? old : (data[0]?.id ?? null))
    }).catch((err: unknown) => {
      if (!controller.signal.aborted) setError(err instanceof Error ? err.message : 'No se han podido cargar los grupos.')
    }).finally(() => { if (!controller.signal.aborted) setLoadingGroups(false) })
    return () => controller.abort()
  }, [role])

  useEffect(() => {
    if (role !== 'STUDENT' && selectedGroupId === null) { setRanking(null); return }
    const controller = new AbortController()
    setRanking(null) // Descarta los datos nominales al activar el modo proyector.
    setError(null)
    setLoadingRanking(true)
    void readRanking(role, selectedGroupId, projector, controller.signal).then((data) => {
      if (!controller.signal.aborted) setRanking(data)
    }).catch((err: unknown) => {
      if (!controller.signal.aborted) setError(err instanceof Error ? err.message : 'No se ha podido recuperar la clasificación.')
    }).finally(() => { if (!controller.signal.aborted) setLoadingRanking(false) })
    return () => controller.abort()
  }, [role, selectedGroupId, projector, refresh])

  useEffect(() => {
    if (!projector) return
    function handleEscape() {
      // Si el usuario sale de la pantalla completa con Esc, también sale de la presentación.
      if (!document.fullscreenElement) setProjector(false)
    }
    document.addEventListener('fullscreenchange', handleEscape)
    return () => document.removeEventListener('fullscreenchange', handleEscape)
  }, [projector])

  function startProjector() {
    if (!canProject || selectedGroupId === null) return
    setRanking(null)
    setProjector(true)
    // La pantalla completa se activa desde el clic para conservar la activación del usuario.
    const node = rootRef.current
    if (node?.requestFullscreen) void node.requestFullscreen().catch(() => {
      // Aunque el navegador bloquee la pantalla completa, el modo proyector funciona como superposición.
    })
  }

  function closeProjector() {
    setRanking(null)
    setProjector(false)
    if (document.fullscreenElement) void document.exitFullscreen().catch(() => {})
  }

  const myEntry = role === 'STUDENT' && myAlias && ranking
    ? ranking.entries.find((entry) => entry.alias === myAlias)
    : null
  const nextAbove = myEntry && ranking
    ? [...ranking.entries].reverse().find((entry) => entry.points > myEntry.points)
    : null
  const title = projector ? t('rankingView.projectorTitle') : t('rankingView.title')

  return (
    <section ref={rootRef} className={`karma-ranking${projector ? ' karma-ranking--projector' : ''}`}
      aria-label={title}>
      <div className="karma-ranking-head">
        <div>
          <h2>{title}</h2>
          <p>{projector ? t('rankingView.projectorIntro') : t('rankingView.intro')}</p>
        </div>
        <div className="karma-ranking-actions">
          {projector ? (
            <button type="button" onClick={closeProjector}>{t('rankingView.exit')}</button>
          ) : <>
            <button type="button" className="button-secondary" disabled={loadingRanking || loadingGroups}
              onClick={() => setRefresh((n) => n + 1)}>{t('rankingView.refresh')}</button>
            {canProject && <button type="button" disabled={selectedGroupId === null || loadingRanking}
              onClick={startProjector}>{t('rankingView.projector')}</button>}
          </>}
        </div>
      </div>

      {role !== 'STUDENT' && !projector && (
        <div className="karma-ranking-group">
          <label htmlFor="karma-ranking-group-choice">{t('rankingView.group')}</label>
          <select id="karma-ranking-group-choice" value={selectedGroupId ?? ''} disabled={loadingGroups}
            onChange={(event) => setSelectedGroupId(Number(event.target.value))}>
            {groups.length === 0 && <option value="">{t('rankingView.noGroup')}</option>}
            {groups.map((g) => <option key={g.id} value={g.id}>{g.name} · {g.academic_year}</option>)}
          </select>
        </div>
      )}
      {!projector && !loadingGroups && role !== 'STUDENT' && groups.length === 0 && !error &&
        <p className="karma-ranking-empty">{t('rankingView.noAuthorized')}</p>}
      {(loadingGroups || loadingRanking) && <p role="status" className="karma-ranking-status">{t('rankingView.loading')}</p>}
      {error && <p className="error-message" role="alert">{formatError(error)}</p>}
      {ranking && !loadingRanking && <>
        <div className="karma-ranking-summary">
          <strong>{ranking.group.name}</strong>
          <span>{ranking.group.academic_year} · {t('rankingView.participants', { count: ranking.entries.length })}</span>
          {!projector && <small>{ranking.visibility === 'NOMINAL' ? t('rankingView.nominal') : t('rankingView.aliasView')}</small>}
        </div>
        {role === 'STUDENT' && ranking.entries.length > 0 && (
          <section className="karma-ranking-player" aria-label={t('rankingView.yourPosition')}>
            {myEntry ? (
              <>
                <div className="karma-ranking-player-badge" aria-hidden="true">🏅</div>
                <div className="karma-ranking-player-info">
                  <span>{t('rankingView.yourPositionHeading')}</span>
                  <strong>#{myEntry.position} <small>{t('rankingView.outOf', { total: ranking.entries.length })}</small></strong>
                  <p>{myEntry.alias} · {t('rankingView.points', { count: myEntry.points })}</p>
                  {nextAbove ? <p>{t('rankingView.gap')}{' · '}<strong>{t('rankingView.points', { count: nextAbove.points - myEntry.points })}</strong></p>
                    : <p>{t('rankingView.top')}</p>}
                </div>
              </>
            ) : (
              <p>{t('rankingView.consult')}</p>
            )}
          </section>
        )}
        {ranking.entries.length === 0 ? (
          <p className="karma-ranking-empty">{t('rankingView.empty')}</p>
        ) : (
          <div className="karma-ranking-table-wrap">
            <table className="karma-ranking-table">
              <thead><tr>
                <th scope="col">{t('rankingView.position')}</th>
                <th scope="col">{ranking.visibility === 'NOMINAL' && !projector ? t('rankingView.student') : t('rankingView.alias')}</th>
                <th scope="col">{t('rankingView.level')}</th>
                <th scope="col">Karma</th>
              </tr></thead>
              <tbody>{ranking.entries.map((entry, index) => (
                <tr key={`${entry.alias}-${index}`} className={role === 'STUDENT' && myEntry?.alias === entry.alias ? 'karma-ranking-my-row' : undefined} aria-current={role === 'STUDENT' && myEntry?.alias === entry.alias ? 'true' : undefined}>
                  <td className="karma-ranking-place">{entry.position}</td>
                  <td className="karma-ranking-name">{entry.display_name}{role === 'STUDENT' && myEntry?.alias === entry.alias && <span className="karma-ranking-you">{t('rankingView.you')}</span>}</td>
                  <td>{entry.visual_indicator && <span aria-hidden="true">{entry.visual_indicator} </span>}
                    {entry.level_name ?? t('rankingView.noLevel')}</td>
                  <td className="karma-ranking-score">{entry.points}</td>
                </tr>
              ))}</tbody>
            </table>
          </div>
        )}
        <p className="karma-ranking-footnote">{t('rankingView.footnote')}</p>
      </>}
    </section>
  )
}
