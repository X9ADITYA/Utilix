import { useState } from 'react'
import { steps } from './caseData.js'
import { calculateBill } from './billing.js'

const rupees = (n) => `₹${n.toLocaleString('en-IN')}`

function Bill({ released }) {
  const b = calculateBill(250)
  const lines = [['Energy charge (250 units)', b.energy], ['Fixed charge', b.fixed],
    ['Fuel adjustment', b.fuel], ['Electricity duty (16%)', b.duty]]
  return (
    <div className="rounded-2xl bg-white p-4 shadow-md">
      <h2 className="mb-2 text-lg font-bold">Bill for R. Pawar {released && <span className="text-sm text-green-700">· Released</span>}</h2>
      <table className="w-full text-sm">
        <tbody>
          {lines.map(([label, v]) => (
            <tr key={label} className="border-b border-slate-100"><td className="py-2">{label}</td><td className="text-right">{rupees(v)}</td></tr>
          ))}
          <tr className="text-base font-bold"><td className="py-2">Total</td><td className="text-right">{rupees(b.total)}</td></tr>
        </tbody>
      </table>
      <p className="text-xs text-slate-500">Sample tariff, for training only.</p>
    </div>
  )
}

// progress: { step, wrong, scores } is kept in App so it survives page changes
export default function CaseFile({ role, progress, onAnswer, onSwitchRole }) {
  const [feedback, setFeedback] = useState('')
  const { step, scores } = progress
  const current = steps[step]
  const finished = !current
  const previous = steps[step - 1]

  const choose = (i) => {
    const right = i === current.correct
    setFeedback(right ? '' : 'Not the best action. Think about what has been verified, then try again.')
    onAnswer(right)
  }

  return (
    <div className="grid items-start gap-3 lg:grid-cols-[2fr_1fr]">
      <div className="space-y-3">
        {previous && (
          <p className="rounded-2xl bg-green-50 p-4 text-sm">
            <b>Correct.</b> {previous.why} {previous.result} <b>Score: {scores[step - 1]}</b>
          </p>
        )}
        <section className="rounded-2xl bg-white p-4 shadow-md">
          {finished ? (
            <>
              <h2 className="text-lg font-bold">Case closed</h2>
              <p className="text-sm">Average score: {Math.round(scores.reduce((a, b) => a + b, 0) / scores.length)}. Open Learning to see the completed tasks.</p>
            </>
          ) : (
            <>
              <h2 className="text-lg font-bold">Step {step + 1} of {steps.length}: {current.title}</h2>
              <p className="my-3 text-sm">{current.info}</p>
              {role === current.role ? (
                <div className="space-y-2">
                  {current.options.map((o, i) => (
                    <button key={o} onClick={() => choose(i)}
                      className="block w-full rounded-xl border border-slate-300 p-3 text-left text-sm font-medium hover:bg-blue-50">{o}</button>
                  ))}
                  {feedback && <p role="alert" className="text-sm text-red-600">{feedback}</p>}
                </div>
              ) : (
                <button onClick={() => onSwitchRole(current.role)}
                  className="rounded-full bg-green-900 px-5 py-2.5 text-sm font-semibold text-white">Continue as {current.role}</button>
              )}
            </>
          )}
        </section>
        {step >= 3 && <Bill released={finished} />}
      </div>

      <ol className="space-y-2 rounded-2xl bg-white p-4 text-sm shadow-md">
        {steps.map((s, i) => (
          <li key={s.title} className={i === step ? 'font-bold' : i < step ? 'text-green-700' : 'text-slate-400'}>
            {i < step ? '✓' : i + 1 + '.'} {s.title} <span className="block text-xs font-normal">{s.role}</span>
          </li>
        ))}
      </ol>
    </div>
  )
}
