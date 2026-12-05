import React, { useEffect, useRef, useState } from 'react'
import { Activity, ArrowRight, Bell, CheckCircle2, CircleHelp, Clock, FileText, Gauge, LayoutDashboard, ListChecks, Search, ShieldCheck, TriangleAlert, Zap } from 'lucide-react'
import './utility-software.css'

const tabs = [
  ['overview', 'Overview', LayoutDashboard], ['readings', 'Meter readings', Gauge],
  ['exceptions', 'Exceptions', ListChecks], ['billing', 'Billing', FileText],
]
const fixtures = {
  spike: {
    meter: 'MTR-1001', account: 'ACC-1001', previous: '8,100', current: '8,844', usage: '744', average: '240',
    alert: 'Unusually high usage', alertDetail: 'Usage is higher than this account’s recent average.',
    history: [216, 228, 247, 231, 242, 251, 229, 247, 237, 244, 255, 244, 744],
    status: 'Needs review',
  },
  missing: {
    meter: 'MTR-1024', account: 'ACC-1024', previous: '5,460', current: 'Not received', usage: 'Not available', average: '195',
    alert: 'Reading not received', alertDetail: 'The expected meter reading did not arrive for this cycle.',
    history: [180, 186, 194, 203, 201, 199, 190, 187, 199, 204, 201, 196],
    status: 'Needs review',
  },
}

export default function UtilitySoftware({ stage = 0, scenario = 'spike', decision = 'hold', onExplain, onEvent, onTabChange, guideTarget, showRequest, mode = 'guided' }) {
  const fixture = fixtures[scenario] || fixtures.spike
  const frameRef = useRef(null)
  const [tab, setTab] = useState('overview')
  const [selected, setSelected] = useState(null)
  const [contextMenu, setContextMenu] = useState(null)
  const tabCallback = useRef(onTabChange)
  tabCallback.current = onTabChange
  const hasAlert = stage >= 1
  const outcomes = {
    hold: { badge: 'HELD FOR REVIEW', title: 'Account held for verification', text: 'The simulated account stays out of billing while the team gathers evidence.' },
    verified: { badge: 'READY FOR BILLING', title: 'Verified reading eligible for billing', text: 'The simulated re-read confirmed the register and the account note explains the higher use. A reviewer records the evidence before billing.' },
    release: { badge: 'MARKED FOR BILLING', title: 'Reading marked for billing', text: 'Using the value without enough evidence could lead to an inaccurate bill. No actual bill was sent.' },
    zero: { badge: 'ZERO SELECTED', title: 'Zero usage selected without a reading', text: 'A missing reading does not establish zero use. This could understate a simulated bill.' },
    theft: { badge: 'CLAIM NEEDS EVIDENCE', title: 'Theft assumed without evidence', text: 'This simulated accusation is unsupported: an alert alone does not establish theft. It could harm customer trust and misdirect the investigation.' },
    change: { badge: 'UNVERIFIED CHANGE', title: 'Unverified reading change proposed', text: 'This simulated choice could replace a valid reading and lead to an inaccurate bill. Asha recommends checking the evidence first.' },
    written: { badge: 'REVIEW YOUR REASONING', title: 'Your explanation is recorded for practice', text: 'Compare your reasoning with the case evidence. This written response has not changed any simulated billing status.' },
  }
  const outcome = outcomes[decision] || outcomes.written
  const outcomeVisible = stage >= 3 && mode === 'guided'

  useEffect(() => { setTab(stage <= 1 ? 'overview' : 'exceptions'); setSelected(null) }, [stage, scenario])
  useEffect(() => { tabCallback.current?.(tab) }, [tab])
  useEffect(() => {
    if (!showRequest || !['previous', 'current', 'usage', 'average', 'chart', 'status'].includes(showRequest.target)) return undefined
    const nextTab = showRequest.target === 'status' ? 'billing' : 'readings'
    setTab(nextTab)
    const timer = window.setTimeout(() => {
      const node = frameRef.current?.querySelector(`[data-uso-context="${showRequest.target}"]`)
      if (!node) return
      node.classList.add('uso-coach-highlight')
      node.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'center', inline: 'nearest' })
    }, 60)
    const clear = window.setTimeout(() => frameRef.current?.querySelectorAll('.uso-coach-highlight').forEach(node => node.classList.remove('uso-coach-highlight')), 4500)
    return () => { window.clearTimeout(timer); window.clearTimeout(clear); frameRef.current?.querySelectorAll('.uso-coach-highlight').forEach(node => node.classList.remove('uso-coach-highlight')) }
  }, [showRequest])
  useEffect(() => {
    if (!contextMenu) return undefined
    const close = () => setContextMenu(null)
    const keyboard = (event) => { if (event.key === 'Escape') close() }
    document.addEventListener('pointerdown', close)
    document.addEventListener('keydown', keyboard)
    return () => { document.removeEventListener('pointerdown', close); document.removeEventListener('keydown', keyboard) }
  }, [contextMenu])
  const explain = (title, text, id) => {
    const item = { title, text, target: id, tab, scenario, stage, mode, values: { meter: fixture.meter, account: fixture.account, previous: fixture.previous, current: fixture.current, usage: fixture.usage, average: fixture.average, alert: hasAlert ? fixture.alert : null, billingStatus: outcomeVisible ? outcome.badge : hasAlert ? 'Awaiting review' : 'Not yet checked' } }
    setSelected(item)
    onExplain?.(item)
    onEvent?.(`explain:${id}`)
  }
  const changeTab = (next) => { setTab(next); onEvent?.(`nav:${next}`) }
  const openAlert = () => { setTab('exceptions'); if (hasAlert) onEvent?.('open_alert') }
  const info = {
    previous: { title: 'Previous meter reading', text: `The earlier total on meter ${fixture.meter} was ${fixture.previous} kWh. A meter register is a running total, like an odometer.` },
    current: { title: 'Current meter reading', text: scenario === 'missing' ? 'The expected new reading has not arrived. Missing is different from a received reading showing zero usage.' : `The latest total is ${fixture.current} kWh. It needs to be linked to the correct meter, account and reading date.` },
    usage: { title: 'Usage this period', text: scenario === 'missing' ? 'Usage is not yet available because there is no current reading. An approved estimate or further collection may be needed.' : 'Subtract 8,100 from 8,844 to calculate 744 kWh used in this period. Special cases such as meter replacement need extra checks.' },
    average: { title: 'Historical average', text: `The recent average is ${fixture.average} kWh per billing period. It is a comparison point, not proof that the latest reading is incorrect.` },
    alert: { title: fixture.alert, text: `${fixture.alertDetail} An alert asks a person to investigate; it does not determine the cause or automatically approve a bill.` },
    status: { title: 'Billing readiness', text: outcomeVisible ? outcome.text : 'In this simulated utility, an unresolved reading is held for review. Real utilities can use different configured policies.' },
    overview: { title: 'Operations overview', text: 'This dashboard summarizes the simulated reading, the review queue and billing readiness.' },
    readings: { title: 'Meter readings', text: 'Inspect the meter register and compare usage with previous periods before deciding whether a reading is reliable.' },
    exceptions: { title: 'Exception queue', text: 'The queue shows readings that require investigation. An alert alone does not establish a cause.' },
    billing: { title: 'Billing', text: 'Billing readiness depends on the reading and the utility’s review policies. An unresolved exception may require a hold.' },
    chart: { title: 'Usage chart', text: 'The bars compare usage across billing periods. An unusual change is a reason to investigate, not a diagnosis.' },
    search: { title: 'Find a record', text: 'Search is represented by this single fictional training account. Explore its readings and exception to inspect the evidence.' },
  }
  const openContext = (event) => {
    const target = event.target.closest('[data-uso-context]')
    if (!target || !event.currentTarget.contains(target)) return
    const id = target.dataset.usoContext
    if (!info[id]) return
    event.preventDefault()
    const rect = target.getBoundingClientRect()
    const x = event.clientX || rect.left
    const y = event.clientY || rect.bottom
    setContextMenu({ id, x: Math.max(8, Math.min(x, window.innerWidth - 210)), y: Math.max(8, Math.min(y, window.innerHeight - 76)) })
  }
  const hotspot = (id, label, value) => <button data-uso-context={id} className="uso-fact" onClick={() => explain(info[id].title, info[id].text, id)} aria-label={`Explain ${label}`}><span>{label} <CircleHelp size={13}/></span><strong>{value}</strong></button>

  return <section ref={frameRef} className="uso-frame" aria-label="Fictional utility operations software" onContextMenu={openContext}>
    <header className="uso-top"><div className="uso-product"><span className="uso-product-icon"><Zap size={17}/></span><div><b>UTILITY OPERATIONS</b><small>Electricity service workspace</small></div></div><div className="uso-top-right"><span className="uso-synthetic"><ShieldCheck size={13}/> SIMULATION</span><Bell size={17}/><span className="uso-avatar">OP</span></div></header>
    <div className="uso-body"><nav className="uso-nav" aria-label="Simulated software sections">{tabs.map(([id, label, Icon]) => <button key={id} data-uso-context={id} className={`${tab === id ? 'active' : ''} ${guideTarget === id ? 'uso-guided-target' : ''}`} onClick={() => changeTab(id)} aria-current={tab === id ? 'page' : undefined}><Icon size={17}/><span>{label}</span>{guideTarget === id && <span className="uso-guide-arrow" aria-hidden="true">← Click here</span>}{id === 'exceptions' && hasAlert && <em>1</em>}</button>)}<div className="uso-nav-foot">TRAINING DATA<br/><b>Safe to explore</b></div></nav>
      <main className="uso-work"><div className="uso-heading"><div><span className="uso-breadcrumb">OPERATIONS / {tabs.find(x => x[0] === tab)?.[1].toUpperCase()}</span><h3>{tab === 'overview' ? 'Operations overview' : tab === 'readings' ? 'Meter readings' : tab === 'exceptions' ? 'Exception review' : 'Billing readiness'}</h3><p>{tab === 'overview' ? 'A simulated reading is moving through the utility.' : tab === 'readings' ? 'Inspect the reading received for this billing period.' : tab === 'exceptions' ? 'Investigate readings that need a person’s attention.' : 'See how review affects the simulated bill.'}</p></div><button data-uso-context="search" className="uso-search" onClick={() => explain('Find a record', 'Search is represented by this single fictional training account. Select the account or reading fields to explore the evidence.', 'search')} aria-label="Explain searching"><Search size={16}/></button></div>
        {outcomeVisible && <div className="uso-outcome" role="status"><CheckCircle2 size={18}/><div><b>{outcome.title}</b><p>{outcome.text}</p></div><span>{outcome.badge}</span></div>}

        {tab === 'overview' && <><div className="uso-summary"><button data-uso-context="readings" onClick={() => changeTab('readings')}><Gauge size={18}/><span><small>Reading status</small><b>{fixture.current === 'Not received' ? 'Not received' : 'Received'}</b></span><ArrowRight size={15}/></button><button data-uso-context="alert" className={guideTarget === 'open_alert' ? 'uso-guided-target' : ''} onClick={openAlert}><TriangleAlert size={18}/><span><small>Review queue</small><b>{hasAlert ? '1 training alert' : 'No alerts yet'}</b></span><ArrowRight size={15}/></button><button data-uso-context="billing" onClick={() => changeTab('billing')}><FileText size={18}/><span><small>Billing</small><b>{hasAlert ? 'Awaiting review' : 'Not yet checked'}</b></span><ArrowRight size={15}/></button></div><div className="uso-panel"><div className="uso-panel-heading"><div><b>Live activity</b><p>Follow this reading as it moves through the software.</p></div><Activity size={18}/></div><div className="uso-timeline"><div className="done"><CheckCircle2 size={18}/><span><b>Reading expected</b><small>Meter {fixture.meter} · {fixture.account}</small></span></div><div className={hasAlert ? 'active' : ''}>{hasAlert ? <TriangleAlert size={18}/> : <Clock size={18}/>}<span><b>{hasAlert ? fixture.alert : 'Validation pending'}</b><small>{hasAlert ? fixture.alertDetail : 'The system will check the reading.'}</small></span></div></div>{hasAlert && <button data-uso-context="alert" className={`uso-primary ${guideTarget === 'open_alert' ? 'uso-guided-target' : ''}`} onClick={openAlert}>{guideTarget === 'open_alert' && <span className="uso-guide-arrow" aria-hidden="true">→ Click here</span>}Open the alert <ArrowRight size={15}/></button>}</div></>}

        {tab === 'readings' && <><div className="uso-account"><div className="uso-account-icon"><Gauge size={19}/></div><div><b>{fixture.account}</b><p>Meter {fixture.meter} · Fictional electricity customer</p></div><span className="uso-chip">CURRENT PERIOD</span></div><div className="uso-facts">{hotspot('previous', 'Previous reading', `${fixture.previous} kWh`)}{hotspot('current', 'New reading', fixture.current === 'Not received' ? fixture.current : `${fixture.current} kWh`)}{hotspot('usage', 'Usage', fixture.usage === 'Not available' ? fixture.usage : `${fixture.usage} kWh`)}{hotspot('average', 'Usual average', `${fixture.average} kWh`)}</div><div className="uso-panel"><div className="uso-panel-heading"><div><b>Recent electricity use</b><p>Earlier billing periods compared with this period.</p></div><button className="uso-help" onClick={() => explain('Usage chart', 'The bars show electricity use over previous billing periods. Compare the latest bar with the dashed average; a difference is a reason to investigate, not a diagnosis.', 'chart')}><CircleHelp size={15}/> Explain</button></div><div data-uso-context="chart" className="uso-chart" aria-label="Synthetic history chart"><div className="uso-chart-average"/><div className="uso-bars">{fixture.history.map((value, i) => <div key={i} className={`uso-bar ${i === fixture.history.length - 1 && scenario === 'spike' ? 'latest' : ''}`} style={{height:`${Math.max(7, value / 800 * 100)}%`}} title={`${value} kWh`}/>)}</div></div><div className="uso-chart-label"><span>Earlier periods</span><span>{scenario === 'missing' ? 'Current reading missing' : 'Current period'}</span></div></div></>}

        {tab === 'exceptions' && <><div className="uso-panel"><div className="uso-panel-heading"><div><b>Review queue</b><p>Readings that need a human review.</p></div><span className="uso-count">{hasAlert ? '1 ALERT' : '0 ALERTS'}</span></div>{hasAlert ? <button data-uso-context="alert" className="uso-alert" onClick={() => { openAlert(); explain(info.alert.title, info.alert.text, 'alert') }}><span className="uso-alert-icon"><TriangleAlert size={18}/></span><span className="uso-alert-copy"><b>{fixture.alert}</b><small>{fixture.account} · {fixture.meter}</small><small>{fixture.alertDetail}</small></span><span className="uso-chip warn">{outcomeVisible ? outcome.badge : "NEEDS REVIEW"}</span><ArrowRight size={16}/></button> : <p className="uso-empty">No alert has arrived yet. Continue the story to see what the system finds.</p>}</div>{hasAlert && <><div className="uso-account"><div className="uso-account-icon"><Gauge size={19}/></div><div><b>{fixture.account}</b><p>Meter {fixture.meter} · Fictional customer</p></div><span className="uso-chip warn">{outcomeVisible ? outcome.badge : fixture.status}</span></div><div className="uso-facts">{hotspot('previous', 'Previous reading', `${fixture.previous} kWh`)}{hotspot('current', 'New reading', fixture.current === 'Not received' ? fixture.current : `${fixture.current} kWh`)}{hotspot('usage', 'Usage', fixture.usage === 'Not available' ? fixture.usage : `${fixture.usage} kWh`)}{hotspot('average', 'Usual average', `${fixture.average} kWh`)}</div><div className="uso-panel uso-notice"><CircleHelp size={18}/><p><b>What happens next?</b><br/>A reviewer checks the available evidence and records an action. Choose a field to learn more or use the coach for help.</p><button onClick={() => changeTab('readings')}>View history <ArrowRight size={14}/></button></div></>}</>}

        {tab === 'billing' && <div className="uso-panel"><div className="uso-panel-heading"><div><b>Account billing status</b><p>Training policy for this fictional case.</p></div><FileText size={18}/></div><div data-uso-context="status" className="uso-billing"><span className="uso-account-icon"><Clock size={20}/></span><div><b>{fixture.account}</b><p>{outcomeVisible ? outcome.title : hasAlert ? 'Awaiting human review' : 'Reading checks not complete'}</p></div><span className="uso-chip warn">{outcomeVisible ? outcome.badge : 'NOT READY'}</span></div><p className="uso-note">{outcomeVisible ? outcome.text : 'The software holds this account for review in this training example. A real utility’s policy may differ.'}</p><button className="uso-help" onClick={() => explain(info.status.title, info.status.text, 'status')}><CircleHelp size={15}/> Explain billing status</button></div>}
        {selected && !onExplain && <div className="uso-inline-help" role="status"><div><b>{selected.title}</b><p>{selected.text}</p></div><button onClick={() => setSelected(null)} aria-label="Close explanation">×</button></div>}
        <p className="uso-footnote">Fictional training interface · {mode === 'guided' ? 'Guided example' : 'Practice example'} · No real account or bill is affected.</p>
      </main>
    </div>
    {contextMenu && <div className="uso-context-menu" role="menu" aria-label="Object actions" style={{ left: contextMenu.x, top: contextMenu.y }} onPointerDown={(event) => event.stopPropagation()}><button role="menuitem" autoFocus onClick={() => { const id = contextMenu.id; setContextMenu(null); explain(info[id].title, info[id].text, id) }}><CircleHelp size={16}/> Explain this</button></div>}
  </section>
}
