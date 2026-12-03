import { ArrowRight, FolderKanban, Gauge, MapPinned, Plus, ShieldCheck } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getProjects, type Project } from '../lib/api'

export function DashboardPage() {
  const [projects, setProjects] = useState<Project[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    getProjects()
      .then((data) => {
        setProjects(data)
        setError(null)
      })
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : 'Unbekannter Fehler')
      })
      .finally(() => setLoading(false))
  }, [])

  const recentProjects = [...projects]
    .sort((left, right) => new Date(right.created_at).getTime() - new Date(left.created_at).getTime())
    .slice(0, 3)

  const stats = [
    { label: 'Projekte', value: loading ? '…' : String(projects.length), icon: FolderKanban, accent: 'bg-brand-50 text-brand-900' },
    { label: 'Offene Mängel', value: '0', icon: ShieldCheck, accent: 'bg-amber-50 text-amber-700' },
    { label: 'Inspektionen', value: String(recentProjects.length), icon: Gauge, accent: 'bg-emerald-50 text-emerald-700' },
  ]

  return (
    <section className="space-y-6">
      <div className="flex flex-col gap-4 rounded-[28px] border border-slate-200 bg-gradient-to-r from-brand-900 via-brand-800 to-sky-600 p-5 text-white shadow-soft sm:p-6">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.24em] text-blue-100">Übersicht</p>
            <h1 className="mt-2 text-2xl font-semibold sm:text-3xl">Guten Tag</h1>
          </div>
          <div className="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-3 py-1.5 text-sm text-blue-50">
            <MapPinned size={16} />
            Baustellenbereich Nord
          </div>
        </div>
      </div>

      {error && (
        <div className="rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>
      )}

      <div className="grid gap-4 md:grid-cols-3">
        {stats.map(({ label, value, icon: Icon, accent }) => (
          <div key={label} className="rounded-3xl border border-slate-200 bg-white p-4 shadow-soft">
            <div className="flex items-center justify-between">
              <div className={`flex h-11 w-11 items-center justify-center rounded-2xl ${accent}`}>
                <Icon size={20} />
              </div>
              <span className="text-xs font-medium uppercase tracking-[0.22em] text-slate-400">Live</span>
            </div>
            <p className="mt-5 text-sm text-slate-500">{label}</p>
            <p className="mt-2 text-3xl font-semibold text-slate-900">{value}</p>
          </div>
        ))}
      </div>

      <div className="grid gap-4 lg:grid-cols-[1.1fr_0.9fr]">
        <div className="rounded-3xl border border-slate-200 bg-white p-4 shadow-soft sm:p-5">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-lg font-semibold text-slate-900">Schnellzugriff</h2>
            <span className="text-xs uppercase tracking-[0.2em] text-slate-400">Aktionen</span>
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            <Link
              to="/inspektion"
              className="group flex items-center justify-between rounded-2xl bg-brand-900 p-4 text-left text-white shadow-soft transition hover:-translate-y-0.5 hover:bg-brand-800"
            >
              <div>
                <p className="text-sm text-blue-100">Baufortschritt</p>
                <p className="mt-1 text-lg font-semibold">Neue Inspektion</p>
              </div>
              <ArrowRight className="transition group-hover:translate-x-1" size={18} />
            </Link>

            <Link
              to="/projekte"
              className="group flex items-center justify-between rounded-2xl border border-slate-200 bg-slate-50 p-4 text-left text-slate-900 transition hover:-translate-y-0.5 hover:border-brand-200 hover:bg-brand-50"
            >
              <div>
                <p className="text-sm text-slate-500">Portfolio</p>
                <p className="mt-1 text-lg font-semibold">Neues Projekt</p>
              </div>
              <Plus size={20} />
            </Link>
          </div>
        </div>

        <div className="rounded-3xl border border-slate-200 bg-white p-4 shadow-soft sm:p-5">
          <h2 className="text-lg font-semibold text-slate-900">Letzte Aktivitäten</h2>
          <div className="mt-4 space-y-3">
            {loading ? (
              <p className="text-sm text-slate-500">Aktivitäten werden geladen…</p>
            ) : recentProjects.length === 0 ? (
              <p className="text-sm text-slate-500">Noch keine Projekte angelegt.</p>
            ) : (
              recentProjects.map((project) => (
                <div key={project.id} className="flex items-center justify-between gap-3 rounded-2xl bg-slate-50 p-3">
                  <div className="min-w-0">
                    <p className="truncate font-medium text-slate-900">{project.name}</p>
                    <p className="mt-1 text-sm text-slate-500">{project.site_city}</p>
                  </div>
                  <span className="shrink-0 rounded-full bg-emerald-100 px-2.5 py-1 text-[10px] font-semibold uppercase tracking-[0.12em] text-emerald-700">
                    aktiv
                  </span>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </section>
  )
}
