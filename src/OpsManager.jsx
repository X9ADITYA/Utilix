import { Card, Kpi, Badge, Pipeline } from './ui.jsx'
import { stats, pipeline, exceptions, outage } from './data.js'

export default function OpsManager() {
  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        <Kpi label="Billing accuracy" value={stats.accuracy} />
        <Kpi label="Exceptions pending" value={exceptions.length} />
        <Kpi label="Bills ready" value={stats.billsReady} />
        <Kpi label="Open tickets" value={stats.tickets} />
      </div>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Exceptions to approve" className="lg:row-span-2">
          <ul className="divide-y divide-slate-100">
            {exceptions.map((e) => (
              <li key={e.id} className="flex items-center justify-between gap-2 py-3 text-sm">
                <div>
                  <p className="font-medium">{e.customer}</p>
                  <p className="text-slate-500">{e.type}</p>
                </div>
                <Badge level={e.severity} />
              </li>
            ))}
          </ul>
          <button disabled className="mt-3 rounded-lg bg-[#2F80ED] px-4 py-2 text-sm text-white opacity-50">
            Review (coming next)
          </button>
        </Card>
        <Card title="Cycle status"><Pipeline steps={pipeline} /></Card>
        <Card title="Outage board">
          <p className="text-sm">{outage.zone}: {outage.homes} homes, {outage.status.toLowerCase()}</p>
        </Card>
      </div>
    </div>
  )
}
