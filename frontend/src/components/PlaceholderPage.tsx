type PlaceholderPageProps = {
  title: string
  description: string
}

export function PlaceholderPage({ title, description }: PlaceholderPageProps) {
  return (
    <section className="space-y-3">
      <h1 className="text-2xl font-semibold text-stone-900">{title}</h1>
      <p className="text-stone-600">{description}</p>
      <p className="rounded-md border border-dashed border-slate-300 bg-slate-50 px-3 py-2 text-sm text-slate-600">
        Diese Ansicht wird über die relevanten Projekt- und Inspektionsbereiche gesteuert.
      </p>
    </section>
  )
}
