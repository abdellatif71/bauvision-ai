export type HealthStatus = {
  status: string
  version: string
  provider_mode: string
}

export type User = {
  id: string
  email: string
  full_name: string
  role: string
  created_at: string
}

export type Project = {
  id: string
  name: string
  client_name: string
  client_contact: string
  site_street: string
  site_zip: string
  site_city: string
  site_country: string
  inspection_date: string | null
  notes: string | null
  created_by: string
  created_at: string
  updated_at: string
}

export type ProjectFormData = {
  name: string
  client_name: string
  client_contact: string
  site_street: string
  site_zip: string
  site_city: string
  site_country: string
  inspection_date: string
  notes: string
}

export type ImageRecord = {
  id: string
  inspection_id: string
  room_id: string | null
  room_name: string | null
  description: string | null
  file_path: string
  original_filename: string
  mime_type: string
  size_bytes: number
  captured_at: string | null
  created_at: string
  ai_analysis_status: string
}

export type Inspection = {
  id: string
  project_id: string
  inspector_id: string
  started_at: string | null
  completed_at: string | null
  status: string
  notes: string | null
  images: ImageRecord[]
}

export type AIObservation = {
  category: string
  description: string
  visible_features: string[]
  confidence: number
  uncertainty_note: string | null
  requires_physical_inspection: boolean
}

export type AIAnalysisResult = {
  observations: AIObservation[]
  image_quality_note?: string | null
  disclaimer?: string | null
}

export type DefectRecord = {
  id: string
  project_id: string
  building_id: string | null
  room_id: string | null
  image_id: string | null
  category: string
  title: string
  description: string
  visible_features: string[]
  priority_suggestion: string | null
  further_investigation_required: boolean
  status: string
  ai_generated: boolean
  ai_confidence: number | null
  ai_uncertainty_note: string | null
  inspector_confirmed: boolean
  confirmed_at: string | null
  confirmed_by: string | null
  created_at: string
  updated_at: string
}

export type VoiceExtractionData = {
  bauteil: string
  raum_bereich: string
  schadensart: string
  beschreibung: string
  sichtbare_merkmale: string[]
  geschätzte_abmessungen: string
  dringlichkeit: 'niedrig' | 'mittel' | 'hoch' | 'dringend' | 'urgent'
  weitere_untersuchungen: boolean
}

export type VoiceNoteRecord = {
  id: string
  image_id: string | null
  inspection_id: string
  audio_path: string
  duration_seconds: number
  transcript: string
  transcript_status: string
  extraction_json: VoiceExtractionData | null
  created_at: string | null
}

export type ReportRecord = {
  id: string
  project_id: string
  inspection_id: string | null
  title: string
  status: string
  pdf_path: string | null
  generated_at: string | null
  created_at: string
  updated_at: string
}

const baseURL =
  import.meta.env.VITE_API_BASE_URL ??
  (['localhost', '127.0.0.1'].includes(window.location.hostname)
    ? 'http://localhost:8000'
    : '')
const AUTH_TOKEN_KEY = 'bauvision_access_token'

export function getAuthToken(): string | null {
  return localStorage.getItem(AUTH_TOKEN_KEY)
}

export function setAuthToken(token: string | null) {
  if (!token) {
    localStorage.removeItem(AUTH_TOKEN_KEY)
    return
  }
  localStorage.setItem(AUTH_TOKEN_KEY, token)
}

export function isAuthenticated(): boolean {
  return Boolean(getAuthToken())
}

export function clearSessionData(): void {
  localStorage.clear()
  sessionStorage.clear()
}

async function apiRequest<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers ?? {})
  const token = getAuthToken()

  if (token) {
    headers.set('Authorization', `Bearer ${token}`)
  }

  if (!(init.body instanceof FormData) && !headers.has('Content-Type') && init.body !== undefined) {
    headers.set('Content-Type', 'application/json')
  }

  const response = await fetch(`${baseURL}${path}`, {
    ...init,
    headers,
    cache: 'no-store',
  })

  if (response.status === 401) {
    setAuthToken(null)
    if (window.location.pathname !== '/login') {
      window.location.assign('/login')
    }
  }

  if (!response.ok) {
    let message = `Request fehlgeschlagen (${response.status})`
    try {
      const body = (await response.json()) as { detail?: string | string[] }
      message = Array.isArray(body.detail) ? body.detail.join(', ') : body.detail ?? message
    } catch {
      message = await response.text().catch(() => message)
    }
    throw new Error(message)
  }

  if (response.status === 204) {
    return undefined as T
  }

  return (await response.json()) as T
}

export async function getHealth(): Promise<HealthStatus> {
  return apiRequest<HealthStatus>('/api/v1/health')
}

export async function login(email: string, password: string): Promise<{ access_token: string; token_type: string }> {
  return apiRequest<{ access_token: string; token_type: string }>('/api/v1/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  })
}

export async function getCurrentUser(): Promise<User> {
  return apiRequest<User>('/api/v1/auth/me')
}

export async function getProjects(): Promise<Project[]> {
  return apiRequest<Project[]>('/api/v1/projects')
}

export async function getProject(projectId: string): Promise<Project> {
  return apiRequest<Project>(`/api/v1/projects/${projectId}`)
}

export async function createProject(project: ProjectFormData): Promise<Project> {
  return apiRequest<Project>('/api/v1/projects', {
    method: 'POST',
    body: JSON.stringify(project),
  })
}

export async function updateProject(projectId: string, project: Partial<ProjectFormData>): Promise<Project> {
  return apiRequest<Project>(`/api/v1/projects/${projectId}`, {
    method: 'PATCH',
    body: JSON.stringify(project),
  })
}

export async function deleteProject(projectId: string): Promise<{ message: string }> {
  return apiRequest<{ message: string }>(`/api/v1/projects/${projectId}`, {
    method: 'DELETE',
  })
}

export async function startInspection(projectId: string): Promise<Inspection> {
  return apiRequest<Inspection>(`/api/v1/projects/${projectId}/inspections`, {
    method: 'POST',
  })
}

export async function getInspection(inspectionId: string): Promise<Inspection> {
  return apiRequest<Inspection>(`/api/v1/inspections/${inspectionId}`)
}

export async function getProjectImages(projectId: string): Promise<ImageRecord[]> {
  return apiRequest<ImageRecord[]>(`/api/v1/projects/${projectId}/images`)
}

export async function deleteImage(imageId: string): Promise<{ message: string }> {
  return apiRequest<{ message: string }>(`/api/v1/images/${imageId}`, {
    method: 'DELETE',
  })
}

export async function uploadInspectionImage(
  inspectionId: string,
  file: File,
  roomName?: string,
  description?: string,
): Promise<ImageRecord> {
  const formData = new FormData()
  formData.append('file', file)
  if (roomName) {
    formData.append('room_name', roomName)
  }
  if (description) {
    formData.append('description', description)
  }

  return apiRequest<ImageRecord>(`/api/v1/inspections/${inspectionId}/images`, {
    method: 'POST',
    body: formData,
  })
}

export async function analyzeImage(imageId: string): Promise<AIAnalysisResult> {
  return apiRequest<AIAnalysisResult>(`/api/v1/images/${imageId}/analyze`, {
    method: 'POST',
  })
}

export async function getImageAnalysis(imageId: string): Promise<AIAnalysisResult> {
  return apiRequest<AIAnalysisResult>(`/api/v1/images/${imageId}/analysis`)
}

export async function confirmDefect(imageId: string, observation: AIObservation): Promise<DefectRecord> {
  return apiRequest<DefectRecord>(`/api/v1/images/${imageId}/confirm-defect`, {
    method: 'POST',
    body: JSON.stringify({ accepted: true, observation }),
  })
}

export async function uploadVoiceNote(imageId: string, file: File): Promise<VoiceNoteRecord> {
  const formData = new FormData()
  formData.append('file', file)

  return apiRequest<VoiceNoteRecord>(`/api/v1/images/${imageId}/voice-note`, {
    method: 'POST',
    body: formData,
  })
}

export async function getImageVoiceNotes(imageId: string): Promise<VoiceNoteRecord[]> {
  return apiRequest<VoiceNoteRecord[]>(`/api/v1/images/${imageId}/voice-notes`)
}

export async function confirmVoiceDefect(voiceNoteId: string, extraction: VoiceExtractionData): Promise<DefectRecord> {
  return apiRequest<DefectRecord>(`/api/v1/voice-notes/${voiceNoteId}/confirm-defect`, {
    method: 'POST',
    body: JSON.stringify(extraction),
  })
}

export async function getProjectDefects(projectId: string): Promise<DefectRecord[]> {
  return apiRequest<DefectRecord[]>(`/api/v1/projects/${projectId}/defects`)
}

export async function getProjectReports(projectId: string): Promise<ReportRecord[]> {
  return apiRequest<ReportRecord[]>(`/api/v1/projects/${projectId}/reports`)
}

export async function createProjectReport(projectId: string): Promise<ReportRecord> {
  return apiRequest<ReportRecord>(`/api/v1/projects/${projectId}/reports`, {
    method: 'POST',
  })
}

export async function previewProjectReport(reportId: string): Promise<string> {
  const token = getAuthToken()
  const response = await fetch(`${baseURL}/api/v1/reports/${reportId}/preview`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  })

  if (!response.ok) {
    let message = 'Bericht konnte nicht angezeigt werden'
    try {
      const body = (await response.json()) as { detail?: string }
      message = body.detail ?? message
    } catch {
      message = await response.text().catch(() => message)
    }
    throw new Error(message)
  }

  const blob = await response.blob()
  return URL.createObjectURL(blob)
}

export async function downloadProjectReport(reportId: string): Promise<void> {
  const token = getAuthToken()
  const response = await fetch(`${baseURL}/api/v1/reports/${reportId}/download`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  })

  if (!response.ok) {
    let message = 'Bericht konnte nicht heruntergeladen werden'
    try {
      const body = (await response.json()) as { detail?: string }
      message = body.detail ?? message
    } catch {
      message = await response.text().catch(() => message)
    }
    throw new Error(message)
  }

  const blob = await response.blob()
  const url = URL.createObjectURL(blob)
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = `bauvision-bericht-${reportId}.pdf`
  document.body.appendChild(anchor)
  anchor.click()
  anchor.remove()
  URL.revokeObjectURL(url)
}

export async function fetchImagePreview(imageId: string): Promise<string> {
  const token = getAuthToken()
  const response = await fetch(`${baseURL}/api/v1/images/${imageId}/file`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  })

  if (!response.ok) {
    throw new Error('Bild konnte nicht geladen werden')
  }

  const blob = await response.blob()
  return URL.createObjectURL(blob)
}

export { baseURL }
