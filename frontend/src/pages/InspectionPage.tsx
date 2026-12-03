import { ArrowRight, FolderKanban, Plus } from 'lucide-react'
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getProjects, startInspection, type Project } from '../lib/api'

export function InspectionPage() {
  const navigate = useNavigate()
  const [projects, setProjects] = useState<Project[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    async function loadProjects() {
      try {
        const data = await getProjects()
        setProjects(data)
      } catch (caughtError) {
        setError(caughtError instanceof Error ? caughtError.message : 'Projekte konnten nicht geladen werden')
      } finally {
        setLoading(false)
      }
    }

    void loadProjects()
  }, [])

  const handleStartInspection = async (projectId: string) => {
    try {
      const inspection = await startInspection(projectId)
      sessionStorage.setItem('bauvision_active_project_id', projectId)
      sessionStorage.setItem('bauvision_active_inspection_id', inspection.id)
      navigate('/kamera')
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : 'Inspektion konnte nicht gestartet werden')
    }
  }

  return (
    <section className="space-y-6">
      <div className="rounded-[30px] border border-slate-200 bg-white p-5 shadow-soft sm:p-6">
        <p className="text-xs font-semibold uppercase tracking-[0.24em] text-brand-700">Inspektion</p>
        <h1 className="mt-2 text-3xl font-semibold text-slate-900">Neue Inspektion starten</h1>
      </div>

      {error ? <div className="rounded-2xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div> : null}

      {loading ? (
        <div className="rounded-[28px] border border-slate-200 bg-white p-6 text-sm text-slate-600 shadow-soft">
          Projekte werden geladen...
        </div>
      ) : projects.length === 0 ? (
        <div className="rounded-[28px] border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-600 shadow-soft">
          Noch keine Projekte vorhanden. Erstellen Sie zuerst ein Projekt, bevor Sie eine Inspektion starten.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {projects.map((project) => (
            <article key={project.id} className="rounded-[28px] border border-slate-200 bg-white p-5 shadow-soft">
              <div className="flex items-center gap-3">
                <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-brand-50 text-brand-900">
                  <FolderKanban size={20} />
                </div>
                <div>
                  <h2 className="text-lg font-semibold text-slate-900">{project.name}</h2>
                  <p className="text-sm text-slate-500">{project.client_name}</p>
                </div>
              </div>

              <p className="mt-4 text-sm text-slate-600">{project.site_street}, {project.site_zip} {project.site_city}</p>

              <button
                type="button"
                onClick={() => void handleStartInspection(project.id)}
                className="mt-5 inline-flex w-full items-center justify-center gap-2 rounded-2xl bg-brand-900 px-4 py-3 text-sm font-semibold text-white transition hover:bg-brand-800"
              >
                <Plus size={16} />
                Inspektion starten
                <ArrowRight size={16} />
              </button>
            </article>
          ))}
        </div>
      )}
    </section>
  )
}
