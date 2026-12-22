import { usePilotTranslation } from '../i18n'
import LanguageSelector from './LanguageSelector'
import TeacherGroups from './TeacherGroups'
import { useState } from 'react'
import AdminReports from './AdminReports'
import AdminCancellations from './AdminCancellations'
import AdminUsers from './AdminUsers'
import AdminAcademic from './AdminAcademic'
import AdminCatalogs from './AdminCatalogs'
import GroupRanking from './GroupRanking'
import AdminSystem from './AdminSystem'
import StudentKarma from './StudentKarma'
import type { AuthUser } from '../api/auth'

type SectionId =
  | 'home'
  | 'users'
  | 'academic'
  | 'records'
  | 'behaviors'
  | 'settings'
  | 'catalogs'
  | 'teacher-groups'
  | 'transactions'
  | 'my-karma'
  | 'ranking'

type NavItem = { id: SectionId; title: string; description: string }

const HOME: NavItem = {
  id: 'home',
  title: 'Inicio',
  description: 'Resumen de las opciones disponibles para tu rol.',
}

const ADMIN_ITEMS: NavItem[] = [
  HOME,
  { id: 'users', title: 'Usuarios', description: 'Gestión de cuentas y permisos.' },
  { id: 'academic', title: 'Académico', description: 'Grupos, alumnado, matrículas y asignaciones docentes.' },
  { id: 'records', title: 'Registros', description: 'Anotaciones, anulaciones y auditoría.' },
  { id: 'catalogs', title: 'Catálogos', description: 'Conductas y niveles de karma.' },
  { id: 'settings', title: 'Configuración', description: 'Opciones globales y copias de seguridad.' },
  { id: 'ranking', title: 'Clasificación', description: 'Clasificación por grupo con los datos autorizados.' },
]
const TEACHER_ITEMS: NavItem[] = [
  HOME,
  { id: 'teacher-groups', title: 'Mis grupos', description: 'Consulta el alumnado y registra movimientos de karma.' },
  { id: 'ranking', title: 'Clasificación', description: 'Clasificación por grupo con los datos autorizados.' },
]
const STUDENT_ITEMS: NavItem[] = [
  HOME,
  { id: 'my-karma', title: 'Mi karma', description: 'Información individual autorizada.' },
  { id: 'ranking', title: 'Clasificación', description: 'Clasificación por grupo con los datos autorizados.' },
]

const RECORD_VIEWS = [
  { id: 'movements', title: 'Anotaciones' },
  { id: 'cancellations', title: 'Anulaciones' },
  { id: 'audit', title: 'Auditoría' },
] as const

function AdminRecords() {
  const { label } = usePilotTranslation()
  const [view, setView] = useState<(typeof RECORD_VIEWS)[number]['id']>('movements')

  return (
    <>
      <div className="academic-tabs" role="group" aria-label={label("Tipo de registro")}>
        {RECORD_VIEWS.map(({ id, title }) => (
          <button key={id} type="button" aria-pressed={view === id}
            className={view === id ? 'academic-tab-selected' : 'button-secondary'}
            onClick={() => setView(id)}>
            {label(title)}
          </button>
        ))}
      </div>
      {view === 'cancellations' ? <AdminCancellations /> : <AdminReports key={view} mode={view} />}
    </>
  )
}

function itemsFor(role: string): NavItem[] {
  switch (role) {
    case 'ADMINISTRATOR': return ADMIN_ITEMS
    case 'TEACHER': return TEACHER_ITEMS
    case 'STUDENT': return STUDENT_ITEMS
    default: return []
  }
}

function roleLabel(role: string): string {
  switch (role) {
    case 'ADMINISTRATOR': return 'Administración'
    case 'TEACHER': return 'Profesorado'
    case 'STUDENT': return 'Alumnado'
    default: return 'Rol desconocido'
  }
}

interface Props {
  user: AuthUser
  busy: boolean
  error: string | null
  onLogout: () => void
  onChangePassword: () => void
}

/**
 * Navegación y página de inicio de cada perfil.
 * Selecciona el menú a partir de user.role y conserva la sección activa. Delega el cierre de
 * sesión y el cambio de contraseña en App. Mientras hay un lote docente pendiente, bloquea las
 * acciones que abandonarían el registro.
 */
export default function RoleDashboard({
  user, busy, error, onLogout, onChangePassword,
}: Props) {
  const { t, label } = usePilotTranslation()
  const [section, setSection] = useState<SectionId>('home')
  const [navLocked, setNavLocked] = useState(false)
  const items = itemsFor(user.role)
  const selected = items.find((item) => item.id === section) ?? HOME
  const displayName = [user.first_name, user.last_name]
    .filter(Boolean)
    .join(' ') || user.email

  return (
    <div className="dashboard-shell">
      <aside className="sidebar" aria-label={t('navigation')}>
        <div className="sidebar-brand">
          <div className="brand-mark" aria-hidden="true">K</div>
          <div><strong>Karma FPGB</strong><small>{label(roleLabel(user.role))}</small></div>
        </div>
        <nav className="main-nav" aria-label={t('role_sections')}>
          {items.map((item) => (
            <button
              type="button"
              key={item.id}
              className={selected.id === item.id ? 'nav-item active' : 'nav-item'}
              aria-current={selected.id === item.id ? 'page' : undefined}
              disabled={navLocked}
              onClick={() => setSection(item.id)}
            >
              {label(item.title)}
            </button>
          ))}
        </nav>
      </aside>

      <div className="dashboard-main">
        <header className="topbar">
          <div className="identity">
            <strong>{displayName}</strong>
            <span>{user.email}</span>
          </div>
          <div className="topbar-actions">
            <LanguageSelector />
            <button className="button-secondary" type="button" onClick={onChangePassword} disabled={busy || navLocked}>
              {t('change_password')}
            </button>
            <button type="button" onClick={onLogout} disabled={busy || navLocked}>
              {busy ? t('signing_out') : t('sign_out')}
            </button>
          </div>
        </header>
        <main className="dashboard-content">
          {navLocked && (
            <p className="bulk-warning" role="status">
              Tienes un registro múltiple en curso o pendiente de revisión. Finalízalo antes de cambiar de sección o cerrar sesión.
            </p>
          )}
          <p className="eyebrow">{label(roleLabel(user.role))}</p>
          <h1>{label(selected.title)}</h1>
          <p className="subtitle">{label(selected.description)}</p>

          {user.role === 'ADMINISTRATOR' && section === 'home' ? (
            <AdminReports mode="summary" />
          ) : user.role === 'STUDENT' && section === 'home' ? (
            <StudentKarma compact />
          ) : section === 'home' ? (
            <div className="feature-grid">
              {items.filter((item) => item.id !== 'home').map((item) => (
                <button className="feature-card" type="button" key={item.id} disabled={navLocked} onClick={() => setSection(item.id)}>
                  <strong>{label(item.title)}</strong>
                  <span>{label(item.description)}</span>
                  <small>{t('see_section')}</small>
                </button>
              ))}
              {items.length === 0 && <p>Tu rol no tiene un panel configurado. Contacta con administración.</p>}
            </div>
          ) : section === 'teacher-groups' && user.role === 'TEACHER' ? (
            <TeacherGroups onBulkLockChanged={setNavLocked} />
          ) : user.role === 'ADMINISTRATOR' && section === 'users' ? (
            <AdminUsers currentUserId={user.id} />
          ) : user.role === 'ADMINISTRATOR' && section === 'academic' ? (
            <AdminAcademic />
          ) : user.role === 'ADMINISTRATOR' && section === 'catalogs' ? (
            <AdminCatalogs initialTab="behaviors" />
          ) : user.role === 'ADMINISTRATOR' && section === 'settings' ? (
            <AdminSystem />
          ) : user.role === 'ADMINISTRATOR' && section === 'records' ? (
            <AdminRecords />
          ) : user.role === 'STUDENT' && section === 'my-karma' ? (
            <StudentKarma />
          ) : section === 'ranking' && (user.role === 'STUDENT' || user.role === 'TEACHER' || user.role === 'ADMINISTRATOR') ? (
            <GroupRanking role={user.role === 'STUDENT' ? 'STUDENT' : user.role === 'TEACHER' ? 'TEACHER' : 'ADMINISTRATOR'} />
          ) : (
            <section className="placeholder-panel">
              <h2>{label(selected.title)}</h2>
              <p>
                La navegación de esta sección está preparada. Las funciones y los datos estarán disponibles en el próximo módulo.
              </p>
              <button className="button-secondary" type="button" onClick={() => setSection('home')}>
                Volver al inicio
              </button>
            </section>
          )}
          {error && <p className="error-message" role="alert">{error}</p>}
        </main>
      </div>
    </div>
  )
}
