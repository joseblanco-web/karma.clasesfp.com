import { useEffect, useState } from 'react'
import { api } from '../api/client'
import type { components } from '../api/schema'
import './AdminHostMetrics.css'

type Metrics = components['schemas']['SystemMetrics']

const diagrams: Record<Metrics['deployment'], string[]> = {
  development: ['Navegador', 'Vite · interfaz y proxy', 'FastAPI · API', 'SQLite'],
  evaluation: ['Navegador', 'FastAPI · interfaz compilada y API', 'SQLite'],
  caddy: ['Navegador · HTTPS', 'Caddy · interfaz estática y proxy', 'FastAPI · API', 'SQLite'],
  backend: ['Cliente HTTP', 'FastAPI · API', 'SQLite'],
}

function memoryLabel(bytes: number | null): string {
  return bytes === null ? 'No disponible' : new Intl.NumberFormat('es', {
    maximumFractionDigits: 1,
  }).format(bytes / (1024 ** 2)) + ' MiB'
}

/** Sondea el entorno visible del backend; el historial vive solo en esta vista. */
export default function AdminHostMetrics() {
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
          setError(blocked ? 'La sesión ya no permite consultar las métricas.' : 'No se pudieron actualizar las métricas.')
          return
        }
        setSamples(previous => [...previous.slice(-35), data])
        setError(null)
      } catch {
        if (!controller.signal.aborted) setError('No se pudieron actualizar las métricas.')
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
  return (
    <section className="system-card host-metrics" aria-labelledby="host-metrics-title">
      <h3 id="host-metrics-title">Estado del servidor</h3>
      {error && <p className="error-message" role="status">{error}</p>}
      {!sample && !error && <p role="status">Consultando métricas…</p>}
      {sample && (
        <>
          <p className="system-muted">
            {sample.environment === 'wsl' ? 'Entorno WSL' : 'Entorno Linux'} · {error ? 'Última muestra disponible' : 'Actualización cada 5 segundos'} ·{' '}
            <time dateTime={sample.measured_at}>{new Date(sample.measured_at).toLocaleTimeString('es')}</time>
          </p>
          <dl className="host-metrics-grid">
            <div><dt>CPU</dt><dd>{sample.cpu_percent === null ? 'Pendiente de muestra' : sample.cpu_percent + ' %'}</dd></div>
            <div><dt>RAM en uso</dt><dd>{memory ? memoryLabel(memory.total_bytes - memory.available_bytes) : 'No disponible'}</dd>
              {memory && <dd className="system-muted">{memoryLabel(memory.total_bytes)} en total</dd>}</div>
            <div><dt>Procesos visibles</dt><dd>{sample.processes_visible ?? 'No disponible'}</dd>
              <dd className="system-muted">RAM del proceso de la API · {memoryLabel(sample.backend_rss_bytes)}</dd></div>
            <div><dt>Conexiones TCP</dt><dd>{sample.tcp ? sample.tcp.established + ' establecidas' : 'No disponible'}</dd>
              {sample.tcp && <dd className="system-muted">{sample.tcp.listening} en escucha · {sample.tcp.other} en otros estados · {sample.tcp.includes_ipv6 ? 'IPv4/IPv6 visibles' : 'IPv4 visible'}</dd>}</div>
          </dl>
          <h4>Uso reciente de CPU</h4>
          <div className="host-cpu-history" aria-hidden="true">
            {samples.map(point => (
              <span key={point.measured_at} style={{ height: Math.max(2, point.cpu_percent ?? 0) + '%' }}
                title={point.cpu_percent === null ? 'Sin muestra' : point.cpu_percent + ' %'} />
            ))}
          </div>
          <p className="system-muted">Hasta 36 muestras. Los recuentos TCP abarcan el entorno visible y no distinguen el sentido de las conexiones.</p>
          <h4>Arquitectura de este despliegue</h4>
          <ol className="host-metrics-flow" aria-label="Recorrido de una petición a la API">
            {diagrams[sample.deployment].map(node => <li key={node}>{node}</li>)}
          </ol>
          {sample.deployment === 'backend' && <p className="system-muted">El backend no declara un proxy frontal.</p>}
        </>
      )}
    </section>
  )
}
