import { ArrowRight, CalendarDays, MapPin, PencilLine, Plus, Trash2 } from 'lucide-react'
import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { Link } from 'react-router-dom'
import {
  createProject,
  deleteProject,
  getProjects,
  type Project,
  type ProjectFormData,
  updateProject,
} from '../lib/api'

const emptyForm: ProjectFormData = {
  name: '',
  client_name: '',
  client_contact: '',
  site_street: '',
  site_zip: '',
  site_city: '',
  site_country: 'Deutschland',
  inspection_date: '',
  notes: '',
}

export function ProjectsPage() {
  const [projects, setProjects] = useState<Project[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [isModalOpen, setIsModalOpen] = useState(false)
  const [editingProjectId, setEditingProjectId] = useState<string | null>(null)
  const [form, setForm] = useState<ProjectFormData>(emptyForm)

  useEffect(() => {
    loadProjects()
  }, [])

  async function loadProjects() {
    setLoading(true)
    try {
      const data = await getProjects()
      setProjects(data)
      setError(null)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Projekte konnten nicht geladen werden')
    } finally {
      setLoading(false)
    }
  }

  function openCreateModal() {
    setEditingProjectId(null)
    setForm(emptyForm)
    setIsModalOpen(true)
  }

  function openEditModal(project: Project) {
    setEditingProjectId(project.id)
    setForm({
      name: project.name,
      client_name: project.client_name,
      client_contact: project.client_contact,
      site_street: project.site_street,
      site_zip: project.site_zip,
      site_city: project.site_city,
      site_country: project.site_country,
      inspection_date: project.inspection_date ?? '',
      notes: project.notes ?? '',
    })
    setIsModalOpen(true)
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    try {
      if (editingProjectId) {
        await updateProject(editingProjectId, form)
      } else {
        await createProject(form)
      }
      setIsModalOpen(false)
      setForm(emptyForm)
      await loadProjects()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Projekt konnte nicht gespeichert werden')
    }
  }

  async function handleDelete(projectId: string) {
    const confirmed = window.confirm('Projekt wirklich löschen?')
    if (!confirmed) {
      return
    }

    try {
      await deleteProject(projectId)
      await loadProjects()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Projekt konnte nicht gelöscht werden')
    }
  }

  return (
    <section className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.24em] text-brand-700">Projekte</p>
          <h1 className="mt-2 text-3xl font-semibold text-slate-900">Projektübersicht</h1>
        </div>

        <button
          type="button"
          onClick={openCreateModal}
          className="inline-flex items-center justify-center gap-2 rounded-2xl bg-brand-900 px-4 py-3 text-sm font-semibold text-white shadow-soft transition hover:bg-brand-800"
        >
          <Plus size={18} />
          Neues Projekt
        </button>
      </div>

      {error && <div className="rounded-2xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}

      {loading ? (
        <div className="rounded-3xl border border-slate-200 bg-white p-8 text-center text-slate-600 shadow-soft">
          Projekte werden geladen…
        </div>
      ) : projects.length === 0 ? (
        <div className="rounded-3xl border border-dashed border-slate-300 bg-white p-8 text-center text-slate-600 shadow-soft">
          Keine Projekte vorhanden. Legen Sie das erste Projekt an.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {projects.map((project) => (
            <article key={project.id} className="group rounded-3xl border border-slate-200 bg-white p-4 shadow-soft transition hover:-translate-y-1 hover:shadow-[0_24px_48px_rgba(15,23,42,0.12)]">
              <div className="mb-4 flex items-start justify-between gap-3">
                <div>
                  <h2 className="text-xl font-semibold text-slate-900">{project.name}</h2>
                  <p className="mt-1 text-sm text-slate-500">{project.client_name}</p>
                </div>
                <span className="rounded-full bg-emerald-100 px-2.5 py-1 text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-700">
                  aktiv
                </span>
              </div>

              <div className="space-y-3 text-sm text-slate-700">
                <div className="flex items-center gap-2">
                  <MapPin size={16} className="text-slate-400" />
                  <span>{project.site_street}</span>
                </div>
                <div className="flex items-center gap-2">
                  <CalendarDays size={16} className="text-slate-400" />
                  <span>
                    {project.inspection_date ? new Date(project.inspection_date).toLocaleDateString('de-DE') : 'Noch offen'}
                  </span>
                </div>
              </div>

              <div className="mt-5 flex flex-wrap gap-2">
                <Link
                  to={`/projekte/${project.id}`}
                  className="inline-flex items-center gap-2 rounded-xl bg-brand-50 px-3 py-2 text-sm font-medium text-brand-900 transition hover:bg-brand-100"
                >
                  Details ansehen
                  <ArrowRight size={16} />
                </Link>
                <button
                  type="button"
                  onClick={() => openEditModal(project)}
                  className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-700 transition hover:border-slate-300 hover:bg-slate-50"
                >
                  <PencilLine size={14} />
                  Bearbeiten
                </button>
                <button
                  type="button"
                  onClick={() => handleDelete(project.id)}
                  className="inline-flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-3 py-2 text-sm font-medium text-red-700 transition hover:bg-red-100"
                >
                  <Trash2 size={14} />
                  Löschen
                </button>
              </div>
            </article>
          ))}
        </div>
      )}

      {isModalOpen && (
        <div className="fixed inset-0 z-20 flex items-end justify-center bg-slate-950/40 p-0 sm:items-center sm:p-4">
          <div className="max-h-[90vh] w-full max-w-2xl overflow-y-auto overscroll-contain rounded-t-[28px] bg-white p-4 shadow-[0_25px_60px_rgba(15,23,42,0.2)] sm:max-h-[85vh] sm:rounded-[28px] sm:p-6">
            <div className="mb-5 flex items-center justify-between gap-3">
              <h2 className="text-2xl font-semibold text-slate-900">
                {editingProjectId ? 'Projekt bearbeiten' : 'Neues Projekt'}
              </h2>
              <button type="button" onClick={() => setIsModalOpen(false)} className="text-sm font-medium text-slate-500">
                Schließen
              </button>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4 pb-[calc(5rem+env(safe-area-inset-bottom))]">
              <div className="grid gap-4 sm:grid-cols-2">
                <label className="block text-sm font-medium text-slate-700 sm:col-span-2">
                  Projektname
                  <input
                    value={form.name}
                    onChange={(event) => setForm((current) => ({ ...current, name: event.target.value }))}
                    className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-3 py-3 text-slate-900 outline-none transition focus:border-brand-500 focus:bg-white focus:ring-4 focus:ring-brand-100"
                    required
                  />
                </label>
                <label className="block text-sm font-medium text-slate-700">
                  Kunde
                  <input
                    value={form.client_name}
                    onChange={(event) => setForm((current) => ({ ...current, client_name: event.target.value }))}
                    className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-3 py-3 text-slate-900 outline-none transition focus:border-brand-500 focus:bg-white focus:ring-4 focus:ring-brand-100"
                    required
                  />
                </label>
                <label className="block text-sm font-medium text-slate-700">
                  Kontaktperson
                  <input
                    value={form.client_contact}
                    onChange={(event) => setForm((current) => ({ ...current, client_contact: event.target.value }))}
                    className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-3 py-3 text-slate-900 outline-none transition focus:border-brand-500 focus:bg-white focus:ring-4 focus:ring-brand-100"
                    required
                  />
                </label>
                <label className="block text-sm font-medium text-slate-700 sm:col-span-2">
                  Straße
                  <input
                    value={form.site_street}
                    onChange={(event) => setForm((current) => ({ ...current, site_street: event.target.value }))}
                    className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-3 py-3 text-slate-900 outline-none transition focus:border-brand-500 focus:bg-white focus:ring-4 focus:ring-brand-100"
                    required
                  />
                </label>
                <label className="block text-sm font-medium text-slate-700">
                  PLZ
                  <input
                    value={form.site_zip}
                    onChange={(event) => setForm((current) => ({ ...current, site_zip: event.target.value }))}
                    className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-3 py-3 text-slate-900 outline-none transition focus:border-brand-500 focus:bg-white focus:ring-4 focus:ring-brand-100"
                    required
                  />
                </label>
                <label className="block text-sm font-medium text-slate-700">
                  Stadt
                  <input
                    value={form.site_city}
                    onChange={(event) => setForm((current) => ({ ...current, site_city: event.target.value }))}
                    className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-3 py-3 text-slate-900 outline-none transition focus:border-brand-500 focus:bg-white focus:ring-4 focus:ring-brand-100"
                    required
                  />
                </label>
                <label className="block text-sm font-medium text-slate-700 sm:col-span-2">
                  Land
                  <input
                    value={form.site_country}
                    onChange={(event) => setForm((current) => ({ ...current, site_country: event.target.value }))}
                    className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-3 py-3 text-slate-900 outline-none transition focus:border-brand-500 focus:bg-white focus:ring-4 focus:ring-brand-100"
                    required
                  />
                </label>
                <label className="block text-sm font-medium text-slate-700">
                  Prüfdatum
                  <input
                    type="date"
                    value={form.inspection_date}
                    onChange={(event) => setForm((current) => ({ ...current, inspection_date: event.target.value }))}
                    className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-3 py-3 text-slate-900 outline-none transition focus:border-brand-500 focus:bg-white focus:ring-4 focus:ring-brand-100"
                  />
                </label>
                <label className="block text-sm font-medium text-slate-700 sm:col-span-2">
                  Notizen
                  <textarea
                    value={form.notes}
                    onChange={(event) => setForm((current) => ({ ...current, notes: event.target.value }))}
                    className="mt-2 min-h-24 w-full rounded-2xl border border-slate-200 bg-slate-50 px-3 py-3 text-slate-900 outline-none transition focus:border-brand-500 focus:bg-white focus:ring-4 focus:ring-brand-100"
                  />
                </label>
              </div>

              <div className="flex justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setIsModalOpen(false)}
                  className="rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm font-medium text-slate-700 transition hover:bg-slate-50"
                >
                  Abbrechen
                </button>
                <button
                  type="submit"
                  className="rounded-2xl bg-brand-900 px-4 py-3 text-sm font-medium text-white shadow-soft transition hover:bg-brand-800"
                >
                  {editingProjectId ? 'Speichern' : 'Projekt anlegen'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </section>
  )
}
