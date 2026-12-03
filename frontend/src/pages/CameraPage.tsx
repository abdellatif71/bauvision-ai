import { Camera as CameraIcon, CheckCircle2, ImageUp, MapPin, Mic, MicOff, Upload } from 'lucide-react'
import { type ChangeEvent, type FormEvent, useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  analyzeImage,
  confirmDefect,
  confirmVoiceDefect,
  getHealth,
  getInspection,
  startInspection,
  uploadInspectionImage,
  uploadVoiceNote,
  type AIAnalysisResult,
  type AIObservation,
  type VoiceExtractionData,
  type VoiceNoteRecord,
} from '../lib/api'

export function CameraPage() {
  const navigate = useNavigate()
  const [projectId, setProjectId] = useState<string | null>(null)
  const [inspectionId, setInspectionId] = useState<string | null>(null)
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<string | null>(null)
  const [uploadedImageId, setUploadedImageId] = useState<string | null>(null)
  const [roomName, setRoomName] = useState('Raum 1')
  const [description, setDescription] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [info, setInfo] = useState<string | null>(null)
  const [isSaving, setIsSaving] = useState(false)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [providerMode, setProviderMode] = useState('mock')
  const [isCameraOpen, setIsCameraOpen] = useState(false)
  const [analysis, setAnalysis] = useState<AIAnalysisResult | null>(null)
  const [processingObservation, setProcessingObservation] = useState<string | null>(null)
  const [voiceRecording, setVoiceRecording] = useState(false)
  const [voiceNote, setVoiceNote] = useState<VoiceNoteRecord | null>(null)
  const [voiceNoteForm, setVoiceNoteForm] = useState<VoiceExtractionData>({
    bauteil: 'Außenwand',
    raum_bereich: 'EG / Eingang',
    schadensart: 'Riss',
    beschreibung: 'Vertikaler Riss und sichtbare Beschädigung.',
    sichtbare_merkmale: ['vertikal', 'linienförmig'],
    geschätzte_abmessungen: '40 cm',
    dringlichkeit: 'mittel',
    weitere_untersuchungen: true,
  })
  const [isUploadingVoiceNote, setIsUploadingVoiceNote] = useState(false)
  const [isConfirmingVoiceNote, setIsConfirmingVoiceNote] = useState(false)
  const fileInputRef = useRef<HTMLInputElement | null>(null)
  const videoRef = useRef<HTMLVideoElement | null>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const audioStreamRef = useRef<MediaStream | null>(null)
  const audioChunksRef = useRef<Blob[]>([])

  useEffect(() => {
    const storedProjectId = sessionStorage.getItem('bauvision_active_project_id')
    if (!storedProjectId) {
      setError('Bitte zuerst ein Projekt öffnen.')
      return
    }

    const projectIdValue: string = storedProjectId
    setProjectId(projectIdValue)

    async function prepareInspection() {
      const existingInspectionId = sessionStorage.getItem('bauvision_active_inspection_id')

      if (existingInspectionId) {
        try {
          const existing = await getInspection(existingInspectionId)
          if (existing.project_id === projectIdValue) {
            setInspectionId(existing.id)
            return
          }
        } catch {
          sessionStorage.removeItem('bauvision_active_inspection_id')
        }
      }

      try {
        const inspection = await startInspection(projectIdValue)
        setInspectionId(inspection.id)
        sessionStorage.setItem('bauvision_active_inspection_id', inspection.id)
        setError(null)
      } catch (err: unknown) {
        setError(err instanceof Error ? err.message : 'Inspektion konnte nicht gestartet werden.')
      }
    }

    void prepareInspection()
  }, [])

  useEffect(() => {
    getHealth()
      .then((health) => setProviderMode(health.provider_mode))
      .catch(() => setProviderMode('unavailable'))
  }, [])

  useEffect(() => {
    return () => {
      stopCamera()
    }
  }, [])

  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    const nextFile = event.target.files?.[0] ?? null
    setFile(nextFile)

    if (!nextFile) {
      setPreview(null)
      return
    }

    setPreview(URL.createObjectURL(nextFile))
  }

  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop())
      streamRef.current = null
    }
    setIsCameraOpen(false)
  }

  const handleCameraClick = async () => {
    if (isCameraOpen) {
      const video = videoRef.current
      if (!video) {
        return
      }

      const canvas = document.createElement('canvas')
      canvas.width = video.videoWidth || 1280
      canvas.height = video.videoHeight || 720
      const context = canvas.getContext('2d')
      if (!context) {
        return
      }

      context.drawImage(video, 0, 0, canvas.width, canvas.height)
      canvas.toBlob((blob) => {
        if (!blob) {
          return
        }

        const captureFile = new File([blob], 'camera-capture.jpg', { type: 'image/jpeg' })
        setFile(captureFile)
        setPreview(URL.createObjectURL(captureFile))
        stopCamera()
      }, 'image/jpeg', 0.92)
      return
    }

    if (!navigator.mediaDevices?.getUserMedia) {
      fileInputRef.current?.click()
      return
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: 'environment' } },
        audio: false,
      })
      streamRef.current = stream
      setIsCameraOpen(true)

      await new Promise((resolve) => requestAnimationFrame(() => resolve(undefined)))

      if (videoRef.current) {
        videoRef.current.srcObject = stream
        videoRef.current.muted = true
        videoRef.current.playsInline = true
        videoRef.current.setAttribute('playsinline', 'true')
        await videoRef.current.play().catch(() => undefined)
      }
      setError(null)
    } catch {
      setError('Kamera konnte nicht geöffnet werden. Bitte ein Bild aus der Galerie wählen.')
      fileInputRef.current?.click()
    }
  }

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    if (!file || !inspectionId) {
      setError('Bitte zuerst ein Foto auswählen und eine Inspektion starten.')
      return
    }

    setIsSaving(true)
    setError(null)
    setInfo(null)
    setAnalysis(null)

    try {
      const uploaded = await uploadInspectionImage(inspectionId, file, roomName, description)
      setUploadedImageId(uploaded.id)
      setDescription('')
      setRoomName('Raum 1')
      setFile(null)
      const input = document.querySelector<HTMLInputElement>('input[type="file"]')
      if (input) {
        input.value = ''
      }
      setInfo('Bild hochgeladen. Jetzt kann die KI-Bewertung geprüft werden.')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Upload fehlgeschlagen.')
    } finally {
      setIsSaving(false)
    }
  }

  const handleAnalyze = async () => {
    if (!uploadedImageId) {
      setError('Bitte zuerst ein Bild hochladen.')
      return
    }

    setIsAnalyzing(true)
    setError(null)
    setInfo(null)

    try {
      const result = await analyzeImage(uploadedImageId)
      setAnalysis(result)
      setInfo(
        providerMode === 'groq'
          ? 'KI-Modus (Groq) – Analyse durch externe KI, Ergebnis weiterhin fachlich prüfen.'
          : 'KI-Modus (Mock) – Nur Beobachtungen, keine Zertifizierung',
      )
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Analyse fehlgeschlagen.')
    } finally {
      setIsAnalyzing(false)
    }
  }

  const handleObservationAction = async (observation: AIObservation, accepted: boolean, index: number) => {
    if (!uploadedImageId) {
      setError('Keine Bild-ID für die Bestätigung vorhanden.')
      return
    }

    setProcessingObservation(`${observation.category}-${index}`)
    setError(null)

    try {
      if (!accepted) {
        setAnalysis((previous) => {
          if (!previous) {
            return previous
          }
          return {
            ...previous,
            observations: previous.observations.filter((_, currentIndex) => currentIndex !== index),
          }
        })
        setInfo(`Beobachtung „${observation.category}“ verworfen.`)
        return
      }

      const defect = await confirmDefect(uploadedImageId, observation)
      setInfo(`Mangel bestätigt: ${defect.category}`)
      setAnalysis((previous) => {
        if (!previous) {
          return previous
        }
        return {
          ...previous,
          observations: previous.observations.filter((_, currentIndex) => currentIndex !== index),
        }
      })
      navigate('/maengel')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Bestätigung fehlgeschlagen.')
    } finally {
      setProcessingObservation(null)
    }
  }

  const updateVoiceField = <K extends keyof VoiceExtractionData>(field: K, value: VoiceExtractionData[K]) => {
    setVoiceNoteForm((previous) => ({
      ...previous,
      [field]: value,
    }))
  }

  const handleVoiceRecording = async () => {
    if (!uploadedImageId) {
      setError('Bitte zuerst ein Bild hochladen, damit die Sprachnotiz zur richtigen Aufnahme gehört.')
      return
    }

    if (!('MediaRecorder' in window)) {
      setError('Dieser Browser unterstützt die Sprachaufnahme nicht. Bitte einen modernen Browser verwenden.')
      return
    }

    if (voiceRecording) {
      mediaRecorderRef.current?.stop()
      setVoiceRecording(false)
      return
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      audioStreamRef.current = stream
      const recorder = new MediaRecorder(stream)
      mediaRecorderRef.current = recorder
      audioChunksRef.current = []

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data)
        }
      }

      recorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: recorder.mimeType || 'audio/webm' })
        const extension = audioBlob.type.includes('wav') ? 'wav' : 'webm'
        const file = new File([audioBlob], `voice-note-${Date.now()}.${extension}`, { type: audioBlob.type || 'audio/webm' })

        try {
          setIsUploadingVoiceNote(true)
          const note = await uploadVoiceNote(uploadedImageId, file)
          setVoiceNote(note)
          setVoiceNoteForm({
            bauteil: note.extraction_json?.bauteil ?? 'Außenwand',
            raum_bereich: note.extraction_json?.raum_bereich ?? roomName,
            schadensart: note.extraction_json?.schadensart ?? 'Riss',
            beschreibung: note.extraction_json?.beschreibung ?? note.transcript,
            sichtbare_merkmale: note.extraction_json?.sichtbare_merkmale ?? ['sichtbar'],
            geschätzte_abmessungen: note.extraction_json?.geschätzte_abmessungen ?? 'ca. 40 cm',
            dringlichkeit: note.extraction_json?.dringlichkeit ?? 'mittel',
            weitere_untersuchungen: note.extraction_json?.weitere_untersuchungen ?? true,
          })
          setInfo('Sprachnotiz verarbeitet. Bitte die KI-Vorschläge prüfen und anschließend bestätigen.')
        } catch (err: unknown) {
          setError(err instanceof Error ? err.message : 'Sprachnotiz konnte nicht verarbeitet werden.')
        } finally {
          setIsUploadingVoiceNote(false)
          audioStreamRef.current?.getTracks().forEach((track) => track.stop())
          audioStreamRef.current = null
        }
      }

      recorder.start()
      setVoiceRecording(true)
      setError(null)
    } catch {
      setError('Mikrofon konnte nicht aktiviert werden. Bitte Zugriff erlauben.')
    }
  }

  const handleVoiceConfirmation = async () => {
    if (!voiceNote) {
      setError('Bitte zuerst eine Sprachnotiz aufnehmen.')
      return
    }

    setIsConfirmingVoiceNote(true)
    setError(null)

    try {
      const defect = await confirmVoiceDefect(voiceNote.id, voiceNoteForm)
      setInfo(`Mangel aus Sprachnotiz bestätigt: ${defect.category}`)
      setVoiceNote(null)
      navigate('/maengel')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Bestätigung des Sprach-Mangels fehlgeschlagen.')
    } finally {
      setIsConfirmingVoiceNote(false)
    }
  }

  return (
    <section className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.24em] text-brand-700">Inspektion</p>
          <h1 className="mt-2 text-3xl font-semibold text-slate-900">Neues Bild aufnehmen</h1>
        </div>
        <button
          type="button"
          onClick={() => {
            if (projectId) {
              navigate(`/projekte/${projectId}`)
            }
          }}
          className="rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm font-medium text-slate-700 shadow-soft transition hover:bg-slate-50"
        >
          Zurück zum Projekt
        </button>
      </div>

      {error ? <p className="rounded-2xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</p> : null}
      {info ? <p className="rounded-2xl border border-amber-200 bg-amber-50 p-3 text-sm text-amber-800">{info}</p> : null}

      <form onSubmit={handleSubmit} className="space-y-5 rounded-[30px] border border-slate-200 bg-white p-4 shadow-soft sm:p-5">
        <div className="rounded-[28px] border border-dashed border-brand-300 bg-brand-50 p-4 sm:p-5">
          {isCameraOpen ? (
            <div className="space-y-4">
              <div className="overflow-hidden rounded-[24px] border border-slate-200 bg-slate-900">
                <video ref={videoRef} autoPlay muted playsInline className="h-72 w-full object-cover" />
              </div>
              <div className="flex gap-3">
                <button
                  type="button"
                  onClick={handleCameraClick}
                  className="flex-1 rounded-2xl bg-brand-900 px-4 py-3 text-sm font-semibold text-white"
                >
                  Foto aufnehmen
                </button>
                <button
                  type="button"
                  onClick={() => fileInputRef.current?.click()}
                  className="rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm font-medium text-slate-700"
                >
                  Galerie
                </button>
              </div>
            </div>
          ) : (
            <>
              <button
                type="button"
                onClick={handleCameraClick}
                className="block w-full text-center"
                aria-label="Foto aufnehmen"
              >
                <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-brand-900 text-white shadow-soft">
                  <CameraIcon size={32} />
                </div>
                <span className="mt-4 block text-sm font-semibold uppercase tracking-[0.2em] text-brand-700">Foto aufnehmen</span>
              </button>
              <div className="mt-3 text-center text-xs text-slate-500">
                Kamera oder Galerie – je nach Gerät und Browser
              </div>
            </>
          )}
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            onChange={handleFileChange}
            className="sr-only"
          />
        </div>

        {preview ? (
          <div className="overflow-hidden rounded-[28px] border border-slate-200 bg-slate-50 shadow-soft">
            <img src={preview} alt="Foto-Vorschau" className="h-64 w-full object-cover sm:h-80" />
          </div>
        ) : null}

        <div className="grid gap-4 md:grid-cols-2">
          <div>
            <label htmlFor="roomName" className="mb-2 block text-sm font-medium text-slate-700">
              Raum / Bereich
            </label>
            <div className="relative">
              <MapPin className="pointer-events-none absolute left-3 top-3.5 text-slate-400" size={16} />
              <input
                id="roomName"
                value={roomName}
                onChange={(event) => setRoomName(event.target.value)}
                className="w-full rounded-2xl border border-slate-200 bg-slate-50 pl-10 pr-3 py-3 text-slate-900 outline-none transition focus:border-brand-500 focus:bg-white focus:ring-4 focus:ring-brand-100"
                placeholder="z. B. EG / Eingang"
              />
            </div>
          </div>

          <div>
            <label htmlFor="description" className="mb-2 block text-sm font-medium text-slate-700">
              Beschreibung
            </label>
            <div className="relative">
              <ImageUp className="pointer-events-none absolute left-3 top-3.5 text-slate-400" size={16} />
              <input
                id="description"
                value={description}
                onChange={(event) => setDescription(event.target.value)}
                className="w-full rounded-2xl border border-slate-200 bg-slate-50 pl-10 pr-3 py-3 text-slate-900 outline-none transition focus:border-brand-500 focus:bg-white focus:ring-4 focus:ring-brand-100"
                placeholder="z. B. Riss an der Wand"
              />
            </div>
          </div>
        </div>

        <button
          type="submit"
          disabled={!file || !inspectionId || isSaving}
          className="inline-flex w-full items-center justify-center gap-2 rounded-2xl bg-brand-900 px-4 py-3.5 text-base font-semibold text-white shadow-soft transition hover:bg-brand-800 disabled:cursor-not-allowed disabled:bg-brand-300"
        >
          <Upload size={18} />
          {isSaving ? 'Wird gespeichert…' : 'Bild hochladen'}
        </button>

        {uploadedImageId ? (
          <>
            <div className="rounded-[28px] border border-slate-200 bg-slate-50 p-4">
              <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-[0.22em] text-brand-700">Sprachnotiz</p>
                  <h2 className="mt-1 text-xl font-semibold text-slate-900">Audio aufnehmen</h2>
                </div>
                <button
                  type="button"
                  onClick={handleVoiceRecording}
                  disabled={isUploadingVoiceNote}
                  className="inline-flex items-center justify-center gap-2 rounded-2xl bg-slate-900 px-4 py-3 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:bg-slate-400"
                >
                  {voiceRecording ? <MicOff size={18} /> : <Mic size={18} />}
                  {voiceRecording ? 'Aufnahme stoppen' : isUploadingVoiceNote ? 'Wird verarbeitet…' : 'Sprachnotiz aufnehmen'}
                </button>
              </div>

              {voiceNote ? (
                <div className="space-y-4">
                  <div>
                    <label className="mb-2 block text-sm font-medium text-slate-700">Transkript</label>
                    <textarea
                      value={voiceNote.transcript}
                      onChange={(event) => setVoiceNote((previous) => (previous ? { ...previous, transcript: event.target.value } : previous))}
                      className="min-h-[120px] w-full rounded-2xl border border-slate-200 bg-white px-3 py-3 text-sm text-slate-700 outline-none transition focus:border-brand-500 focus:ring-4 focus:ring-brand-100"
                    />
                  </div>

                  <div className="rounded-2xl border border-amber-200 bg-amber-50 p-4">
                    <p className="text-xs font-semibold uppercase tracking-[0.18em] text-amber-800">
                      KI-Vorschlag ({providerMode === 'groq' ? 'Groq' : 'Mock'}) – Bitte prüfen und korrigieren
                    </p>
                    <div className="mt-4 grid gap-4 md:grid-cols-2">
                      <label className="space-y-2 text-sm text-slate-700">
                        <span>Bauteil</span>
                        <input
                          value={voiceNoteForm.bauteil}
                          onChange={(event) => updateVoiceField('bauteil', event.target.value)}
                          className="w-full rounded-2xl border border-slate-200 bg-white px-3 py-2.5 text-slate-900 outline-none transition focus:border-brand-500 focus:ring-4 focus:ring-brand-100"
                        />
                      </label>

                      <label className="space-y-2 text-sm text-slate-700">
                        <span>Raum / Bereich</span>
                        <input
                          value={voiceNoteForm.raum_bereich}
                          onChange={(event) => updateVoiceField('raum_bereich', event.target.value)}
                          className="w-full rounded-2xl border border-slate-200 bg-white px-3 py-2.5 text-slate-900 outline-none transition focus:border-brand-500 focus:ring-4 focus:ring-brand-100"
                        />
                      </label>

                      <label className="space-y-2 text-sm text-slate-700">
                        <span>Schadensart</span>
                        <input
                          value={voiceNoteForm.schadensart}
                          onChange={(event) => updateVoiceField('schadensart', event.target.value)}
                          className="w-full rounded-2xl border border-slate-200 bg-white px-3 py-2.5 text-slate-900 outline-none transition focus:border-brand-500 focus:ring-4 focus:ring-brand-100"
                        />
                      </label>

                      <label className="space-y-2 text-sm text-slate-700">
                        <span>Dringlichkeit</span>
                        <select
                          value={voiceNoteForm.dringlichkeit}
                          onChange={(event) => updateVoiceField('dringlichkeit', event.target.value as VoiceExtractionData['dringlichkeit'])}
                          className="w-full rounded-2xl border border-slate-200 bg-white px-3 py-2.5 text-slate-900 outline-none transition focus:border-brand-500 focus:ring-4 focus:ring-brand-100"
                        >
                          <option value="niedrig">Niedrig</option>
                          <option value="mittel">Mittel</option>
                          <option value="hoch">Hoch</option>
                          <option value="dringend">Dringend</option>
                        </select>
                      </label>

                      <label className="space-y-2 text-sm text-slate-700 md:col-span-2">
                        <span>Beschreibung</span>
                        <textarea
                          value={voiceNoteForm.beschreibung}
                          onChange={(event) => updateVoiceField('beschreibung', event.target.value)}
                          className="min-h-[100px] w-full rounded-2xl border border-slate-200 bg-white px-3 py-3 text-slate-900 outline-none transition focus:border-brand-500 focus:ring-4 focus:ring-brand-100"
                        />
                      </label>

                      <label className="space-y-2 text-sm text-slate-700">
                        <span>Abmessungen</span>
                        <input
                          value={voiceNoteForm.geschätzte_abmessungen}
                          onChange={(event) => updateVoiceField('geschätzte_abmessungen', event.target.value)}
                          className="w-full rounded-2xl border border-slate-200 bg-white px-3 py-2.5 text-slate-900 outline-none transition focus:border-brand-500 focus:ring-4 focus:ring-brand-100"
                        />
                      </label>

                      <label className="space-y-2 text-sm text-slate-700">
                        <span>Sichtbare Merkmale</span>
                        <input
                          value={voiceNoteForm.sichtbare_merkmale.join(', ')}
                          onChange={(event) =>
                            updateVoiceField(
                              'sichtbare_merkmale',
                              event.target.value
                                .split(',')
                                .map((item) => item.trim())
                                .filter(Boolean),
                            )
                          }
                          className="w-full rounded-2xl border border-slate-200 bg-white px-3 py-2.5 text-slate-900 outline-none transition focus:border-brand-500 focus:ring-4 focus:ring-brand-100"
                        />
                      </label>

                      <label className="flex items-center gap-3 text-sm text-slate-700 md:col-span-2">
                        <input
                          type="checkbox"
                          checked={voiceNoteForm.weitere_untersuchungen}
                          onChange={(event) => updateVoiceField('weitere_untersuchungen', event.target.checked)}
                          className="h-4 w-4 rounded border-slate-300 text-brand-700 focus:ring-brand-500"
                        />
                        Weitere Untersuchungen erforderlich
                      </label>
                    </div>
                  </div>

                  <button
                    type="button"
                    onClick={handleVoiceConfirmation}
                    disabled={isConfirmingVoiceNote}
                    className="inline-flex w-full items-center justify-center gap-2 rounded-2xl bg-emerald-600 px-4 py-3 text-base font-semibold text-white transition hover:bg-emerald-500 disabled:cursor-not-allowed disabled:bg-emerald-300"
                  >
                    {isConfirmingVoiceNote ? 'Wird bestätigt…' : 'Als Mangel bestätigen'}
                  </button>
                </div>
              ) : (
                <p className="text-sm text-slate-500">Noch keine Sprachnotiz für dieses Bild. Bitte Aufnahme starten.</p>
              )}
            </div>

            <button
              type="button"
              onClick={handleAnalyze}
              disabled={isAnalyzing}
              className="inline-flex w-full items-center justify-center gap-2 rounded-2xl border border-brand-200 bg-brand-50 px-4 py-3.5 text-base font-semibold text-brand-900 shadow-soft transition hover:bg-brand-100 disabled:cursor-not-allowed disabled:bg-brand-100 disabled:text-brand-700"
            >
              <ImageUp size={18} />
              {isAnalyzing ? 'Analyse läuft…' : 'Bild analysieren (KI)'}
            </button>
          </>
        ) : null}
      </form>

      {analysis ? (
        <div className="rounded-[30px] border border-slate-200 bg-white p-4 shadow-soft sm:p-5">
          <div className="mb-4 flex items-start justify-between gap-3">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.2em] text-brand-700">KI-Ergebnis</p>
              <h2 className="mt-2 text-2xl font-semibold text-slate-900">Bildanalyse</h2>
            </div>
            <div className="rounded-full border border-amber-200 bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-800">
              KI-Modus ({providerMode === 'groq' ? 'Groq' : providerMode === 'mock' ? 'Mock' : 'nicht verfügbar'}) –{' '}
              {providerMode === 'groq' ? 'Fachlich prüfen' : 'keine Zertifizierung'}
            </div>
          </div>

          {analysis.image_quality_note ? (
            <p className="mb-4 rounded-2xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm text-slate-700">
              {analysis.image_quality_note}
            </p>
          ) : null}

          <div className="space-y-4">
            {analysis.observations.length === 0 ? (
              <p className="text-sm text-slate-500">Keine KI-Beobachtungen übrig. Die Analyse wurde verworfen.</p>
            ) : null}

            {analysis.observations.map((observation, index) => {
              const confidencePercent = Math.round((observation.confidence ?? 0) * 100)
              return (
                <div key={`${observation.category}-${index}`} className="rounded-[26px] border border-slate-200 bg-slate-50 p-4">
                  <div className="mb-2 flex items-center justify-between gap-3">
                    <div>
                      <p className="text-xs font-semibold uppercase tracking-[0.18em] text-slate-500">Kategorie</p>
                      <h3 className="mt-1 text-lg font-semibold text-slate-900">{observation.category}</h3>
                    </div>
                    <span className="rounded-full bg-brand-50 px-2.5 py-1 text-xs font-semibold text-brand-900">
                      {confidencePercent}% Konfidenz
                    </span>
                  </div>

                  <p className="text-sm text-slate-700">{observation.description}</p>

                  <div className="mt-3 h-2.5 w-full overflow-hidden rounded-full bg-slate-200">
                    <div
                      className="h-full rounded-full bg-gradient-to-r from-brand-500 to-brand-700"
                      style={{ width: `${confidencePercent}%` }}
                    />
                  </div>

                  {observation.visible_features.length ? (
                    <ul className="mt-3 flex flex-wrap gap-2">
                      {observation.visible_features.map((feature) => (
                        <li key={feature} className="rounded-full bg-white px-2.5 py-1 text-xs text-slate-600 ring-1 ring-slate-200">
                          {feature}
                        </li>
                      ))}
                    </ul>
                  ) : null}

                  {observation.uncertainty_note ? (
                    <p className="mt-3 rounded-xl border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-amber-800">
                      Unsicherheit: {observation.uncertainty_note}
                    </p>
                  ) : null}

                  <div className="mt-4 flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={() => handleObservationAction(observation, true, index)}
                      disabled={processingObservation === `${observation.category}-${index}`}
                      className="inline-flex items-center gap-2 rounded-2xl bg-emerald-600 px-3 py-2 text-sm font-semibold text-white transition hover:bg-emerald-500 disabled:cursor-not-allowed disabled:bg-emerald-300"
                    >
                      <CheckCircle2 size={16} />
                      {processingObservation === `${observation.category}-${index}` ? 'Wird bestätigt…' : 'Als Mangel bestätigen'}
                    </button>
                    <button
                      type="button"
                      onClick={() => handleObservationAction(observation, false, index)}
                      disabled={processingObservation === `${observation.category}-${index}`}
                      className="rounded-2xl border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-100 disabled:cursor-not-allowed disabled:text-slate-400"
                    >
                      Verwerfen
                    </button>
                  </div>
                </div>
              )
            })}
          </div>

          {analysis.disclaimer ? (
            <p className="mt-4 text-xs text-slate-500">{analysis.disclaimer}</p>
          ) : null}
        </div>
      ) : null}
    </section>
  )
}
