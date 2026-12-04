import { Check, GraduationCap, BookOpen, ArrowRight } from 'lucide-react'
import { roleData } from './roleData.js'

const colors = { Operations: 'bg-green-700', Analyst: 'bg-blue-600', Infrastructure: 'bg-purple-500', Automation: 'bg-orange-400' }
const card = 'rounded-2xl bg-white p-4 shadow-md'

// role is 'Admin' (all roles) or one role. done holds the ticked task names per role.
export default function Learning({ role, done, onStart }) {
  const shown = roleData[role] ? [role] : Object.keys(roleData)
  const tasks = shown.flatMap((r) => roleData[r].tasks.map(([name]) => ({ role: r, name, done: done[r].includes(name) })))
  const completed = tasks.filter((t) => t.done)
  const percent = Math.round((completed.length / tasks.length) * 100)
  const next = tasks.find((t) => !t.done)
  // Newest first, following the order in which tasks were ticked
  const recent = shown.flatMap((r) => done[r].map((name) => ({ role: r, name }))).reverse().slice(0, 4)

  return (
    <div className="grid gap-3 lg:grid-cols-2">
      <section className={card}>
        <h2 className="mb-3 text-lg font-bold">Overall Progress</h2>
        <div className="flex flex-wrap items-center justify-center gap-8">
          <div className="grid h-36 w-36 place-items-center rounded-full"
            style={{ background: `conic-gradient(#14532d ${percent}%, #bbcfc4 0)` }}>
            <div className="grid h-28 w-28 place-items-center rounded-full bg-white text-3xl font-bold">{percent}%</div>
          </div>
          <div className="w-40">
            <p className="text-2xl font-bold">{completed.length} / {tasks.length}</p>
            <p className="text-sm font-medium">Tasks Completed</p>
          </div>
        </div>
      </section>

      <section className={card}>
        <h2 className="mb-4 text-lg font-bold">{shown.length > 1 ? 'Role-wise Progress' : 'Task Progress'}</h2>
        {shown.length > 1 ? (
          <ul className="space-y-4 text-sm">
            {shown.map((r) => (
              <li key={r} className="flex items-center gap-3">
                <span className="w-32 shrink-0">{r}</span>
                <div className="h-2.5 flex-1 rounded-full bg-slate-200">
                  <div className={`h-full rounded-full ${colors[r]}`}
                    style={{ width: `${(done[r].length / roleData[r].tasks.length) * 100}%` }} />
                </div>
                <span className="w-10 text-right">{done[r].length} / {roleData[r].tasks.length}</span>
              </li>
            ))}
          </ul>
        ) : (
          <ul className="space-y-2 text-sm">
            {tasks.map((t) => (
              <li key={t.name} className="flex justify-between gap-2">
                <span>{t.name}</span>
                <span className={t.done ? 'font-semibold text-green-700' : 'text-slate-400'}>{t.done ? 'Done' : 'Pending'}</span>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className={card}>
        <h2 className="mb-2 text-lg font-bold">Recent Activities</h2>
        {recent.length === 0 && <p className="text-sm text-slate-500">No tasks completed yet.</p>}
        <ul className="divide-y divide-slate-100 text-sm">
          {recent.map((t) => (
            <li key={`${t.role}-${t.name}`} className="flex items-center gap-3 py-3">
              <span className="grid h-6 w-6 place-items-center rounded-full bg-green-600 text-white">
                <Check size={15} strokeWidth={3} />
              </span>
              <span className="flex-1">{t.name}</span>
              <span className="text-slate-500">{t.role}</span>
            </li>
          ))}
        </ul>
      </section>

      <section className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-violet-100 to-violet-200 p-5 shadow-md">
        <h2 className="mb-4 text-lg font-bold">Next Recommended Task</h2>
        <p className="mb-5 flex items-center gap-3 font-semibold">
          <GraduationCap size={28} />{next ? `${next.name} (${next.role})` : 'All tasks completed'}
        </p>
        {next && (
          <button onClick={() => onStart(next.role)}
            className="relative z-10 flex items-center gap-2 rounded-full bg-green-900 px-5 py-2.5 text-sm font-semibold text-white">
            Start Learning <ArrowRight size={18} />
          </button>
        )}
        <BookOpen size={110} strokeWidth={1} className="absolute bottom-3 right-5 text-violet-500/60" aria-hidden="true" />
      </section>
    </div>
  )
}
