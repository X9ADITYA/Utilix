export function Card({ title, children, className = '' }) {
  return (
    <section className={`rounded-xl bg-white p-4 shadow-sm ${className}`}>
      {title && <h2 className="mb-3 text-sm font-semibold text-slate-600">{title}</h2>}
      {children}
    </section>
  )
}

export function Kpi({ label, value }) {
  return (
    <Card>
      <p className="text-xs text-slate-500">{label}</p>
      <p className="mt-1 text-2xl font-bold text-[#0F2A47]">{value}</p>
    </Card>
  )
}

export function Badge({ level }) {
  const color = level === 'High' ? 'bg-red-100 text-red-700' : 'bg-amber-100 text-amber-700'
  return <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${color}`}>{level}</span>
}

const dot = { done: 'bg-green-500', pending: 'bg-amber-400', todo: 'bg-slate-300' }

export function Pipeline({ steps }) {
  return (
    <ol className="grid grid-cols-4 gap-2">
      {steps.map((s) => (
        <li key={s.stage} className="rounded-lg border border-slate-200 p-3 text-center">
          <span className={`mx-auto mb-1 block h-2.5 w-2.5 rounded-full ${dot[s.state]}`} />
          <p className="text-sm font-medium">{s.stage}</p>
          <p className="text-lg font-bold">{s.count}</p>
        </li>
      ))}
    </ol>
  )
}
