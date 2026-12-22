import AppDialog from './AppDialog'
import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import {
  academicId,
  academicText,
  listAcademicEntity,
  listAdminTeacherAccounts,
  mutateAcademicEntity,
} from '../api/adminAcademic'
import type { AcademicCollection, AcademicRecord } from '../api/adminAcademic'
import { academicEntities } from '../api/adminAcademicConfig'
import type { AcademicAction, AcademicEntityKey, AcademicField } from '../api/adminAcademicConfig'
import { ACADEMIC_ANIMALS, animalByCode, validAliasCode } from '../api/academicAnimals'

type Props = {
  entityKey: AcademicEntityKey
  action: 'create' | 'edit'
  original: AcademicRecord | null
  preset?: Record<string, string | boolean>
  onSuccess: (message: string) => void
  onCancel: () => void
}
type LookupItem = { id: number; label: string }
type LookupMap = Record<string, LookupItem[]>
type FormValues = Record<string, string | boolean>

function initialValue(field: AcademicField, record: AcademicRecord | null): string | boolean {
  const value = record?.[field.name]
  if (field.kind === 'boolean') return record ? value === true : field.name === 'is_active'
  return typeof value === 'number' || typeof value === 'string' ? String(value) : ''
}

function toFormValues(fields: AcademicField[], record: AcademicRecord | null): FormValues {
  return Object.fromEntries(fields.map((field) => [field.name, initialValue(field, record)])) as FormValues
}

async function lookupFor(field: string): Promise<LookupItem[]> {
  if (field === 'group_id') {
    const result = await listAcademicEntity('groups')
    return result.items.flatMap((item) => {
      const id = academicId(item)
      return id === null ? [] : [{ id, label: academicText(item, 'name') ?? `Grupo #${id}` }]
    })
  }
  if (field === 'student_id') {
    const result = await listAcademicEntity('students')
    return result.items.flatMap((item) => {
      const id = academicId(item)
      const label = [academicText(item, 'first_name'), academicText(item, 'last_name')].filter(Boolean).join(' ')
      return id === null ? [] : [{ id, label: label || `Estudiante #${id}` }]
    })
  }
  if (field === 'teacher_user_id' || field === 'user_id') {
    const result = await listAdminTeacherAccounts()
    return result.items.flatMap((item) => {
      const id = academicId(item)
      if (id === null || (field === 'teacher_user_id' && (item.role !== 'TEACHER' || item.is_active === false))) {
        return []
      }
      const label = [academicText(item, 'first_name'), academicText(item, 'last_name')].filter(Boolean).join(' ')
      return [{ id, label: label || academicText(item, 'email') || `Cuenta #${id}` }]
    })
  }
  return []
}

function positiveId(value: string | boolean | undefined): number | null {
  if (typeof value !== 'string' || !/^\d+$/.test(value)) return null
  const num = Number(value)
  return Number.isSafeInteger(num) && num > 0 ? num : null
}

/** Validación auxiliar. La base de datos debe aplicar sus restricciones de unicidad. */
function duplicateExplanation(
  entity: AcademicEntityKey,
  values: FormValues,
  records: AcademicRecord[],
  ignoreId: number | null,
): string | null {
  const groupId = positiveId(values.group_id)
  if (groupId === null) return null
  const otherRows = records.filter((record) => academicId(record) !== ignoreId && record.group_id === groupId)
  if (entity === 'enrollments') {
    const studentId = positiveId(values.student_id)
    const alias = typeof values.alias === 'string' ? values.alias.trim().toLowerCase() : ''
    if (studentId !== null && otherRows.some((record) => record.student_id === studentId)) {
      return 'Este alumno ya tiene una matrícula en el grupo seleccionado, aunque esté inactiva.'
    }
    if (alias && otherRows.some((record) => typeof record.alias === 'string' && record.alias.toLowerCase() === alias)) {
      return 'Este alias ya está asignado en el grupo seleccionado.'
    }
  }
  if (entity === 'assignments') {
    const teacherId = positiveId(values.teacher_user_id)
    if (teacherId !== null && otherRows.some((record) => record.teacher_user_id === teacherId)) {
      return 'Este profesor ya tiene una asignación en el grupo seleccionado, aunque esté inactiva.'
    }
  }
  return null
}

/**
 * Alta o modificación de un registro académico.
 * entityKey y action seleccionan los campos del formulario. original conserva el registro de
 * partida y preset permite iniciar una matrícula o asignación desde otra ficha. Las
 * comprobaciones de alias usan los datos cargados; el servidor resuelve la disponibilidad
 * definitiva.
 */
export default function AdminAcademicEditor({ entityKey, action, original, preset, onSuccess, onCancel }: Props) {
  const config = academicEntities[entityKey]
  const spec: AcademicAction | undefined = config[action]
  const [values, setValues] = useState<FormValues>(() => ({ ...toFormValues(spec?.fields ?? [], original), ...preset }))
  const [aliasManual, setAliasManual] = useState(() => {
    const alias = original?.alias
    return typeof alias === 'string' && alias !== '' && !animalByCode(alias)
  })
  const [lookups, setLookups] = useState<LookupMap>({})
  const [related, setRelated] = useState<AcademicCollection | null>(null)
  const [relatedLoading, setRelatedLoading] = useState(false)
  const [relatedError, setRelatedError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let active = true
    const fields = spec?.fields ?? []
    const ids = fields.filter((field) =>
      ['student_id', 'group_id', 'teacher_user_id', 'user_id'].includes(field.name),
    ).map((field) => field.name)
    void Promise.all(ids.map(async (key): Promise<[string, LookupItem[]]> => {
      try { return [key, await lookupFor(key)] } catch { return [key, []] }
    })).then((result) => { if (active) setLookups(Object.fromEntries(result)) })
    return () => { active = false }
  }, [spec])

  useEffect(() => {
    let active = true
    if (entityKey !== 'enrollments' && entityKey !== 'assignments') return () => { active = false }
    setRelatedLoading(true)
    setRelated(null)
    setRelatedError(null)
    void listAcademicEntity(entityKey).then((result) => {
      if (active) setRelated(result)
    }).catch((cause: unknown) => {
      if (active) setRelatedError(cause instanceof Error ? cause.message : 'Consulta no disponible.')
    }).finally(() => {
      if (active) setRelatedLoading(false)
    })
    return () => { active = false }
  }, [entityKey])

  // Para una matrícula nueva, proponemos el primer animal libre entre los registros
  // visibles del grupo. La propuesta es provisional hasta que el servidor confirma el alta.
  useEffect(() => {
    if (entityKey !== 'enrollments' || action !== 'create' || aliasManual ||
      related === null || values.alias || positiveId(values.group_id) === null) return
    const group = positiveId(values.group_id)
    const occupied = new Set(related.items.filter((record) => record.group_id === group)
      .flatMap((record) => typeof record.alias === 'string' ? [record.alias.toUpperCase()] : []))
    const suggested = ACADEMIC_ANIMALS.find((animal) => !occupied.has(animal.code))
    if (suggested) setValues((previous) => previous.alias ? previous : { ...previous, alias: suggested.code })
  }, [action, aliasManual, entityKey, related, values.alias, values.group_id])

  if (!spec) return <p role="alert">Esta operación no existe en el contrato OpenAPI actual.</p>

  const excludedId = original ? academicId(original) : null
  const groupId = positiveId(values.group_id)
  const loadedRows = related?.items ?? []
  const duplicate = duplicateExplanation(entityKey, values, loadedRows, excludedId)
  const fullSnapshot = related !== null && (!related.paginated ||
    (related.total !== null && related.total <= related.items.length))
  const usedAliases = new Set(
    loadedRows.filter((row) => academicId(row) !== excludedId && row.group_id === groupId)
      .flatMap((row) => typeof row.alias === 'string' ? [row.alias.toUpperCase()] : []),
  )
  const aliasValue = typeof values.alias === 'string' ? values.alias : ''

  function setField(name: string, value: string | boolean) {
    setValues((previous) => ({ ...previous, [name]: value }))
    setError(null)
  }

  function suggestAlias() {
    if (groupId === null || related === null) return
    const first = ACADEMIC_ANIMALS.find((animal) => !usedAliases.has(animal.code))
    if (!first) {
      setError('Los 18 alias iniciales están ocupados en los registros cargados de este grupo.')
      return
    }
    setAliasManual(false)
    setField('alias', first.code)
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!spec || busy) return
    setBusy(true)
    setError(null)
    try {
      const payload: AcademicRecord = {}
      for (const field of spec.fields) {
        const value = values[field.name]
        const previous = original?.[field.name]
        const parsed = field.kind === 'boolean' ? value === true
          : field.kind === 'number' ? (value === '' ? null : Number(value))
            : typeof value === 'string' ? value.trim() : ''
        if (field.required && (parsed === '' || parsed === null)) {
          throw new Error(`Completa el campo «${field.label}».`)
        }
        if (field.kind === 'number' && parsed !== null &&
          (typeof parsed !== 'number' || !Number.isSafeInteger(parsed) || parsed < 0)) {
          throw new Error(`El campo «${field.label}» debe ser un entero válido.`)
        }
        if (action === 'edit' && spec.method === 'PATCH' && parsed === previous) continue
        if (action === 'edit' && spec.method === 'PATCH' && parsed === '' &&
          (previous === null || previous === undefined)) continue
        if (!field.required && parsed === '' && action === 'create') continue
        payload[field.name] = parsed === '' && field.nullable ? null : parsed
      }
      if (entityKey === 'enrollments') {
        if (typeof values.alias === 'string' && values.alias && !validAliasCode(values.alias.trim())) {
          throw new Error('El alias debe tener entre 3 y 20 caracteres ASCII alfanuméricos, sin espacios ni acentos.')
        }
      }
      if (action === 'edit' && spec.method === 'PATCH' && Object.keys(payload).length === 0) {
        setError('No has modificado ningún dato.')
        return
      }
      // Consultamos de nuevo antes de escribir, porque una selección anterior puede haber quedado desactualizada.
      // Esta comprobación puede ser parcial si el GET está paginado. La API realiza la validación definitiva.
      if (entityKey === 'enrollments' || entityKey === 'assignments') {
        const latest = await listAcademicEntity(entityKey)
        const collision = duplicateExplanation(entityKey, values, latest.items, excludedId)
        if (collision) throw new Error(collision)
      }
      await mutateAcademicEntity(spec, excludedId, payload, original)
      onSuccess(`${action === 'create' ? 'Alta' : 'Modificación'} completada: ${config.name.toLocaleLowerCase('ca')}.`)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'No se ha podido guardar el registro.')
    } finally {
      setBusy(false)
    }
  }

  function renderField(field: AcademicField) {
    const inputId = `academic-${entityKey}-${action}-${field.name}`
    const value = values[field.name]
    const refs = lookups[field.name] ?? []
    if (field.kind === 'boolean') return (
      <label className="academic-checkbox" htmlFor={inputId} key={field.name}>
        <input id={inputId} type="checkbox" checked={value === true} disabled={busy}
          onChange={(event) => setField(field.name, event.target.checked)} />
        {field.label}
      </label>
    )

    if (entityKey === 'enrollments' && field.name === 'alias' && field.kind === 'text') {
      return (
        <div className="academic-form-field academic-alias-picker" key={field.name}>
          <label htmlFor={inputId}>Alias del animal{field.required ? ' *' : ''}</label>
          <select id={inputId} disabled={busy} required={field.required && !aliasManual}
            value={aliasManual ? '__MANUAL__' : aliasValue.toUpperCase()}
            onChange={(event) => {
              const code = event.target.value
              setAliasManual(code === '__MANUAL__')
              setField('alias', code === '__MANUAL__' ? '' : code)
            }}>
            <option value="">Selecciona un animal...</option>
            {ACADEMIC_ANIMALS.map((animal) => {
              const taken = usedAliases.has(animal.code)
              return <option value={animal.code} key={animal.code} disabled={taken}>
                {animal.label} — {animal.code}{taken ? ' (en uso en este grupo)' : ''}
              </option>
            })}
            <option value="__MANUAL__">Otro alias (manual)</option>
          </select>
          {aliasManual && (
            <>
              <label htmlFor={`${inputId}-manual`}>Alias manual (3–20 letras o números ASCII)</label>
              <input id={`${inputId}-manual`} type="text" value={aliasValue}
                disabled={busy} required={field.required} minLength={3} maxLength={20}
                pattern="[A-Za-z0-9]{3,20}" onChange={(event) => setField('alias', event.target.value)} />
            </>
          )}
          {groupId !== null && (
            <button type="button" className="button-secondary" onClick={suggestAlias}
              disabled={busy || relatedLoading || !related}>
              Proponer un alias disponible
            </button>
          )}
          <small className="academic-hint">
            Se muestra el nombre en castellano y se guarda el código sin acentos ni espacios.
            {groupId === null ? ' Selecciona primero un grupo.' : ''}
          </small>
          {relatedLoading && <small className="academic-hint">Comprobando los alias del grupo...</small>}
          {!relatedLoading && related && !fullSnapshot && (
            <small className="academic-inline-warning">La consulta incluye una sola página. La disponibilidad es provisional.</small>
          )}
          {relatedError && <small className="academic-inline-warning">No se han podido revisar los alias existentes. El servidor comprobará la disponibilidad.</small>}
        </div>
      )
    }

    return (
      <div className="academic-form-field" key={field.name}>
        <label htmlFor={inputId}>{field.label}{field.required ? ' *' : ''}</label>
        {field.kind === 'select' || (field.kind === 'number' && refs.length > 0) ? (
          <select id={inputId} value={typeof value === 'string' ? value : ''} disabled={busy}
            required={field.required} onChange={(event) => setField(field.name, event.target.value)}>
            <option value="">Selecciona una opción...</option>
            {field.kind === 'select' ? field.options?.map((option) =>
              <option key={option} value={option}>{option}</option>) : <>
              {typeof value === 'string' && value && !refs.some((ref) => String(ref.id) === value) &&
                <option value={value}>Identificador actual #{value} (fuera de la página cargada)</option>}
              {refs.map((ref) => <option key={ref.id} value={ref.id}>{ref.label} (#{ref.id})</option>)}
            </>}
          </select>
        ) : (
          <input id={inputId} type={field.kind === 'number' ? 'number' : 'text'}
            value={typeof value === 'string' ? value : ''}
            step={field.kind === 'number' ? '1' : undefined}
            min={field.minimum ?? (field.kind === 'number' ? 1 : undefined)}
            max={field.maximum} minLength={field.minLength} maxLength={field.maxLength}
            pattern={field.pattern} required={field.required} disabled={busy}
            aria-describedby={field.hint ? inputId + '-hint' : undefined}
            onChange={(event) => setField(field.name, event.target.value)} />
        )}
        {field.hint && <small id={inputId + '-hint'} className="academic-hint">{field.hint}</small>}
        {field.name === 'teacher_user_id' && (
          <small className="academic-hint">Solo se muestran cuentas de profesorado que no constan como inactivas en la página cargada.</small>
        )}
      </div>
    )
  }

  return (
    <AppDialog className="academic-editor" label={`${action === 'create' ? 'Crear' : 'Editar'} ${config.name}`} busy={busy} onDismiss={onCancel}>
      <div className="academic-toolbar">
        <h3>{action === 'create' ? 'Alta' : 'Edición'} · {config.name}</h3>
        <button type="button" className="button-secondary" disabled={busy} onClick={onCancel}>Cerrar</button>
      </div>
      <p className="academic-hint">Los campos obligatorios están marcados con un asterisco. FastAPI realiza la validación definitiva.</p>
      <form className="academic-form" onSubmit={(event) => void submit(event)}>
        <div className="academic-form-grid">{spec.fields.map(renderField)}</div>
        {duplicate && <p className="error-message" role="alert">{duplicate}</p>}
        {related && !fullSnapshot && (entityKey === 'enrollments' || entityKey === 'assignments') && (
          <p className="academic-inline-warning">Las comprobaciones utilizan los registros cargados. FastAPI verifica la unicidad y la autorización.</p>
        )}
        {error && <p role="alert" className="error-message">{error}</p>}
        <div className="academic-toolbar academic-form-actions">
          <button type="button" className="button-secondary" onClick={onCancel} disabled={busy}>Cancelar</button>
          <button type="submit" disabled={busy || relatedLoading || duplicate !== null}>
            {busy ? 'Guardando...' : 'Guardar datos'}
          </button>
        </div>
      </form>
    </AppDialog>
  )
}
