import { usePilotTranslation } from '../i18n'
import { useEffect, useState } from 'react'
import { api } from '../api/client'
import type { components } from '../api/schema'
import './AdminHostMetrics.css'

type Metrics = components['schemas']['SystemMetrics']

const diagrams: Record<Metrics['deployment'], string[]> = {
  development: ['metrics.browser', 'metrics.vite', 'metrics.fastapi', 'metrics.sqlite'],
  evaluation: ['metrics.browser', 'metrics.compiled', 'metrics.sqlite'],
  caddy: ['metrics.browserHttps', 'metrics.caddy', 'metrics.fastapi', 'metrics.sqlite'],
  backend: ['metrics.http', 'metrics.fastapi', 'metrics.sqlite'],
}

/** Sondea el entorno visible del backend; el historial vive solo en esta vista. */
export default function AdminHostMetrics() {
  const { t, i18n } = usePilotTranslation()
  const [samples, setSamples] = useState<Metrics[]>([])
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    let polling = false
    let blocked = false
    async function refresh() {
      if (polling || blocked || document.hidden) return
      polling = true
      try {
        const { data, response } = await api.GET('/api/admin/system-settings/metrics', {
          cache: 'no-store', signal: controller.signal,
        })
        if (controller.signal.aborted) return
        if (!response.ok || !data) {
          blocked = response.status === 401 || response.status === 403
          if (blocked) setSamples([])
          setError(blocked ? 'metrics.forbidden' : 'metrics.failed')
          return
        }
        setSamples(previous => [...previous.slice(-35), data])
        setError(null)
      } catch {
        if (!controller.signal.aborted) setError('metrics.failed')
      } finally {
        polling = false
      }
    }

    void refresh()
    const timer = window.setInterval(() => void refresh(), 5000)
    return () => {
      controller.abort()
      window.clearInterval(timer)
    }
  }, [])

  const sample = samples.at(-1)
  const memory = sample?.memory
  const memoryFormat = new Intl.NumberFormat(i18n.language, { maximumFractionDigits: 1 })
  const memoryLabel = (bytes: number | null) => bytes === null
    ? t('metrics.unavailable')
    : memoryFormat.format(bytes / (1024 ** 2)) + ' MiB'
  return (
    <section className="system-card host-metrics" aria-labelledby="host-metrics-title">
      <h3 id="host-metrics-title">{t('metrics.title')}</h3>
      {error && <p className="error-message" role="status">{t(error)}</p>}
      {!sample && !error && <p role="status">{t('metrics.loading')}</p>}
      {sample && (
        <>
          <p className="system-muted">
            {sample.environment === 'wsl' ? t('metrics.wsl') : t('metrics.linux')} · {error ? t('metrics.last') : t('metrics.period')} ·{' '}
            <time dateTime={sample.measured_at}>{new Date(sample.measured_at).toLocaleTimeString(i18n.language)}</time>
          </p>
          <dl className="host-metrics-grid">
            <div><dt>CPU</dt><dd>{sample.cpu_percent === null ? t('metrics.pending') : sample.cpu_percent + ' %'}</dd></div>
            <div><dt>{t('metrics.ram')}</dt><dd>{memory ? memoryLabel(memory.total_bytes - memory.available_bytes) : t('metrics.unavailable')}</dd>
              {memory && <dd className="system-muted">{t('metrics.memoryTotal', { memory: memoryLabel(memory.total_bytes) })}</dd>}</div>
            <div><dt>{t('metrics.processes')}</dt><dd>{sample.processes_visible ?? t('metrics.unavailable')}</dd>
              <dd className="system-muted">{t('metrics.memoryApi', { memory: memoryLabel(sample.backend_rss_bytes) })}</dd></div>
            <div><dt>{t('metrics.tcp')}</dt><dd>{sample.tcp ? t('metrics.established', { count: sample.tcp.established }) : t('metrics.unavailable')}</dd>
              {sample.tcp && <dd className="system-muted">{t('metrics.tcpDetail', { listening: sample.tcp.listening, other: sample.tcp.other })} · {sample.tcp.includes_ipv6 ? t('metrics.ipv6') : t('metrics.ipv4')}</dd>}</div>
          </dl>
          <h4>{t('metrics.history')}</h4>
          <div className="host-cpu-history" aria-hidden="true">
            {samples.map(point => (
              <span key={point.measured_at} style={{ height: Math.max(2, point.cpu_percent ?? 0) + '%' }}
                title={point.cpu_percent === null ? t('metrics.noSample') : point.cpu_percent + ' %'} />
            ))}
          </div>
          <p className="system-muted">{t('metrics.scope')}</p>
          <h4>{t('metrics.architecture')}</h4>
          <ol className="host-metrics-flow" aria-label={t('metrics.path')}>
            {diagrams[sample.deployment].map(node => <li key={node}>{t(node)}</li>)}
          </ol>
          {sample.deployment === 'backend' && <p className="system-muted">{t('metrics.noProxy')}</p>}
        </>
      )}
    </section>
  )
}
