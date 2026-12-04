import { ArrowRight, Building2, CheckCircle2, ShieldCheck, Sparkles } from 'lucide-react'
import { useState } from 'react'
import type { FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { clearSessionData, login, setAuthToken } from '../lib/api'

const featureHighlights = [
  'Digitale Baustellen-Übersicht',
  'KI-gestützte Mängelerkennung',
  'Zentrale Inspektionsdokumentation',
]

export function LoginPage() {
  const navigate = useNavigate()
  const [email, setEmail] = useState('admin@bauvision.de')
  const [password, setPassword] = useState('admin123')
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)
    setLoading(true)
    clearSessionData()

    try {
      const data = await login(email, password)
      setAuthToken(data.access_token)
      navigate('/', { replace: true })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login fehlgeschlagen')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex min-h-svh items-center justify-center bg-slate-100 p-4 sm:p-6 lg:p-10">
      <div className="grid w-full max-w-6xl overflow-hidden rounded-[32px] border border-slate-200 bg-white shadow-[0_30px_80px_rgba(15,23,42,0.12)] lg:grid-cols-[1.1fr_0.9fr]">
        <div className="relative overflow-hidden bg-gradient-to-br from-brand-900 via-brand-800 to-sky-600 p-8 text-white sm:p-10 lg:p-12">
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_left,rgba(255,255,255,0.2),transparent_35%)]" />
          <div className="relative flex h-full flex-col justify-between gap-10">
            <div className="flex items-center gap-3">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-white/10 text-lg font-bold shadow-soft">
                BV
              </div>
              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.26em] text-blue-100">BauVision AI</p>
                <p className="text-sm text-blue-100/80">Baustellen-Assistenz</p>
              </div>
            </div>

            <div className="space-y-6">
              <div className="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-3 py-1.5 text-xs font-medium text-blue-50">
                <Sparkles size={14} />
                Intelligente Prüfprozesse
              </div>

              <div className="space-y-4">
                <h1 className="max-w-md text-3xl font-semibold tracking-tight sm:text-4xl lg:text-5xl">
                  Dein intelligenter Baustellen-Assistent.
                </h1>
                <p className="max-w-md text-base text-blue-100/90">
                  Dokumentiere Mängel, verknüpfe Bilder mit Räumen und beschleunige die gesamte Inspektionslogik mit einem klaren Überblick.
                </p>
              </div>
            </div>

            <div className="space-y-4">
              {featureHighlights.map((feature) => (
                <div key={feature} className="flex items-center gap-3 rounded-2xl border border-white/10 bg-white/5 px-3 py-2.5 backdrop-blur-sm">
                  <CheckCircle2 size={18} className="text-sky-200" />
                  <span className="text-sm text-blue-50">{feature}</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="flex items-center justify-center bg-white p-6 sm:p-8 lg:p-12">
          <div className="w-full max-w-md">
            <div className="mb-8 text-center lg:text-left">
              <div className="mb-4 inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-brand-50 text-brand-900 shadow-sm">
                <Building2 size={22} />
              </div>
              <p className="text-xs font-semibold uppercase tracking-[0.25em] text-brand-700">Willkommen</p>
              <h2 className="mt-3 text-3xl font-semibold text-slate-900">Einloggen</h2>
            </div>

            <form onSubmit={handleSubmit} className="space-y-5">
              <label className="block text-sm font-medium text-slate-700">
                E-Mail
                <input
                  type="email"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-base text-slate-900 outline-none transition focus:border-brand-500 focus:bg-white focus:ring-4 focus:ring-brand-100"
                  placeholder="admin@bauvision.de"
                  required
                />
              </label>

              <label className="block text-sm font-medium text-slate-700">
                Passwort
                <input
                  type="password"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-base text-slate-900 outline-none transition focus:border-brand-500 focus:bg-white focus:ring-4 focus:ring-brand-100"
                  placeholder="••••••••"
                  required
                />
              </label>

              {error && (
                <div className="rounded-2xl border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
                  {error}
                </div>
              )}

              <button
                type="submit"
                disabled={loading}
                className="inline-flex w-full items-center justify-center gap-2 rounded-2xl bg-brand-900 px-4 py-3.5 text-base font-semibold text-white shadow-soft transition hover:bg-brand-800 disabled:cursor-not-allowed disabled:bg-brand-300"
              >
                {loading ? 'Anmeldung läuft…' : 'Einloggen'}
                <ArrowRight size={18} />
              </button>
            </form>

            <div className="mt-5 flex items-start gap-3 rounded-2xl border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-800">
              <ShieldCheck size={18} className="mt-0.5 shrink-0" />
              <p>Demo-Zugang: admin@bauvision.de / admin123</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
