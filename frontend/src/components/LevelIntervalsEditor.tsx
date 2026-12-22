import { usePilotTranslation } from '../i18n'
import AppDialog from './AppDialog'
import { useState } from 'react'
import type { FormEvent } from 'react'
import { updateLevelIntervals } from '../api/adminCatalog'
import type { LevelAdditionData, LevelIntervalData, CatalogRecord } from '../api/adminCatalog'

type Existing = {
  id: number
  name: string
  minimum: string
  maximum: string
  originalMinimum: number | null
  originalMaximum: number | null
}
type Addition = {
  name: string
  minimum: string
  maximum: string
  indicator: string
  description: string
  privileges: string
}

const emptyAddition = (): Addition => ({
  name: '', minimum: '', maximum: '', indicator: '', description: '', privileges: '',
})

function pointText(value: number | null): string {
  return value === null ? '' : String(value)
}

function parsePoint(value: string): number | null {
  if (!value.trim()) return null
  if (!/^-?\d+$/.test(value.trim()) || !Number.isSafeInteger(Number(value.trim()))) {
    throw new Error('Los límites deben ser enteros o quedar en blanco (extremos abiertos).')
  }
  return Number(value.trim())
}

function initialRows(rows: CatalogRecord[]): Existing[] {
  return rows.map((row) => {
    if (typeof row.id !== 'number' || !Number.isSafeInteger(row.id)
      || typeof row.name !== 'string'
      || (row.min_points !== null && typeof row.min_points !== 'number')
      || (row.max_points !== null && typeof row.max_points !== 'number')) {
      throw new Error('El catálogo contiene un nivel con datos desconocidos.')
    }
    const min = row.min_points as number | null
    const max = row.max_points as number | null
    return {
      id: row.id, name: row.name, minimum: pointText(min), maximum: pointText(max),
      originalMinimum: min, originalMaximum: max,
    }
  })
}

function validateRanges(values: Array<{min_points: number | null; max_points: number | null}>) {
  const ordered = [...values].sort((a, b) => {
    if (a.min_points === null) return -1
    if (b.min_points === null) return 1
    return a.min_points - b.min_points
  })
  if (!ordered.length || ordered[0].min_points !== null || ordered.at(-1)?.max_points !== null) {
    throw new Error('Deja en blanco el mínimo del primer nivel y el máximo del último.')
  }
  for (let i = 0; i < ordered.length; i++) {
    const current = ordered[i]
    if (current.min_points !== null && current.max_points !== null
      && current.min_points > current.max_points) {
      throw new Error('El mínimo de un nivel supera su máximo.')
    }
    if (i < ordered.length - 1) {
      if (current.max_points === null || ordered[i + 1].min_points !== current.max_points + 1) {
        throw new Error('Los niveles deben ser consecutivos, sin solapamientos ni huecos.')
      }
    }
  }
}

/**
 * Edición conjunta de intervalos y alta de niveles dentro del mismo cambio.
 * Parte de rows para construir el estado esperado y el borrador. Valida límites abiertos y
 * continuidad entre intervalos antes de enviar el conjunto. onSaved indica al catálogo que vuelva
 * a consultar los niveles.
 */
export default function LevelIntervalsEditor({
  rows, onCancel, onSaved,
}: {
  rows: CatalogRecord[]
  onCancel: () => void
  onSaved: () => void
}) {
  const { t, label, formatError } = usePilotTranslation()
  const [levels, setLevels] = useState<Existing[]>(() => initialRows(rows))
  const [additions, setAdditions] = useState<Addition[]>([])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  function editRow(id: number, key: 'minimum' | 'maximum', value: string) {
    setLevels((current) => current.map((level) =>
      level.id === id ? { ...level, [key]: value } : level
    ))
  }

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (busy) return
    setBusy(true)
    setError(null)
    try {
      const expected: LevelIntervalData[] = levels.map((level) => ({
        id: level.id,
        min_points: level.originalMinimum,
        max_points: level.originalMaximum,
      }))
      const changes: LevelIntervalData[] = levels.map((level) => ({
        id: level.id,
        min_points: parsePoint(level.minimum),
        max_points: parsePoint(level.maximum),
      }))
      const newLevels: LevelAdditionData[] = additions.map((item) => ({
        name: item.name.trim(),
        min_points: parsePoint(item.minimum),
        max_points: parsePoint(item.maximum),
        visual_indicator: item.indicator.trim(),
        description: item.description.trim() || null,
        privileges: item.privileges.trim() || null,
      }))
      if (newLevels.some((item) => !item.name || !item.visual_indicator)) {
        throw new Error('Los niveles nuevos necesitan un nombre y un indicador visual.')
      }
      validateRanges([...changes, ...newLevels])
      await updateLevelIntervals(expected, changes, newLevels)
      onSaved()
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'No se han podido guardar los intervalos.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <AppDialog className="catalog-editor" label={t('intervals.dialog')} busy={busy} onDismiss={onCancel}>
      <h3>{t('intervals.title')}</h3>
      <p className="catalog-hint">
        {t('intervals.help')}
      </p>
      <form onSubmit={(event) => void save(event)}>
        <div className="catalog-table-wrap">
          <table className="catalog-table">
            <thead><tr><th>{t('intervals.level')}</th><th>{t('intervals.minimum')}</th><th>{t('intervals.maximum')}</th></tr></thead>
            <tbody>
              {levels.map((row) => <tr key={row.id}>
                <td>{row.name}</td>
                <td><input type="number" step="1" aria-label={t('intervals.rowMin', { name: row.name })}
                  value={row.minimum} disabled={busy}
                  onChange={(event) => editRow(row.id, 'minimum', event.target.value)}/></td>
                <td><input type="number" step="1" aria-label={t('intervals.rowMax', { name: row.name })}
                  value={row.maximum} disabled={busy}
                  onChange={(event) => editRow(row.id, 'maximum', event.target.value)}/></td>
              </tr>)}
            </tbody>
          </table>
        </div>
        {additions.map((item, i) => <fieldset className="catalog-form-grid" key={i} disabled={busy}>
          <legend>{t('intervals.new', { number: i + 1 })}</legend>
          {([
            ['name', 'Nombre'], ['indicator', 'Indicador visual'],
            ['minimum', t('intervals.minimum')], ['maximum', t('intervals.maximum')],
            ['description', 'Descripción'], ['privileges', 'Privilegios'],
          ] as const).map(([key, fieldLabel]) => <label key={key}>
            {label(fieldLabel)}
            <input type={key === 'minimum' || key === 'maximum' ? 'number' : 'text'}
              step={key === 'minimum' || key === 'maximum' ? 1 : undefined}
              maxLength={key === 'name' ? 100 : key === 'indicator' ? 50 : key === 'description' ? 500 : 1000}
              required={key === 'name' || key === 'indicator'}
              value={item[key]}
              onChange={(event) => setAdditions((current) => current.map((row, j) =>
                i === j ? { ...row, [key]: event.target.value } : row
              ))}/>
          </label>)}
          <button type="button" className="button-secondary" disabled={busy}
            onClick={() => setAdditions((current) => current.filter((_, j) => i !== j))}>
            {t('intervals.remove')}
          </button>
        </fieldset>)}
        <div className="catalog-actions">
          <button type="button" className="button-secondary" disabled={busy}
            onClick={() => setAdditions((current) => [...current, emptyAddition()])}>
            {t('intervals.add')}
          </button>
          <button type="button" className="button-secondary" disabled={busy} onClick={onCancel}>{t('intervals.cancel')}</button>
          <button type="submit" disabled={busy}>{busy ? t('intervals.saving') : t('intervals.save')}</button>
        </div>
        {error && <p className="error-message" role="alert">{formatError(error)}</p>}
      </form>
    </AppDialog>
  )
}
