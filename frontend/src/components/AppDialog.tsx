import { useLayoutEffect, useRef } from 'react'
import type { ReactNode } from 'react'
import './AppDialog.css'

type Props = {
  label: string
  className: string
  onDismiss: () => void
  busy?: boolean
  requireExplicitClose?: boolean
  children: ReactNode
}

/**
 * label da nombre accesible al diálogo y children contiene sus controles.
 * La pantalla propietaria monta el diálogo al seleccionar un registro y lo
 * desmonta al cerrar. showModal coloca la ficha en la capa modal del navegador:
 * el listado conserva su desplazamiento y queda fuera del recorrido de Tab.
 * Un lote con resultados pendientes se cierra con Finalizar para conservar la opción de reintento.
 * Si una ficha abre un editor, Escape cierra solo el diálogo superior.
 */
export default function AppDialog({ label, className, onDismiss, busy = false, requireExplicitClose = false, children }: Props) {
  const ref = useRef<HTMLDialogElement>(null)

  // TODO(PEC2): cubrir en navegador el retorno del foco al control de apertura
  // al cerrar un editor anidado y, después, su ficha (RNF07).
  useLayoutEffect(() => {
    const dialog = ref.current
    if (!dialog) return
    dialog.showModal()
    return () => dialog.close()
  }, [])

  return (
    <dialog ref={ref} className={`app-dialog ${className}`} aria-label={label}
      aria-busy={busy || undefined}
      onCancel={(event) => {
        // React controla el desmontaje. Escape respeta el mismo bloqueo que Cancelar durante el guardado.
        // React propaga cancel a los componentes ancestros, incluida la ficha que contiene este editor.
        event.stopPropagation()
        event.preventDefault()
        if (!busy && !requireExplicitClose) onDismiss()
      }}>
      {children}
    </dialog>
  )
}
