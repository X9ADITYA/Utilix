import { useState } from 'react'
import { readings } from './readingsData.js'

const units = (r) => (r.current === null ? '—' : r.current - r.previous)

export default function Readings({ decisions, onDecide, onOpenCase }) {
  const [selectedId, setSelectedId] = useState(null)
  const [reason, setReason] = useState('')

  const selected = readings.find((r) => r.id === selectedId)
  const pending = readings.filter((r) => r.issue && !decisions[r.id]).length

  const open = (id) => { setSelectedId(id); setReason('') }
  const decide = (action) => onDecide(selected, { action, reason })

  const status = (r) => {
    if (decisions[r.id]) return [decisions[r.id].action, 'bg-blue-100 text-blue-700']
    if (!r.issue) return ['Valid', 'bg-green-100 text-green-700']
    return [r.issue, r.severity === 'High' ? 'bg-red-100 text-red-700' : 'bg-amber-100 text-amber-700']
  }

  return (
    <div className="grid items-start gap-3 lg:grid-cols-[2fr_1fr]">
      <section className="overflow-x-auto rounded-2xl bg-white p-4 shadow-md">
        <h2 className="mb-3 text-lg font-bold">{pending} readings need review</h2>
        <table className="w-full text-left text-sm">
          <thead className="text-slate-500">
            <tr>{['Customer', 'Meter', 'Previous', 'Current', 'Units', 'Status'].map((h) => (
              <th key={h} className="p-2 font-medium">{h}</th>))}</tr>
          </thead>
          <tbody>
            {readings.map((r) => {
              const [label, color] = status(r)
              return (
                <tr key={r.id} className={`border-t border-slate-100 ${r.id === selectedId ? 'bg-blue-50' : ''}`}>
                  <td className="p-2 font-medium">
                    {r.issue
                      ? <button onClick={() => open(r.id)} className="text-blue-700 underline">{r.customer}</button>
                      : r.customer}
                  </td>
                  <td className="p-2">{r.meter}</td>
                  <td className="p-2">{r.previous}</td>
                  <td className="p-2">{r.current ?? '—'}</td>
                  <td className="p-2">{units(r)}</td>
                  <td className="p-2"><span className={`rounded-full px-2 py-1 text-xs font-medium ${color}`}>{label}</span></td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </section>

      <section className="rounded-2xl bg-white p-4 shadow-md">
        {!selected ? (
          <p className="text-sm text-slate-500">Click a flagged customer to review the reading.</p>
        ) : (
          <div className="space-y-3 text-sm">
            <h2 className="text-lg font-bold">{selected.customer}</h2>
            <p><b>Issue:</b> {selected.reason}</p>
            <p className="rounded-lg bg-violet-50 p-3"><b>AI suggestion:</b> {selected.suggestion}</p>
            {selected.customer === 'R. Pawar' ? (
              <button onClick={onOpenCase} className="font-semibold text-blue-700 underline">Handle this in the case file</button>
            ) : decisions[selected.id] ? (
              <p className="font-semibold text-blue-700">Decision recorded: {decisions[selected.id].action}</p>
            ) : (
              <>
                <textarea value={reason} onChange={(e) => setReason(e.target.value)} aria-label="Reason"
                  placeholder="Reason (needed to overrule)"
                  className="w-full rounded-lg border border-slate-300 p-2" />
                <div className="flex gap-2">
                  <button onClick={() => decide('Approved')}
                    className="rounded-lg bg-green-700 px-4 py-2 font-semibold text-white">Approve</button>
                  <button onClick={() => decide('Overruled')} disabled={!reason.trim()}
                    className="rounded-lg border border-red-600 px-4 py-2 font-semibold text-red-600 disabled:opacity-40">Overrule</button>
                </div>
              </>
            )}
          </div>
        )}
      </section>
    </div>
  )
}
