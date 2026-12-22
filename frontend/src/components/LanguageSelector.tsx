import { usePilotTranslation } from '../i18n'

export default function LanguageSelector() {
  const { t, i18n } = usePilotTranslation()
  return (
    <label>
      {t('language')}{' '}
      <select value={i18n.resolvedLanguage ?? 'es'} onChange={event => void i18n.changeLanguage(event.target.value)}>
        <option value="es">Castellano</option>
        <option value="ca-valencia">Valencià</option>
      </select>
    </label>
  )
}
