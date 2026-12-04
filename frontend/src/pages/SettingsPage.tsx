import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { clearSessionData, getCurrentUser, getHealth, type User } from '../lib/api'

export function SettingsPage() {
  const navigate = useNavigate()
  const [user, setUser] = useState<User | null>(null)
  const [providerMode, setProviderMode] = useState('mock')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    async function loadSettings() {
      try {
        const [currentUser, health] = await Promise.all([getCurrentUser(), getHealth()])
        setUser(currentUser)
        setProviderMode(health.provider_mode)
      } catch {
        setUser(null)
        setProviderMode('mock')
      } finally {
        setLoading(false)
      }
    }

    void loadSettings()
  }, [])

  function handleLogout() {
    clearSessionData()
    navigate('/login', { replace: true })
  }

  return (
    <section className="space-y-6">
      <div className="rounded-[30px] border border-slate-200 bg-white p-5 shadow-soft sm:p-6">
        <h1 className="text-3xl font-semibold text-slate-900">Einstellungen</h1>
        <p className="mt-2 text-sm text-slate-600">Kontodaten, Provider-Status und Abmeldung.</p>
      </div>

      {loading ? (
        <div className="rounded-[28px] border border-slate-200 bg-white p-6 text-sm text-slate-600 shadow-soft">
          Einstellungen werden geladen...
        </div>
      ) : (
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="rounded-[28px] border border-slate-200 bg-white p-5 shadow-soft">
            <h2 className="text-xl font-semibold text-slate-900">Profil</h2>
            <dl className="mt-4 space-y-4 text-sm text-slate-700">
              <div>
                <dt className="text-slate-500">Name</dt>
                <dd className="mt-1 font-medium text-slate-900">{user?.full_name ?? 'Nicht verfügbar'}</dd>
              </div>
              <div>
                <dt className="text-slate-500">E-Mail</dt>
                <dd className="mt-1 font-medium text-slate-900">{user?.email ?? 'Nicht verfügbar'}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Rolle</dt>
                <dd className="mt-1 font-medium text-slate-900">{user?.role ?? 'inspector'}</dd>
              </div>
            </dl>
          </div>

          <div className="rounded-[28px] border border-slate-200 bg-white p-5 shadow-soft">
            <h2 className="text-xl font-semibold text-slate-900">KI-Provider</h2>
            <div className="mt-4 rounded-2xl border border-emerald-200 bg-emerald-50 p-4">
              <p className="text-sm font-semibold uppercase tracking-[0.18em] text-emerald-700">Status</p>
              <p className="mt-2 text-lg font-semibold text-emerald-900">{providerMode === 'mock' ? 'Mock-Modus' : providerMode}</p>
              <p className="mt-2 text-sm text-emerald-800">
                {providerMode === 'mock'
                  ? 'Keine echten Daten werden an externe APIs übermittelt. Die KI-Analyse läuft lokal im Mock-Modus.'
                  : providerMode === 'groq'
                    ? 'Die KI-Analyse läuft über die Groq-API. Der API-Key wird ausschließlich vom Backend verwaltet.'
                    : 'Der KI-Provider konnte nicht ermittelt werden.'}
              </p>
            </div>

            <button
              type="button"
              onClick={handleLogout}
              className="mt-6 inline-flex items-center justify-center rounded-2xl bg-slate-900 px-4 py-3 text-sm font-medium text-white transition hover:bg-slate-800"
            >
              Abmelden
            </button>
          </div>
        </div>
      )}
    </section>
  )
}
