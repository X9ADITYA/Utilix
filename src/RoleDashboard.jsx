import * as Icons from 'lucide-react'
import { ResponsiveContainer, PieChart, Pie, Cell, AreaChart, Area, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from 'recharts'
import { roleData } from './roleData.js'

const tone = {
  green: ['to-green-50', 'text-green-700'], blue: ['to-blue-50', 'text-blue-600'],
  purple: ['to-purple-50', 'text-purple-600'], orange: ['to-orange-50', 'text-orange-500'],
}

function Panel({ title, className = '', children }) {
  return (
    <section className={`rounded-2xl bg-white p-4 shadow-md ${className}`}>
      <h2 className="mb-3 text-base font-bold">{title}</h2>
      {children}
    </section>
  )
}

function Donut({ centre, parts }) {
  return (
    <div className="flex flex-wrap items-center justify-center gap-6">
      <div className="relative h-40 w-40">
        <ResponsiveContainer>
          <PieChart>
            <Pie data={parts} dataKey="value" innerRadius={52} outerRadius={72}>
              {parts.map((p) => <Cell key={p.name} fill={p.color} />)}
            </Pie>
          </PieChart>
        </ResponsiveContainer>
        <span className="absolute inset-0 grid place-items-center text-2xl font-bold">{centre}</span>
      </div>
      <ul className="space-y-2 text-sm">
        {parts.map((p) => (
          <li key={p.name} className="flex items-center gap-2">
            <i className="h-3 w-3 rounded-full" style={{ background: p.color }} />
            <span className="w-28">{p.name}</span><b>{p.label}</b>
          </li>
        ))}
      </ul>
    </div>
  )
}

function Trend({ data, unit, names }) {
  return (
    <div className="h-52">
      <ResponsiveContainer>
        <AreaChart data={data} margin={{ left: -15, right: 10 }}>
          <CartesianGrid stroke="#e5e7eb" />
          <XAxis dataKey="day" fontSize={12} />
          <YAxis fontSize={12} tickFormatter={(v) => `${v}${unit}`} />
          <Tooltip />
          <Legend />
          <Area name={names[0]} dataKey="a" stroke="#15803d" fill="#15803d22" dot={{ r: 3 }} />
          <Area name={names[1]} dataKey="b" stroke="#2563eb" strokeDasharray="5 4" fill="none" />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  )
}

const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
const series = (a, b) => days.map((day, i) => ({ day, a: a[i], b: b[i] }))

function Alerts({ items }) {
  return (
    <ul className="space-y-3 text-sm">
      {items.map(([Icon, color, title, detail]) => (
        <li key={title} className="flex items-start gap-3">
          <Icon size={20} className={`shrink-0 ${color}`} />
          <div><p className="font-semibold">{title}</p><p className="text-slate-500">{detail}</p></div>
        </li>
      ))}
    </ul>
  )
}

function Analyst() {
  return (
    <div className="grid gap-3 lg:grid-cols-2">
      <Panel title="Insights Overview">
        <Donut centre="96.7%" parts={[
          { name: 'Accurate', value: 1048, label: '1,048', color: '#16a34a' },
          { name: 'Needs Review', value: 42, label: '42', color: '#f59e0b' },
          { name: 'Anomaly', value: 18, label: '18', color: '#3b82f6' },
        ]} />
      </Panel>
      <Panel title="Key Insights">
        <p className="flex gap-3 rounded-xl bg-green-50 p-4 text-sm font-medium">
          <Icons.Lightbulb className="shrink-0 text-green-700" />
          Consumption in Zone 2 increased by 18% compared to last month.
        </p>
      </Panel>
      <Panel title="Consumption Forecast">
        <Trend names={["Actual", "Forecast"]} unit="k" data={series([19, 23, 26, 29, 37, null, null], [null, null, null, null, 37, 39, 41])} />
      </Panel>
      <Panel title="Top Anomalies">
        <Alerts items={[
          [Icons.TriangleAlert, 'text-red-600', 'Customer #C1047', 'Spike (+210%)'],
          [Icons.TriangleAlert, 'text-red-600', 'Customer #C1189', 'Drop (-60%)'],
          [Icons.TriangleAlert, 'text-red-600', 'Customer #C1202', 'No reading'],
        ]} />
      </Panel>
    </div>
  )
}

// A schematic of the grid, not a real geographic map.
const nodes = [[40,40,0],[100,90,0],[160,50,1],[220,110,0],[280,45,0],[330,100,2],[70,140,1],[180,150,0],[300,155,0]]
const nodeColor = ['#16a34a', '#f59e0b', '#dc2626']

function Infrastructure() {
  return (
    <div className="grid gap-3 lg:grid-cols-3">
      <Panel title="Grid Health">
        <Donut centre="99.3%" parts={[
          { name: 'Healthy', value: 99.3, label: '99.3%', color: '#16a34a' },
          { name: 'At Risk', value: 0.5, label: '0.5%', color: '#f59e0b' },
          { name: 'Offline', value: 0.2, label: '0.2%', color: '#dc2626' },
        ]} />
      </Panel>
      <Panel title="Infrastructure Map">
        <svg viewBox="0 0 370 190" className="w-full rounded-xl bg-slate-100" role="img" aria-label="Grid schematic">
          <polyline points={nodes.map(([x, y]) => `${x},${y}`).join(' ')} fill="none" stroke="#94a3b8" />
          {nodes.map(([x, y, s]) => <circle key={`${x}-${y}`} cx={x} cy={y} r="8" fill={nodeColor[s]} />)}
        </svg>
        <p className="mt-2 text-xs text-slate-500">Green: healthy · Amber: at risk · Red: offline</p>
      </Panel>
      <Panel title="Recent Alerts">
        <Alerts items={[
          [Icons.TriangleAlert, 'text-orange-500', 'Overload Risk', 'Zone 3 · 10:24 AM'],
          [Icons.Info, 'text-blue-600', 'Scheduled Maintenance', 'Zone 1 · 11:00 AM'],
          [Icons.CircleCheck, 'text-green-600', 'Resolved', 'Zone 4 · 09:30 AM'],
        ]} />
      </Panel>
      <Panel title="Asset Status" className="lg:col-span-3">
        <div className="grid gap-3 sm:grid-cols-3">
          {[['Substations', '24'], ['Transformers', '156'], ['Distribution Lines', '1,200 km']].map(([k, v]) => (
            <p key={k} className="text-sm">{k}<br /><b className="text-lg">{v}</b></p>
          ))}
        </div>
      </Panel>
    </div>
  )
}

function Automation() {
  return (
    <div className="grid gap-3 lg:grid-cols-[2fr_1fr]">
      <Panel title="Workflow Performance">
        <Trend names={["This Week", "Last Week"]} unit="%" data={series([73, 69, 66, 78, null, null, null], [null, null, null, 78, 82, 78, 73])} />
      </Panel>
      <Panel title="Automation Tasks">
        <Alerts items={[['Reading Validation', '1h'], ['Bill Generation', '2h'], ['Payment Reconciliation', '3h']]
          .map(([t, h]) => [Icons.CircleCheck, 'text-green-600', t, `Completed ${h} ago`])} />
      </Panel>
    </div>
  )
}

function Operations() {
  const overview = [['Resolution', 85, 85], ['Billing Accuracy', 85, 85], ['On-Time Service', 87, 87], ['Collection', 87, 87]]
    .map(([name, Target, Actual]) => ({ name, Target, Actual }))
  return (
    <div className="grid gap-3 lg:grid-cols-[2fr_1fr]">
      <Panel title="Operations Overview">
        <div className="h-56">
          <ResponsiveContainer>
            <BarChart data={overview} margin={{ left: -15 }}>
              <XAxis dataKey="name" fontSize={12} />
              <YAxis domain={[0, 100]} fontSize={12} tickFormatter={(v) => `${v}%`} />
              <Tooltip />
              <Legend />
              <Bar dataKey="Target" fill="#93c5fd" />
              <Bar dataKey="Actual" fill="#14532d" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </Panel>
      <Panel title="Regional Performance">
        <div className="grid grid-cols-2 gap-3">
          {[['Zone 1', '96.1%'], ['Zone 2', '94.8%'], ['Zone 3', '93.7%'], ['Zone 4', '96.5%']].map(([z, v]) => (
            <p key={z} className="rounded-xl bg-blue-50 p-4 text-center text-sm">{z}<br /><b className="text-xl">{v}</b></p>
          ))}
        </div>
      </Panel>
    </div>
  )
}

const bodies = { Operations, Analyst, Infrastructure, Automation }

export default function RoleDashboard({ role, onNavigate, done }) {
  const { kpis, tasks, scenario } = roleData[role]
  const Body = bodies[role]

  return (
    <div className="space-y-3">
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {kpis.map(([label, value, change, icon, color]) => {
          const Icon = Icons[icon]
          return (
            <div key={label} className={`flex items-center gap-4 rounded-2xl bg-gradient-to-br from-white ${tone[color][0]} p-4 shadow-md`}>
              <Icon size={36} className={tone[color][1]} />
              <div>
                <p className="text-sm font-semibold">{label}</p>
                <p className="text-2xl font-bold">{value}</p>
                <p className={`text-sm font-semibold ${change.startsWith('↓') ? 'text-red-600' : 'text-green-700'}`}>{change}</p>
              </div>
            </div>
          )
        })}
      </div>

      <Body />

      <Panel title={`My tasks (${done.length} / ${tasks.length} completed)`}>
        <p className="mb-3 rounded-xl bg-amber-50 p-3 text-sm"><b>Practical scenario:</b> {scenario}</p>
        <ol className="grid gap-2 md:grid-cols-2">
          {tasks.map(([name, what, page], i) => (
            <li key={name} className="flex items-start gap-3 rounded-xl border border-slate-200 p-3 text-sm">
              <input type="checkbox" checked={done.includes(name)} readOnly disabled
                aria-label={`${name} completed`} className="mt-1" />
              <div className="flex-1">
                <p className="font-semibold">{i + 1}. {name}</p>
                <p className="text-slate-500">{what}</p>
              </div>
              {page
                ? <button onClick={() => onNavigate(page)} className="font-semibold text-blue-700">Open</button>
                : <span className="text-xs text-slate-400">Coming next</span>}
            </li>
          ))}
        </ol>
      </Panel>
    </div>
  )
}
