import { useEffect, useState } from 'react'

import {
  createProjectReport,
  downloadProjectReport,
  getProjectReports,
  getProjects,
  previewProjectReport,
  type Project,
  type ReportRecord,
} from '../lib/api'

export function ReportsPage() {
  const [projects, setProjects] = useState<Project[]>([])
  const [selectedProjectId, setSelectedProjectId] = useState('')
  const [reports, setReports] = useState<ReportRecord[]>([])
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const loadProjects = async () => {
      try {
        const projectList = await getProjects()
        setProjects(projectList)
        if (!selectedProjectId && projectList[0]) {
          setSelectedProjectId(projectList[0].id)
        }
      } catch (caughtError) {
        setError(caughtError instanceof Error ? caughtError.message : 'Projekte konnten nicht geladen werden')
      }
    }

    void loadProjects()
  }, [selectedProjectId])

  useEffect(() => {
    if (!selectedProjectId) {
      setReports([])
      setLoading(false)
      return
    }

    const loadReports = async () => {
      setLoading(true)
      try {
        const projectReports = await getProjectReports(selectedProjectId)
        setReports(projectReports)
        setError(null)
      } catch (caughtError) {
        setError(caughtError instanceof Error ? caughtError.message : 'Berichte konnten nicht geladen werden')
      } finally {
        setLoading(false)
      }
    }

    void loadReports()
  }, [selectedProjectId])

  const handleCreateReport = async () => {
    if (!selectedProjectId) {
      return
    }

    setGenerating(true)
    setError(null)
    try {
      await createProjectReport(selectedProjectId)
      const refreshedReports = await getProjectReports(selectedProjectId)
      setReports(refreshedReports)
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : 'Bericht konnte nicht erstellt werden')
    } finally {
      setGenerating(false)
    }
  }

  const handlePreview = async (reportId: string) => {
    try {
      const nextPreviewUrl = await previewProjectReport(reportId)
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl)
      }
      setPreviewUrl(nextPreviewUrl)
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : 'Bericht konnte nicht angezeigt werden')
    }
  }

  const handleDownload = async (reportId: string) => {
    try {
      await downloadProjectReport(reportId)
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : 'Bericht konnte nicht heruntergeladen werden')
    }
  }

  return (
    <section className="space-y-6">
      <div className="flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-stone-900">Berichte</h1>
          <p className="text-sm text-stone-600">Professionelle PDF-Berichte aus den bestätigten Mängeln und Projektinformationen.</p>
        </div>

        <div className="flex flex-col gap-3 md:flex-row md:items-center">
          <label className="flex flex-col text-sm font-medium text-stone-700">
            Projekt
            <select
              value={selectedProjectId}
              onChange={(event) => setSelectedProjectId(event.target.value)}
              className="mt-1 rounded-md border border-stone-300 bg-white px-3 py-2 text-sm text-stone-900"
            >
              {projects.length === 0 ? (
                <option value="">Keine Projekte</option>
              ) : (
                projects.map((project) => (
                  <option key={project.id} value={project.id}>
                    {project.name}
                  </option>
                ))
              )}
            </select>
          </label>

          <button
            type="button"
            disabled={!selectedProjectId || generating}
            onClick={handleCreateReport}
            className="inline-flex items-center justify-center rounded-md bg-amber-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-amber-700 disabled:cursor-not-allowed disabled:bg-stone-300"
          >
            {generating ? 'Erstelle...' : 'Bericht generieren'}
          </button>
        </div>
      </div>

      {error ? (
        <div className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</div>
      ) : null}

      <div className="rounded-xl border border-stone-200 bg-white p-4 shadow-sm">
        <h2 className="mb-3 text-lg font-semibold text-stone-900">Vorhandene Berichte</h2>

        {loading ? (
          <p className="text-sm text-stone-500">Berichte werden geladen...</p>
        ) : reports.length === 0 ? (
          <p className="text-sm text-stone-500">Für dieses Projekt wurden noch keine PDF-Berichte erstellt.</p>
        ) : (
          <div className="space-y-3">
            {reports.map((report) => (
              <div key={report.id} className="flex flex-col gap-3 rounded-lg border border-stone-200 bg-stone-50 p-3 md:flex-row md:items-center md:justify-between">
                <div>
                  <p className="font-medium text-stone-900">{report.title}</p>
                  <p className="text-sm text-stone-600">
                    {report.generated_at ? new Date(report.generated_at).toLocaleString('de-DE') : 'Noch nicht generiert'}
                  </p>
                </div>

                <div className="flex items-center gap-2">
                  <span className="rounded-full bg-emerald-100 px-2 py-1 text-xs font-medium text-emerald-700">{report.status}</span>
                  <button
                    type="button"
                    onClick={() => void handlePreview(report.id)}
                    className="rounded-md border border-stone-300 bg-white px-3 py-1.5 text-sm font-medium text-stone-800 hover:bg-stone-100"
                  >
                    Bericht ansehen
                  </button>
                  <button
                    type="button"
                    onClick={() => void handleDownload(report.id)}
                    className="rounded-md border border-stone-300 bg-white px-3 py-1.5 text-sm font-medium text-stone-800 hover:bg-stone-100"
                  >
                    Herunterladen
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {previewUrl ? (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-stone-950/60 p-4">
          <div className="flex h-[90vh] w-full max-w-5xl flex-col overflow-hidden rounded-2xl border border-stone-200 bg-white shadow-2xl">
            <div className="flex items-center justify-between border-b border-stone-200 px-4 py-3">
              <h3 className="text-lg font-semibold text-stone-900">PDF-Vorschau</h3>
              <button
                type="button"
                onClick={() => {
                  if (previewUrl) {
                    URL.revokeObjectURL(previewUrl)
                  }
                  setPreviewUrl(null)
                }}
                className="rounded-md border border-stone-300 px-2 py-1 text-sm text-stone-700 hover:bg-stone-100"
              >
                Schließen
              </button>
            </div>
            <iframe title="Berichtsvorschau" src={previewUrl} className="h-full w-full bg-white" />
          </div>
        </div>
      ) : null}
    </section>
  )
}
