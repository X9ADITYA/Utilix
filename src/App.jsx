import { useState } from 'react'
import { House, Users, Gauge, FileText, Receipt, Wallet, ClipboardCheck, GraduationCap, Zap,
  Headphones, TriangleAlert, TrendingUp, Router, Wrench, PlugZap, Settings, Network, History, Briefcase } from 'lucide-react'
import Home from './Home.jsx'
import Learning from './Learning.jsx'
import CaseFile from './CaseFile.jsx'
import { steps } from './caseData.js'
import Readings from './Readings.jsx'
import RoleDashboard from './RoleDashboard.jsx'
import { roleData } from './roleData.js'
import { Skyline, Pylon } from './art.jsx'

const menu = [
  ['Home', House], ['Customers', Users], ['Meters', Gauge], ['Readings', FileText],
  ['Billing', Receipt], ['Payments', Wallet], ['Reports', ClipboardCheck], ['Learning', GraduationCap],
]
// Each role sees only the pages its tasks need.
const icons = {
  Case: Briefcase, Home: House, Customers: Users, Meters: Gauge, Readings: FileText, Billing: Receipt,
  Payments: Wallet, Reports: ClipboardCheck, Learning: GraduationCap, Complaints: Headphones,
  Outages: TriangleAlert, Anomalies: TriangleAlert, Forecast: TrendingUp, Gateways: Router,
  'Work Orders': Wrench, 'New Connections': PlugZap, Rules: Settings, Workflows: Network, 'Run Log': History,
}
const roleMenus = {
  Operations: ['Home', 'Case', 'Readings', 'Billing', 'Payments', 'Complaints', 'Outages', 'Reports', 'Learning'],
  Analyst: ['Home', 'Case', 'Readings', 'Anomalies', 'Forecast', 'Reports', 'Learning'],
  Infrastructure: ['Home', 'Case', 'Meters', 'Gateways', 'New Connections', 'Work Orders', 'Learning'],
  Automation: ['Home', 'Rules', 'Workflows', 'Run Log', 'Learning'],
}
const roles = ['Admin', ...Object.keys(roleData)]

const startDone = Object.fromEntries(Object.keys(roleData).map((r) => [r, []]))

export default function App() {
  const [done, setDone] = useState(startDone)
  const markDone = (r, names) => setDone((all) => (
    all[r] ? { ...all, [r]: [...new Set([...all[r], ...names])] } : all
  ))
  const [progress, setProgress] = useState({ step: 0, wrong: 0, scores: [] })
  const [decisions, setDecisions] = useState({})

  // Right first time scores 100, after any wrong try 50
  const answer = (right) => {
    if (!right) return setProgress({ ...progress, wrong: progress.wrong + 1 })
    const current = steps[progress.step]
    markDone(current.role, current.ticks)
    setProgress({ step: progress.step + 1, wrong: 0, scores: [...progress.scores, progress.wrong ? 50 : 100] })
  }
  const [page, setPage] = useState('Home')
  const [role, setRole] = useState(roles[0])
  const isMain = page === 'Home' && role === 'Admin'

  const roleView = page === 'Home' ? roleData[role] : undefined
  let title = page
  let subtitle = 'Overview of your electricity utility operations'
  let content = <p className="text-slate-500">{page}: coming next.</p>

  if (isMain) {
    title = 'Main Dashboard'
    content = <Home onNavigate={setPage} />
  } else if (roleView) {
    title = roleView.title
    subtitle = roleView.subtitle
    content = <RoleDashboard key={role} role={role} onNavigate={setPage}
      done={done[role]} />
  } else if (page === 'Learning') {
    title = 'Learning Progress Dashboard'
    subtitle = roleData[role] ? `Your progress as ${role}.` : 'Progress across all roles.'
    content = <Learning role={role} done={done}
      onStart={(r) => { setRole(r); setPage('Home') }} />
  } else if (page === 'Readings') {
    content = <Readings decisions={decisions} onDecide={(reading, decision) => {
      setDecisions({ ...decisions, [reading.id]: decision })
      if (role === 'Operations') markDone(role, ['Review Meter Exceptions'])
      if (role === 'Analyst' && reading.issue === 'Zero usage') markDone(role, ['Detect Zero Readings'])
    }} onOpenCase={() => setPage('Case')} />
  } else if (page === 'Case') {
    title = 'Case: R. Pawar'
    subtitle = 'One abnormal reading, from detection to bill.'
    content = <CaseFile key={progress.step} role={role} progress={progress} onAnswer={answer}
      onSwitchRole={setRole} />
  }

  return (
    <div className="flex min-h-screen flex-col md:flex-row">
      <aside className="relative flex flex-col overflow-hidden bg-gradient-to-b from-neutral-900 to-neutral-700 p-3 text-white md:w-52">
        <p className="mb-5 flex items-center gap-2 px-2 pt-3 text-xl font-bold">
          <span className="grid h-8 w-8 place-items-center rounded-full bg-green-700"><Zap size={18} fill="white" /></span>
          UtilityPath
        </p>
        <nav className="relative z-10 flex flex-wrap gap-1.5 md:flex-col">
          {(roleMenus[role] ?? ['Home', 'Case', ...menu.slice(1).map(([item]) => item)]).map((name) => {
            const Icon = icons[name]
            return (
            <button key={name} onClick={() => setPage(name)}
              className={`flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-semibold ${page === name ? 'bg-green-900' : 'hover:bg-white/10'}`}>
              <Icon size={18} />{name}
            </button>
            )
          })}
        </nav>
        <div className="pointer-events-none mt-auto hidden h-40 md:block">
          <Pylon className="absolute bottom-0 left-12 h-40 text-white/30" />
          <Skyline className="absolute bottom-0 left-0 h-16 w-full text-white/15" />
        </div>
      </aside>

      <div className="min-w-0 flex-1">
        <header className="relative flex flex-wrap items-start justify-between gap-3 overflow-hidden px-5 py-5">
          <Skyline className="pointer-events-none absolute bottom-0 right-0 h-3/4 w-1/2 text-slate-400/30 [mask-image:linear-gradient(to_right,transparent,black)]" />
          <div className="relative">
            <h1 className="text-2xl font-bold">{title}</h1>
            <p className="text-sm text-slate-600">{subtitle}</p>
          </div>
          <div className="relative flex items-center gap-2 text-sm font-semibold">
            <select aria-label="Role" value={role} onChange={(e) => { setRole(e.target.value); setPage('Home') }}
              className="rounded-full bg-white px-3 py-2 shadow">
              {roles.map((r) => <option key={r}>{r}</option>)}
            </select>
            <span className="flex items-center gap-2 rounded-full bg-white py-1 pl-1 pr-3 shadow">
              <span className="grid h-8 w-8 place-items-center rounded-full bg-slate-700 text-white">V</span>Vivek
            </span>
          </div>
        </header>
        <main className="px-3 pb-5">{content}</main>
      </div>
    </div>
  )
}
