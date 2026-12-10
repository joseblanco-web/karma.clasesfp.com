import AppDialog from './AppDialog'
import { useState } from 'react'
import type { FormEvent } from 'react'

interface Props {
  required: boolean
  onSubmit: (
    currentPassword: string,
    newPassword: string,
    confirmPassword: string,
  ) => Promise<void>
  onCancel?: () => void
}

/**
 * Cambio de contraseña voluntario u obligatorio.
 * required elige entre la pantalla de primer acceso y el diálogo que se abre desde el panel.
 * Comprueba la confirmación antes de entregar las tres contraseñas a onSubmit y bloquea los
 * controles durante la petición.
 */
export default function ChangePasswordForm({
  required,
  onSubmit,
  onCancel,
}: Props) {
  const [currentPassword, setCurrentPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)

    if (newPassword !== confirmPassword) {
      setError('La confirmación no coincide con la nueva contraseña.')
      return
    }
    if (newPassword === currentPassword) {
      setError('La nueva contraseña debe ser diferente de la actual.')
      return
    }

    setBusy(true)
    try {
      await onSubmit(currentPassword, newPassword, confirmPassword)
      setCurrentPassword('')
      setNewPassword('')
      setConfirmPassword('')
    } catch (cause) {
      setError(
        cause instanceof Error
          ? cause.message
          : 'No se ha podido cambiar la contraseña.',
      )
    } finally {
      setBusy(false)
    }
  }

  const content = (
    <>
      <div className="brand-mark" aria-hidden="true">K</div>
      <h1 id="password-heading">Cambiar la contraseña</h1>
      <p className="subtitle">
        {required
          ? 'Debes cambiar la contraseña antes de utilizar Karma FPGB.'
          : 'Actualiza la contraseña de tu cuenta.'}
      </p>
      {required && (
        <p className="notice" role="status">
          Por seguridad, las funciones de tu rol están bloqueadas hasta que completes el cambio.
        </p>
      )}
      <form onSubmit={(event) => void handleSubmit(event)}>
        <label htmlFor="current-password">Contraseña actual</label>
        <input
          id="current-password"
          type="password"
          autoComplete="current-password"
          value={currentPassword}
          onChange={(event) => setCurrentPassword(event.target.value)}
          required
          disabled={busy}
        />
        <label htmlFor="new-password">Nueva contraseña</label>
        <input
          id="new-password"
          type="password"
          autoComplete="new-password"
          value={newPassword}
          onChange={(event) => setNewPassword(event.target.value)}
          required
          disabled={busy}
        />
        <label htmlFor="confirm-password">Confirmar contraseña</label>
        <input
          id="confirm-password"
          type="password"
          autoComplete="new-password"
          value={confirmPassword}
          onChange={(event) => setConfirmPassword(event.target.value)}
          required
          disabled={busy}
        />
        <button type="submit" disabled={busy}>
          {busy ? 'Guardando...' : 'Guardar la nueva contraseña'}
        </button>
        {!required && onCancel && (
          <button
            type="button"
            className="button-secondary"
            disabled={busy}
            onClick={onCancel}
          >
            Cancelar
          </button>
        )}
        {error && <p className="error-message" role="alert">{error}</p>}
      </form>
    </>
  )
  if (!required && onCancel) return (
    <AppDialog className="auth-card" label="Cambiar la contraseña" busy={busy} onDismiss={onCancel}>{content}</AppDialog>
  )
  return <section className="auth-card" aria-labelledby="password-heading">{content}</section>
}
