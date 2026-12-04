import {
  AlertTriangle,
  Camera,
  FileText,
  FolderKanban,
  LayoutDashboard,
  LogOut,
  PlusSquare,
  Settings,
} from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { clearSessionData } from '../lib/api'

type NavItem = {
  to: string
  label: string
  icon: LucideIcon
}

const desktopNavItems: NavItem[] = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/projekte', label: 'Projekte', icon: FolderKanban },
  { to: '/inspektion', label: 'Neue Inspektion', icon: PlusSquare },
  { to: '/kamera', label: 'KI-Kamera', icon: Camera },
  { to: '/maengel', label: 'Mängel', icon: AlertTriangle },
  { to: '/berichte', label: 'Berichte', icon: FileText },
  { to: '/einstellungen', label: 'Einstellungen', icon: Settings },
]

const mobileNavItems: NavItem[] = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/projekte', label: 'Projekte', icon: FolderKanban },
  { to: '/kamera', label: 'Kamera', icon: Camera },
  { to: '/maengel', label: 'Mängel', icon: AlertTriangle },
]

function linkClass(isActive: boolean): string {
  return [
    'group flex items-center gap-3 rounded-2xl px-3 py-3 text-sm font-medium transition-all duration-200',
    isActive
      ? 'bg-brand-900 text-white shadow-soft'
      : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900',
  ].join(' ')
}

export function AppLayout() {
  const navigate = useNavigate()

  function handleLogout() {
    clearSessionData()
    navigate('/login', { replace: true })
  }

  return (
    <div className="min-h-svh bg-slate-100 text-slate-800">
      <header className="sticky top-0 z-20 flex items-center justify-between border-b border-slate-200 bg-white/80 px-4 py-3 backdrop-blur-md md:hidden">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-900 text-sm font-semibold text-white">
            BV
          </div>
          <div>
            <p className="text-sm font-semibold text-brand-900">BauVision AI</p>
            <p className="text-[10px] uppercase tracking-[0.18em] text-slate-500">Baustellenmanagement</p>
          </div>
        </div>

        <button
          type="button"
          onClick={handleLogout}
          className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-700"
        >
          <LogOut size={14} />
          Abmelden
        </button>
      </header>

      <div className="md:flex">
        <aside className="hidden min-h-svh w-72 shrink-0 border-r border-slate-200 bg-slate-950 p-4 md:flex md:flex-col">
          <div className="mb-8 flex items-center gap-3 rounded-2xl border border-white/10 bg-white/5 px-3 py-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-brand-700 text-base font-bold text-white shadow-soft">
              BV
            </div>
            <div>
              <p className="text-lg font-semibold text-white">BauVision AI</p>
              <p className="text-[11px] uppercase tracking-[0.2em] text-slate-300">Field Ops</p>
            </div>
          </div>

          <nav className="flex flex-col gap-1.5" aria-label="Hauptnavigation">
            {desktopNavItems.map(({ to, label, icon: Icon }) => (
              <NavLink key={to} to={to} end={to === '/'} className={({ isActive }) => linkClass(isActive)}>
                <Icon size={18} />
                <span>{label}</span>
              </NavLink>
            ))}
          </nav>

          <div className="mt-auto rounded-2xl border border-white/10 bg-white/5 p-3">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-700 text-sm font-semibold text-white">
                ML
              </div>
              <div className="min-w-0">
                <p className="truncate text-sm font-semibold text-white">BauVision-Benutzer</p>
                <p className="truncate text-xs text-slate-300">Leiter Baustelle</p>
              </div>
            </div>
            <button
              type="button"
              onClick={handleLogout}
              className="mt-4 inline-flex w-full items-center justify-center gap-2 rounded-xl border border-white/10 bg-slate-900 px-3 py-2 text-sm font-medium text-slate-200 transition hover:border-slate-600 hover:text-white"
            >
              <LogOut size={16} />
              Abmelden
            </button>
          </div>
        </aside>

        <main className="min-w-0 flex-1 p-4 pb-28 md:p-8 md:pb-8">
          <Outlet />
        </main>
      </div>

      <nav className="fixed inset-x-0 bottom-0 z-30 border-t border-slate-200 bg-white/95 pb-[max(0.75rem,env(safe-area-inset-bottom))] shadow-[0_-10px_30px_rgba(15,23,42,0.08)] backdrop-blur-md md:hidden" aria-label="Mobile Navigation">
        <ul className="grid grid-cols-4 gap-1 px-2 py-2 text-center text-[10px] font-medium">
          {mobileNavItems.map(({ to, label, icon: Icon }) => (
            <li key={to}>
              <NavLink
                to={to}
                end={to === '/'}
                className={({ isActive }) =>
                  [
                    'flex h-14 flex-col items-center justify-center gap-1 rounded-xl px-1 transition-all',
                    isActive ? 'bg-brand-50 text-brand-900' : 'text-slate-500 hover:bg-slate-100',
                  ].join(' ')
                }
              >
                <Icon size={18} />
                <span>{label}</span>
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
    </div>
  )
}
