import { AlertTriangle, CalendarDays, CheckCircle2, ShieldCheck } from 'lucide-react'
import { useEffect, useState } from 'react'
import { getProject, getProjectDefects, type DefectRecord } from '../lib/api'

const statusMap: Record<string, string> = {
  neu: 'Neu',
  in_pruefung: 'In Prüfung',
  bestaetigt: 'Bestätigt',
  zur_nachpruefung: 'Zur Nachprüfung',
  behoben: 'Behoben',
  abgeschlossen: 'Abgeschlossen',
}

export function DefectsPage() {
  const [projectId, setProjectId] = useState<string | null>(null)
  const [projectName, setProjectName] = useState<string>('')
  const [defects, setDefects] = useState<DefectRecord[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const activeProjectId = sessionStorage.getItem('bauvision_active_project_id')
    if (!activeProjectId) {
      setError('Bitte zuerst ein Projekt öffnen.')
      setLoading(false)
      return
    }

    setProjectId(activeProjectId)

    Promise.all([getProject(activeProjectId), getProjectDefects(activeProjectId)])
      .then(([project, projectDefects]) => {
        setProjectName(project.name)
        setDefects(projectDefects)
        setError(null)
      })
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : 'Mängel konnten nicht geladen werden.')
      })
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return <p className="text-slate-600">Mängel werden geladen…</p>
  }

  return (
    <section className="space-y-6">
      <div className="flex items-center justify-between gap-3">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.24em] text-brand-700">Mängel</p>
          <h1 className="mt-2 text-3xl font-semibold text-slate-900">Bestätigte Mängel</h1>
        </div>
        <div className="rounded-full border border-brand-200 bg-brand-50 px-3 py-1.5 text-xs font-semibold text-brand-900">
          {projectName || 'Projekt'}
        </div>
      </div>

      {error ? <p className="rounded-2xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</p> : null}

      {!projectId ? null : null}

      {defects.length === 0 ? (
        <div className="rounded-[30px] border border-dashed border-slate-300 bg-white p-8 text-center shadow-soft">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-slate-100 text-slate-600">
            <AlertTriangle size={22} />
          </div>
          <h2 className="mt-4 text-xl font-semibold text-slate-900">Noch keine Mängel bestätigt</h2>
          <p className="mt-2 text-sm text-slate-500">Nach der KI-Analyse und Bestätigung durch den Inspektor erscheinen die Defekte hier.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {defects.map((defect) => (
            <article key={defect.id} className="rounded-[30px] border border-slate-200 bg-white p-4 shadow-soft sm:p-5">
              <div className="flex flex-col gap-3 md:flex-row md:items-start md:justify-between">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="rounded-full bg-brand-50 px-2.5 py-1 text-xs font-semibold text-brand-900">
                      {defect.category}
                    </span>
                    <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-700">
                      {statusMap[defect.status] ?? defect.status}
                    </span>
                  </div>
                  <h2 className="mt-3 text-xl font-semibold text-slate-900">{defect.title}</h2>
                  <p className="mt-2 text-sm text-slate-700">{defect.description}</p>
                </div>

                <div className="flex items-center gap-2 rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1.5 text-xs font-semibold text-emerald-700">
                  <ShieldCheck size={14} />
                  {defect.ai_generated ? 'KI-generiert' : 'Manuell'}
                </div>
              </div>

              <div className="mt-4 grid gap-3 md:grid-cols-3">
                <div className="rounded-2xl bg-slate-50 p-3">
                  <div className="flex items-center gap-2 text-xs font-medium uppercase tracking-[0.18em] text-slate-500">
                    <CalendarDays size={14} />
                    Datum
                  </div>
                  <p className="mt-2 text-sm font-medium text-slate-900">
                    {defect.created_at ? new Date(defect.created_at).toLocaleDateString('de-DE') : 'Ohne Datum'}
                  </p>
                </div>

                <div className="rounded-2xl bg-slate-50 p-3">
                  <div className="flex items-center gap-2 text-xs font-medium uppercase tracking-[0.18em] text-slate-500">
                    <CheckCircle2 size={14} />
                    Bestätigung
                  </div>
                  <p className="mt-2 text-sm font-medium text-slate-900">
                    {defect.inspector_confirmed ? 'Vom Inspektor bestätigt' : 'Noch offen'}
                  </p>
                </div>

                <div className="rounded-2xl bg-slate-50 p-3">
                  <div className="flex items-center gap-2 text-xs font-medium uppercase tracking-[0.18em] text-slate-500">
                    <AlertTriangle size={14} />
                    Konfidenz
                  </div>
                  <p className="mt-2 text-sm font-medium text-slate-900">
                    {defect.ai_confidence !== null ? `${Math.round(defect.ai_confidence * 100)}%` : '–'}
                  </p>
                </div>
              </div>

              {defect.visible_features.length ? (
                <ul className="mt-4 flex flex-wrap gap-2">
                  {defect.visible_features.map((feature) => (
                    <li key={feature} className="rounded-full bg-slate-100 px-2.5 py-1 text-xs text-slate-700 ring-1 ring-slate-200">
                      {feature}
                    </li>
                  ))}
                </ul>
              ) : null}
            </article>
          ))}
        </div>
      )}
    </section>
  )
}
