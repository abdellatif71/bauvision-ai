import { ArrowLeft, Camera, ImageIcon, MapPin, Plus, Trash2 } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { deleteImage, fetchImagePreview, getProject, getProjectImages, startInspection, type ImageRecord, type Project } from '../lib/api'

export function ProjectDetailPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [project, setProject] = useState<Project | null>(null)
  const [images, setImages] = useState<ImageRecord[]>([])
  const [imagePreviews, setImagePreviews] = useState<Record<string, string>>({})
  const [selectedImage, setSelectedImage] = useState<ImageRecord | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!id) {
      setError('Projekt-ID fehlt')
      setLoading(false)
      return
    }

    Promise.all([getProject(id), getProjectImages(id)])
      .then(([projectData, imageData]) => {
        setProject(projectData)
        setImages(imageData)
        setError(null)
      })
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : 'Projekt konnte nicht geladen werden')
      })
      .finally(() => setLoading(false))
  }, [id])

  useEffect(() => {
    if (!images.length) {
      setImagePreviews({})
      return
    }

    let isMounted = true

    Promise.all(
      images.map(async (image) => {
        try {
          const previewUrl = await fetchImagePreview(image.id)
          return [image.id, previewUrl] as const
        } catch {
          return [image.id, ''] as const
        }
      }),
    )
      .then((entries) => {
        if (!isMounted) {
          return
        }
        setImagePreviews(Object.fromEntries(entries.filter(([, url]) => url)))
      })
      .catch(() => undefined)

    return () => {
      isMounted = false
    }
  }, [images])

  const handleStartInspection = async () => {
    if (!project) {
      return
    }

    try {
      const inspection = await startInspection(project.id)
      sessionStorage.setItem('bauvision_active_project_id', project.id)
      sessionStorage.setItem('bauvision_active_inspection_id', inspection.id)
      navigate('/kamera')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Inspektion konnte nicht gestartet werden')
    }
  }

  const handleDeleteImage = async (imageId: string) => {
    if (!window.confirm('Bild wirklich löschen?')) {
      return
    }

    try {
      await deleteImage(imageId)
      setImages((currentImages) => currentImages.filter((image) => image.id !== imageId))
      setImagePreviews((currentPreviews) => {
        const { [imageId]: _removed, ...rest } = currentPreviews
        return rest
      })
      setSelectedImage((currentImage) => (currentImage && currentImage.id === imageId ? null : currentImage))
      setError(null)
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : 'Bild konnte nicht gelöscht werden')
    }
  }

  if (loading) {
    return <p className="text-slate-600">Projekt wird geladen…</p>
  }

  if (error || !project) {
    return (
      <div className="space-y-4">
        <p className="text-red-700">{error ?? 'Projekt nicht gefunden'}</p>
        <Link to="/projekte" className="inline-flex items-center gap-2 text-sm font-medium text-brand-700">
          <ArrowLeft size={16} />
          Zur Projektliste
        </Link>
      </div>
    )
  }

  return (
    <section className="space-y-6">
      <div className="rounded-[30px] border border-slate-200 bg-white p-5 shadow-soft sm:p-6">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.26em] text-brand-700">Projekt</p>
            <h1 className="mt-2 text-3xl font-semibold text-slate-900">{project.name}</h1>
            <div className="mt-3 flex items-center gap-2 text-sm text-slate-500">
              <MapPin size={16} />
              {project.site_street}, {project.site_zip} {project.site_city}
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={handleStartInspection}
              className="inline-flex items-center gap-2 rounded-2xl bg-brand-900 px-4 py-3 text-sm font-semibold text-white shadow-soft transition hover:bg-brand-800"
            >
              <Plus size={16} />
              Neue Inspektion starten
            </button>
            <Link
              to="/projekte"
              className="inline-flex items-center justify-center rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm font-medium text-slate-700 transition hover:bg-slate-100"
            >
              Zurück zur Liste
            </Link>
          </div>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <div className="rounded-[28px] border border-slate-200 bg-white p-5 shadow-soft">
          <h2 className="mb-4 text-lg font-semibold text-slate-900">Stammdaten</h2>
          <dl className="space-y-3 text-sm text-slate-700">
            <div>
              <dt className="text-slate-500">Kunde</dt>
              <dd className="font-medium text-slate-900">{project.client_name}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Kontakt</dt>
              <dd className="font-medium text-slate-900">{project.client_contact}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Adresse</dt>
              <dd className="font-medium text-slate-900">
                {project.site_street}, {project.site_zip} {project.site_city}
              </dd>
            </div>
            <div>
              <dt className="text-slate-500">Land</dt>
              <dd className="font-medium text-slate-900">{project.site_country}</dd>
            </div>
          </dl>
        </div>

        <div className="rounded-[28px] border border-slate-200 bg-white p-5 shadow-soft">
          <h2 className="mb-4 text-lg font-semibold text-slate-900">Inspektionsdaten</h2>
          <dl className="space-y-3 text-sm text-slate-700">
            <div>
              <dt className="text-slate-500">Prüfdatum</dt>
              <dd className="font-medium text-slate-900">
                {project.inspection_date ? new Date(project.inspection_date).toLocaleDateString('de-DE') : 'Noch offen'}
              </dd>
            </div>
            <div>
              <dt className="text-slate-500">Notizen</dt>
              <dd className="font-medium text-slate-900">{project.notes || 'Keine Notizen'}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Erstellt</dt>
              <dd className="font-medium text-slate-900">
                {new Date(project.created_at).toLocaleString('de-DE')}
              </dd>
            </div>
          </dl>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <div className="rounded-[28px] border border-dashed border-slate-300 bg-slate-50 p-4 text-center shadow-soft">
          <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-2xl bg-brand-50 text-brand-900">
            <ImageIcon size={20} />
          </div>
          <p className="mt-3 text-sm text-slate-500">Bilder</p>
          <p className="mt-2 text-3xl font-semibold text-slate-900">{images.length}</p>
        </div>
        <div className="rounded-[28px] border border-dashed border-slate-300 bg-slate-50 p-4 text-center shadow-soft">
          <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-2xl bg-amber-50 text-amber-700">
            <MapPin size={20} />
          </div>
          <p className="mt-3 text-sm text-slate-500">Räume</p>
          <p className="mt-2 text-3xl font-semibold text-slate-900">0</p>
        </div>
        <div className="rounded-[28px] border border-dashed border-slate-300 bg-slate-50 p-4 text-center shadow-soft">
          <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-2xl bg-emerald-50 text-emerald-700">
            <Camera size={20} />
          </div>
          <p className="mt-3 text-sm text-slate-500">Inspektionen</p>
          <p className="mt-2 text-3xl font-semibold text-slate-900">0</p>
        </div>
      </div>

      <div className="rounded-[30px] border border-slate-200 bg-white p-4 shadow-soft sm:p-5">
        <div className="mb-4 flex items-center justify-between gap-3">
          <h2 className="text-xl font-semibold text-slate-900">Bildergalerie</h2>
          <button
            type="button"
            onClick={() => {
              sessionStorage.setItem('bauvision_active_project_id', project.id)
              navigate('/kamera')
            }}
            className="inline-flex items-center gap-2 rounded-2xl bg-slate-900 px-3 py-2 text-sm font-medium text-white transition hover:bg-slate-800"
          >
            <Plus size={16} />
            Bild hochladen
          </button>
        </div>

        {images.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-slate-300 bg-slate-50 p-8 text-center text-sm text-slate-500">
            Noch keine Bilder für dieses Projekt.
          </div>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {images.map((image) => (
              <button
                key={image.id}
                type="button"
                onClick={() => setSelectedImage(image)}
                className="group overflow-hidden rounded-[24px] border border-slate-200 bg-slate-50 text-left shadow-soft transition hover:-translate-y-1 hover:border-brand-200"
              >
                {imagePreviews[image.id] ? (
                  <img src={imagePreviews[image.id]} alt={image.original_filename} className="h-40 w-full object-cover transition duration-300 group-hover:scale-105" />
                ) : (
                  <div className="flex h-40 items-center justify-center text-sm text-slate-500">Bild lädt…</div>
                )}

                <div className="space-y-1 p-3">
                  <p className="font-medium text-slate-900">{image.room_name ?? 'Raum nicht zugewiesen'}</p>
                  <p className="text-xs text-slate-500">{image.original_filename}</p>
                </div>
              </button>
            ))}
          </div>
        )}
      </div>

      {selectedImage ? (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4">
          <div className="w-full max-w-2xl rounded-[30px] bg-white p-4 shadow-[0_30px_80px_rgba(15,23,42,0.25)] sm:p-5">
            <div className="mb-4 flex items-center justify-between">
              <h3 className="text-xl font-semibold text-slate-900">Bilddetails</h3>
              <button type="button" onClick={() => setSelectedImage(null)} className="text-sm text-slate-500">
                Schließen
              </button>
            </div>

            {imagePreviews[selectedImage.id] ? (
              <img src={imagePreviews[selectedImage.id]} alt={selectedImage.original_filename} className="h-72 w-full rounded-2xl object-cover" />
            ) : null}

            <dl className="mt-4 space-y-3 text-sm text-slate-700">
              <div>
                <dt className="text-slate-500">Raum</dt>
                <dd className="font-medium text-slate-900">{selectedImage.room_name ?? 'Nicht zugewiesen'}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Beschreibung</dt>
                <dd className="font-medium text-slate-900">{selectedImage.description ?? 'Keine Beschreibung'}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Datei</dt>
                <dd className="font-medium text-slate-900">{selectedImage.original_filename}</dd>
              </div>
            </dl>

            <div className="mt-5 flex justify-end">
              <button
                type="button"
                onClick={() => void handleDeleteImage(selectedImage.id)}
                className="inline-flex items-center gap-2 rounded-2xl border border-red-200 bg-red-50 px-3 py-2 text-sm font-medium text-red-700 transition hover:bg-red-100"
              >
                <Trash2 size={16} />
                Bild löschen
              </button>
            </div>
          </div>
        </div>
      ) : null}
    </section>
  )
}
