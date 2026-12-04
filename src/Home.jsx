import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { Users, Zap, Check, TriangleAlert, FileText, BookOpen, Settings, ArrowRight } from 'lucide-react'
import { kpis, usageTrend } from './data.js'

const look = {
  customers: { Icon: Users, bubble: 'bg-blue-500 text-white', card: 'from-white to-blue-50', change: 'text-blue-600' },
  consumption: { Icon: Zap, bubble: 'text-green-700', card: 'from-white to-green-50', change: 'text-green-700' },
  collection: { Icon: Check, bubble: 'bg-purple-600 text-white', card: 'from-white to-purple-50', change: 'text-purple-700' },
  exceptions: { Icon: TriangleAlert, bubble: 'text-orange-500', card: 'from-white to-orange-50', change: 'text-red-600' },
}

const actions = [
  ['View Exceptions', Zap, 'Readings'],
  ['Generate Reports', FileText, 'Reports'],
  ['Manage Learning', BookOpen, 'Learning'],
  ['System Settings', Settings, 'Settings'],
]

export default function Home({ onNavigate }) {
  return (
    <div className="space-y-4">
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {kpis.map((k) => {
          const { Icon, bubble, card, change } = look[k.id]
          return (
            <div key={k.id} className={`flex items-center gap-4 rounded-2xl bg-gradient-to-br ${card} p-4 shadow-md`}>
              <span className={`grid h-11 w-11 shrink-0 place-items-center rounded-full ${bubble}`}>
                <Icon size={bubble.startsWith('bg') ? 24 : 38} />
              </span>
              <div>
                <p className="text-sm font-semibold">{k.label}</p>
                <p className="text-2xl font-bold">{k.value}</p>
                <p className={`text-sm font-semibold ${change}`}>{k.up ? '↑' : '↓'} {k.change}</p>
              </div>
            </div>
          )
        })}
      </div>

      <div className="grid gap-3 lg:grid-cols-[2fr_1fr]">
        <section className="rounded-2xl bg-white p-4 shadow-md">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-lg font-bold">Usage Trend</h2>
            <div className="flex gap-4 text-sm font-medium">
              <span className="flex items-center gap-1.5"><i className="h-3 w-3 rounded-full bg-green-700" />Current Month</span>
              <span className="flex items-center gap-1.5"><i className="h-3 w-3 rounded-full bg-slate-300" />Last Month</span>
            </div>
          </div>
          <div className="h-72">
            <ResponsiveContainer>
              <AreaChart data={usageTrend} margin={{ left: -20, right: 10, top: 10 }}>
                <defs>
                  <linearGradient id="fill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#15803d" stopOpacity={0.35} />
                    <stop offset="100%" stopColor="#15803d" stopOpacity={0.03} />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="#e5e7eb" />
                <XAxis dataKey="i" interval={0} fontSize={12} tickFormatter={(i) => usageTrend[i].day} />
                <YAxis domain={[0, 40]} ticks={[0, 10, 20, 30, 40]} fontSize={12}
                  tickFormatter={(v) => (v ? `${v}k` : '0')} />
                <Tooltip labelFormatter={(i) => usageTrend[i].day || 'Mid-day'} formatter={(v) => `${v}k units`} />
                <Area name="Last Month" dataKey="last" stroke="#cbd5e1" strokeDasharray="4 4" fill="none" />
                <Area name="Current Month" dataKey="current" stroke="#15803d" strokeWidth={2}
                  fill="url(#fill)" dot={{ r: 3.5, fill: '#15803d' }} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="rounded-2xl bg-white p-4 shadow-md">
          <h2 className="mb-4 text-lg font-bold">Quick Actions</h2>
          <div className="space-y-3">
            {actions.map(([label, Icon, target]) => (
              <button key={label} onClick={() => onNavigate(target)}
                className="flex w-full items-center gap-4 rounded-full bg-blue-50 px-5 py-3.5 text-sm font-semibold hover:bg-blue-100">
                <Icon size={22} className="text-blue-800" />
                <span className="flex-1 text-left">{label}</span>
                <ArrowRight size={18} className="text-blue-800" />
              </button>
            ))}
          </div>
        </section>
      </div>
    </div>
  )
}
