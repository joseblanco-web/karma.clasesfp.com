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
  const [user, setUser] = useState<AuthUser | null>(null)
  const [checking, setChecking] = useState(true)
  const [busy, setBusy] = useState(false)
  const [showPasswordForm, setShowPasswordForm] = useState(false)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)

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
    setBusy(true)
    setError(null)
    try {
      const authenticated = await signIn(email, password)
      setUser(authenticated)
      setPassword('')
      setShowPasswordForm(false)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Error inesperado.')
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
      setError(cause instanceof Error ? cause.message : 'No se ha podido cerrar la sesión.')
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
        <section className="auth-card"><h1>Karma FPGB</h1><p role="status">Comprobando la sesión...</p></section>
      </main>
    )
  }

  // El backend también impide las operaciones protegidas hasta que se complete el cambio obligatorio.
  if (user?.must_change_password) {
    return (
      <main className="app-shell">
        <div className="password-stack">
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
              Cerrar sesión
            </button>
          )}
          {error && <p className="error-message" role="alert">{error}</p>}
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
        error={error}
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
        <p className="subtitle">Plataforma de gestión de Karma</p>
        <form onSubmit={(event) => void handleLogin(event)}>
          <h2>Iniciar sesión</h2>
          <label htmlFor="email">Correo electrónico</label>
          <input
            id="email" type="email" autoComplete="username"
            value={email} onChange={(event) => setEmail(event.target.value)}
            required disabled={busy}
          />
          <label htmlFor="password">Contraseña</label>
          <input
            id="password" type="password" autoComplete="current-password"
            value={password} onChange={(event) => setPassword(event.target.value)}
            required disabled={busy}
          />
          <button type="submit" disabled={busy}>{busy ? 'Validando...' : 'Entrar'}</button>
        </form>
        {error && <p className="error-message" role="alert">{error}</p>}
      </section>
    </main>
  )
}

export default App
