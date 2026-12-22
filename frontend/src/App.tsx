import { usePilotTranslation } from './i18n'
import LanguageSelector from './components/LanguageSelector'
import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'

import {
  ApiRequestError,
  changePassword,
  getCurrentUser,
  signIn,
  signOut,
} from './api/auth'
import type { AuthUser } from './api/auth'
import ChangePasswordForm from './components/ChangePasswordForm'
import RoleDashboard from './components/RoleDashboard'
import './App.css'

function App() {
  const { t, formatError } = usePilotTranslation()
  const [user, setUser] = useState<AuthUser | null>(null)
  const [checking, setChecking] = useState(true)
  const [busy, setBusy] = useState(false)
  const [showPasswordForm, setShowPasswordForm] = useState(false)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | Error | null>(null)

  useEffect(() => {
    let active = true
    async function checkSession() {
      try {
        const current = await getCurrentUser()
        if (active) setUser(current)
      } catch {
        if (active) setError('No se puede contactar con el servidor.')
      } finally {
        if (active) setChecking(false)
      }
    }
    void checkSession()
    return () => { active = false }
  }, [])

  async function handleLogin(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const emailInput = event.currentTarget.elements.namedItem('email')
    if (emailInput instanceof HTMLInputElement && !emailInput.validity.valid) {
      setError('Introduce un correo electrónico válido.')
      emailInput.focus()
      return
    }
    if (!password) {
      setError('Introduce la contraseña.')
      return
    }
    setBusy(true)
    setError(null)
    try {
      const authenticated = await signIn(email, password)
      setUser(authenticated)
      setPassword('')
      setShowPasswordForm(false)
    } catch (cause) {
      setError(cause instanceof Error ? cause : 'Error inesperado.')
    } finally {
      setBusy(false)
    }
  }

  async function handleLogout() {
    setBusy(true)
    setError(null)
    try {
      await signOut()
      setUser(null)
      setEmail('')
      setPassword('')
      setShowPasswordForm(false)
    } catch (cause) {
      setError(cause instanceof Error ? cause : 'No se ha podido cerrar la sesión.')
    } finally {
      setBusy(false)
    }
  }

  async function handlePasswordChange(
    currentPassword: string,
    newPassword: string,
    confirmPassword: string,
  ) {
    try {
      const updatedUser = await changePassword(
        currentPassword, newPassword, confirmPassword,
      )
      setUser(updatedUser)
      setShowPasswordForm(false)
      setError(null)
    } catch (cause) {
      if (cause instanceof ApiRequestError && cause.status === 401) {
        setUser(null)
        setShowPasswordForm(false)
        setError('La sesión ha caducado. Vuelve a iniciar sesión.')
        return
      }
      throw cause
    }
  }

  if (checking) {
    return (
      <main className="app-shell">
        <section className="auth-card"><h1>Karma FPGB</h1><p role="status">{t('session_check')}</p></section>
      </main>
    )
  }

  // El backend también impide las operaciones protegidas hasta que se complete el cambio obligatorio.
  if (user?.must_change_password) {
    return (
      <main className="app-shell">
        <div className="password-stack">
          <LanguageSelector />
          <ChangePasswordForm
            required={user.must_change_password}
            onSubmit={handlePasswordChange}
            onCancel={user.must_change_password ? undefined : () => setShowPasswordForm(false)}
          />
          {user.must_change_password && (
            <button
              className="button-secondary standalone"
              type="button"
              disabled={busy}
              onClick={() => void handleLogout()}
            >
              {t('sign_out')}
            </button>
          )}
          {error && <p className="error-message" role="alert">{formatError(error)}</p>}
        </div>
      </main>
    )
  }

  if (user) {
    return (
      <>
      <RoleDashboard
        user={user}
        busy={busy}
        error={error ? formatError(error) : null}
        onLogout={() => void handleLogout()}
        onChangePassword={() => {
          setError(null)
          setShowPasswordForm(true)
        }}
      />
      {showPasswordForm && <ChangePasswordForm required={false} onSubmit={handlePasswordChange} onCancel={() => setShowPasswordForm(false)} />}
      </>
    )
  }

  return (
    <main className="app-shell">
      <section className="auth-card">
        <div className="brand-mark" aria-hidden="true">K</div>
        <h1>Karma FPGB</h1>
        <LanguageSelector />
        <p className="subtitle">{t('platform')}</p>
        <form noValidate onSubmit={(event) => void handleLogin(event)}>
          <h2>{t('login')}</h2>
          <label htmlFor="email">{t('email')}</label>
          <input
            id="email" type="email" autoComplete="username"
            value={email} onChange={(event) => setEmail(event.target.value)}
            required disabled={busy}
          />
          <label htmlFor="password">{t('password')}</label>
          <input
            id="password" type="password" autoComplete="current-password"
            value={password} onChange={(event) => setPassword(event.target.value)}
            required disabled={busy}
          />
          <button type="submit" disabled={busy}>{busy ? t('signing_in') : t('sign_in')}</button>
        </form>
        {error && <p className="error-message" role="alert">{formatError(error)}</p>}
      </section>
    </main>
  )
}

export default App
