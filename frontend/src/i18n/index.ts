import i18next from 'i18next'
import { initReactI18next, useTranslation } from 'react-i18next'
import es from './es.json'
import valencian from './ca-valencia.json'

export const languages = ['es', 'ca-valencia'] as const
const preference = 'karma.language'

function savedLanguage() {
  try {
    return localStorage.getItem(preference) === 'ca-valencia' ? 'ca-valencia' : 'es'
  } catch {
    return 'es'
  }
}

i18next.on('languageChanged', language => {
  document.documentElement.lang = language
  try { localStorage.setItem(preference, language) } catch { /* El selector sigue disponible. */ }
})

void i18next.use(initReactI18next).init({
  resources: { es: { translation: es }, 'ca-valencia': { translation: valencian } },
  supportedLngs: [...languages],
  load: 'currentOnly',
  fallbackLng: 'es',
  lng: savedLanguage(),
  initAsync: false,
  keySeparator: false,
  interpolation: { escapeValue: false },
})

// Los metadatos de formularios conservan su valor castellano de respaldo.
const keysByLabel = new Map(Object.entries(es).map(([key, text]) => [text, key]))

export class PilotRequestError extends Error {
  readonly translationKey?: string

  constructor(message: string, translationKey?: string) {
    super(message)
    this.translationKey = translationKey
  }
}

export function usePilotTranslation() {
  const { t, i18n } = useTranslation()
  const label = (text: string) => {
    const key = keysByLabel.get(text)
    return key ? t(key) : text
  }
  const formatError = (error: string | Error) => {
    if (error instanceof PilotRequestError && error.translationKey && i18n.exists(error.translationKey)) {
      return t(error.translationKey)
    }
    return label(typeof error === 'string' ? error : error.message)
  }
  return { t, label, formatError, i18n }
}
