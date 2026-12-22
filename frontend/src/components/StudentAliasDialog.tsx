import { usePilotTranslation } from '../i18n'
import AppDialog from './AppDialog'
import { useState } from 'react'
import type { FormEvent } from 'react'
import { changeOwnAlias } from '../api/studentAlias'
import './StudentAliasDialog.css'

type Props = { currentAlias: string; onClose: () => void; onSaved: (alias: string) => void }

/**
 * Modificación del alias de la matrícula propia.
 * Valida longitud y caracteres y envía el alias propuesto junto con currentAlias para detectar
 * ediciones concurrentes. onSaved recibe el alias confirmado por el servidor; un error mantiene
 * abierto el formulario.
 */
export default function StudentAliasDialog({ currentAlias, onClose, onSaved }: Props) {
  const { t, label } = usePilotTranslation()
  const [alias, setAlias] = useState(currentAlias)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)


  const valid = /^[A-Za-z0-9]{3,20}$/.test(alias)

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!valid || busy) return
    setBusy(true)
    setError(null)
    try {
      const result = await changeOwnAlias(alias, currentAlias)
      onSaved(result.alias)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : t('roleWorkspace.error_desconocido'))
    } finally {
      setBusy(false)
    }
  }

  return (
    <AppDialog className="student-alias-dialog" label={t('roleWorkspace.cambiar_mi_alias')} busy={busy} onDismiss={onClose}>
      <form onSubmit={(event) => void submit(event)}>
        <h2 id="student-alias-heading">{t('roleWorkspace.cambiar_mi_alias')}</h2>
        <p>{t('roleWorkspace.el_alias_aparece_en_la_clasificacion_del_grupo_tu_nombre_real_y_las_anotaciones_de_karma_se_conservan')}</p>
        <label htmlFor="new-student-alias">{t('roleWorkspace.alias_nuevo')}</label>
        <input id="new-student-alias" autoFocus required minLength={3} maxLength={20}
          pattern="[A-Za-z0-9]{3,20}" value={alias} disabled={busy}
          autoComplete="off" onChange={(event) => setAlias(event.target.value)} />
        <small>{t('roleWorkspace.de_3_a_20_letras_sin_acentos_o_numeros_sin_espacios_debe_ser_unico_en_el_grupo')}</small>
        {error && <p role="alert" className="error-message">{label(error)}</p>}
        <div className="student-alias-actions">
          <button type="button" className="button-secondary" onClick={onClose} disabled={busy}>{t('userEditor.cancel')}</button>
          <button type="submit" disabled={busy || !valid || alias === currentAlias}>
            {busy ? t('roleWorkspace.guardando') : t('roleWorkspace.guardar_alias')}
          </button>
        </div>
      </form>
    </AppDialog>
  )
}
