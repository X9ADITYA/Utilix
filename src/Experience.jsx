import {transferCaseToCycle} from './cycleEngine.js'
import LearningLessons from './LearningLessons.jsx'
import {readProgress, writeProgress} from './progressSync.js'
import OperationsSandbox from './OperationsSandbox.jsx'
import React, { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { ArrowRight, ArrowLeft, BookOpen, Check, CheckCircle2, ChevronRight, CircleHelp, ClipboardCheck, Compass, GraduationCap, Home, Info, LayoutDashboard, Lightbulb, MessageCircle, Play, RotateCcw, ShieldCheck, Sparkles, SquareArrowOutUpRight, PanelLeftClose, PanelLeftOpen, Zap } from 'lucide-react'
import logo from '../assets/utilix_logo.png'
import world from '../assets/utility_world.png'
import robot from '../assets/utilix_coach.png'
import manager from '../assets/operations_colleague.png'
import managerThinking from '../assets/operations_colleague_thinking.png'
import UtilitySoftware from './UtilitySoftware.jsx'
import FloatingCoach from './FloatingCoach.jsx'
import KnowledgeHub from './KnowledgeHub.jsx'
import AskPage from './AskPage.jsx'
import ManagerCases from './ManagerCases.jsx'
import { AuthGate, authEnabled, logout, getCurrentUserId } from './Auth.jsx'
import {coachUrl, streamlitUrl, hostedPreview} from './runtime.js'
import {coachFetch} from './coachClient.js'
import './experience.css'

const configured = streamlitUrl || ''
const base = configured.replace(/\/$/, '').replace(/\/Simulator(?:\?.*)?$/, '')
const workspaceUrl = `${base}/Simulator?embed=true`
const menu = [
  ['home', Home, 'My learning'], ['modules', GraduationCap, 'Learning modules'],
  ['simulator', LayoutDashboard, 'Simulator'], ['knowledge', BookOpen, 'Knowledge hub'],
  ['ask', MessageCircle, 'Ask Utilix'],
]
const stages = ['A reading arrives', 'Open the alert', 'Inspect the evidence', 'Watch the decision', 'Your assessment', 'Review feedback']
const actions = ['Hold and verify the reading', 'Use the reading for billing now', 'Conclude that the customer committed theft']
const messages = [
  'Hi, I’m Asha. This is the utility software my team uses. A reading has arrived—let’s follow it together.',
  'There’s a new alert. Please open it in the software so we can see why it needs attention.',
  'I compare the current reading with its history and check the meter and dates. A spike can be genuine, so it is not a diagnosis.',
  'With the evidence we have, I would hold this account and request verification. That keeps an unexplained value from reaching this simulated billing run.',
  'Now try a different situation yourself. The next meter reading is missing. What would you do, and why?',
  'Compare your choice with the evidence and the possible customer impact. You can go back and try another decision.',
]

function Sidebar({ view, navigate }) {
  return <aside className="ux-sidebar"><div className="ux-brand"><div className="ux-brand-mark"><img src={logo} alt="Utilix"/></div><span>Empowering Minds. Mastering Utilities.</span></div><div className="ux-caption">YOUR LEARNING WORKSPACE</div><nav aria-label="Main navigation">{menu.map(([id, Icon, title]) => <button key={id} aria-label={title} aria-current={(view === id || (id === 'modules' && view === 'shadow') || (id === 'simulator' && (view === 'workspace' || view === 'cases'))) ? "page" : undefined} className={`ux-nav ${(view === id || (id === 'modules' && view === 'shadow') || (id === 'simulator' && (view === 'workspace' || view === 'cases'))) ? 'active' : ''}`} onClick={() => navigate(id)}><Icon size={20}/><span>{title}</span>{view === id && <ChevronRight className="ux-nav-arrow" size={16}/>}</button>)}</nav>{authEnabled&&<button className="ux-nav" onClick={logout}>Sign out</button>}<div className="ux-sidebar-bottom"><div className="ux-mini-icon"><ShieldCheck size={19}/></div><div><b>Practice safely</b><p>All cases and customer details are fictional.</p></div></div></aside>
}

function Progress({ step, answered, visitedSimulator, navigate }) {
  const items = [ ['Meet your team', step > 0], ['Shadow an investigation', step >= 4], ['Make your decision', answered], ['Enter the simulator', visitedSimulator] ]
  const done = items.filter(([, value]) => value).length
  return <section className="ux-card ux-progress"><div className="ux-card-heading"><div><div className="ux-section-kicker">YOUR JOURNEY</div><h2>Little steps, real skills.</h2></div><div className="ux-icon-circle"><GraduationCap size={20}/></div></div><p>Follow the story at your own pace. No utility experience needed.</p><div className="ux-progress-line"><div style={{width:`${done / items.length * 100}%`}}/></div><div className="ux-progress-count">{done} of {items.length} learning steps</div><div className="ux-progress-list">{items.map(([label, value]) => <div key={label}><span className={value ? 'ux-check done' : 'ux-check'}>{value && <Check size={13}/>}</span><span>{label}</span></div>)}</div><button className="ux-text-button" onClick={() => navigate('modules')}>View your learning path <ArrowRight size={16}/></button><small>Progress syncs to your signed-in account when online; it does not measure mastery.</small></section>
}

function HomePage({ step, answered, visitedSimulator, navigate }) {
  return <div className="ux-page ux-home"><div className="ux-topbar"><div><span className="ux-kicker"><Sparkles size={15}/> LEARN BY DOING</span><div className="ux-small-title">Your utility learning journey</div></div><button className="ux-icon-button" aria-label="Help and guidance" onClick={() => navigate('ask')}><CircleHelp size={21}/></button></div><div className="ux-home-grid"><div className="ux-home-main"><section className="ux-hero"><div className="ux-hero-copy"><div className="ux-pill"><GraduationCap size={17}/> Welcome to Utilix</div><h1>Your first shift<br/><span>starts here.</span></h1><p>Step into a utility team, learn how the work fits together, and practise decisions with guidance along the way.</p><button className="ux-primary" onClick={() => navigate('shadow')}>Begin your first shift <ArrowRight size={19}/></button><span className="ux-hero-note"><ShieldCheck size={15}/> A safe, fictional learning environment</span></div><img className="ux-world" src={world} alt="A fictional community connected to electricity infrastructure"/></section><section className="ux-workflow" aria-label="The learning journey"><div><span className="ux-flow-icon"><BookOpen size={21}/></span><p><b>Understand</b><small>Meet your team</small></p></div><ChevronRight size={20}/><div><span className="ux-flow-icon"><Play size={21}/></span><p><b>Shadow</b><small>Watch a real-work example</small></p></div><ChevronRight size={20}/><div><span className="ux-flow-icon"><ClipboardCheck size={21}/></span><p><b>Try it</b><small>Make your own decision</small></p></div><ChevronRight size={20}/><div><span className="ux-flow-icon"><LayoutDashboard size={21}/></span><p><b>Explore</b><small>Enter the simulator</small></p></div></section><section className="ux-first-case"><div className="ux-case-icon"><Zap size={28}/></div><div className="ux-case-copy"><span className="ux-label">YOUR FIRST LEARNING EXPERIENCE</span><h2>Why is this reading so high?</h2><p>A customer’s electricity usage looks different from usual. Follow an operations manager as she investigates what happened and why it matters.</p><div className="ux-case-tags"><span>Guided story</span><span>Beginner friendly</span><span>Practice choices</span></div></div><button className="ux-secondary" onClick={() => navigate('shadow')}>Explore the story <ArrowRight size={17}/></button></section><section className="ux-start"><div className="ux-section-kicker">START WITH THE BASICS</div><h2>First, let’s make sense of the work.</h2><div className="ux-three-cards"><article><span className="ux-card-emoji"><Zap size={20}/></span><h3>What is a utility?</h3><p>A company that supplies electricity to customers and uses meter readings to prepare bills.</p></article><article><span className="ux-card-emoji"><Compass size={20}/></span><h3>What will I do?</h3><p>Learn to investigate information that needs a closer look before it reaches billing.</p></article><article><span className="ux-card-emoji"><Sparkles size={20}/></span><h3>Will I get help?</h3><p>Yes. Meet a manager, ask questions and get hints as you practise.</p></article></div></section></div><aside className="ux-home-side"><Progress step={step} answered={answered} visitedSimulator={visitedSimulator} navigate={navigate}/><section className="ux-card ux-coach-card"><div className="ux-coach-heading"><img src={robot} alt=""/><div><h2>Meet Utilix</h2><p>Your learning companion</p></div></div><div className="ux-coach-bubble">“New to utilities? I’m here to help you understand the work, one step at a time.”</div><button onClick={() => navigate('ask')}><MessageCircle size={17}/> Ask a question <ArrowRight size={16}/></button><button onClick={() => navigate('knowledge')}><BookOpen size={17}/> Explore a topic <ArrowRight size={16}/></button></section></aside></div></div>
}

function ModulesPage({ navigate, step, answered, reviewedCases }) {
  return <div className="ux-page modules-page">
    <div className="ux-breadcrumb"><button onClick={()=>navigate('home')}>My learning</button><ChevronRight size={15}/><span>Learning modules</span></div>
    <header className="modules-header"><div><span className="ux-kicker"><GraduationCap size={16}/> YOUR LEARNING PATH</span><h1>Learn the work, step by step.</h1><p>Start with a guided story, practise a decision, then explore the software on your own.</p></div></header>
    <section className="module-feature"><div className="module-number">01</div><div className="module-content"><div className="module-meta"><span>BEGINNER · GUIDED MODULE</span><span>{answered ? 'Assessment completed' : step > 0 ? 'In progress' : 'Ready to start'}</span></div><h2>Investigate a meter reading</h2><p>Meet Asha, a digital operations manager, and follow a high-usage alert from the reading through investigation. Then decide what to do when a different reading is missing.</p><div className="module-outcomes"><span><Check size={15}/> Understand meter-to-bill</span><span><Check size={15}/> Investigate an alert</span><span><Check size={15}/> Practise a decision</span></div><button className="ux-primary" onClick={()=>navigate('shadow')}>{step > 0 ? 'Continue module' : 'Start module'} <ArrowRight size={17}/></button></div></section>
    <section className="modules-next"><div><span className="ux-section-kicker">START WITH THE BASICS</span><h2>Four foundation lessons</h2><p>Learn the workflow, decisions and billing, then check your understanding.</p></div><button className="ux-primary" onClick={()=>navigate('lessons')}>Open foundation lessons <ArrowRight size={17}/></button></section><section className="modules-next"><div><span className="ux-section-kicker">PRACTISE AS AN OPERATIONS MANAGER</span><h2>10 interactive manager cases</h2><p>{reviewedCases.length} of 10 cases reviewed. Investigate alerts, explain your reasoning and see the consequences.</p></div><button className="ux-primary" onClick={()=>navigate('cases')}>Explore the cases <ArrowRight size={17}/></button></section><section className="modules-next"><div><span className="ux-section-kicker">EXPLORE AFTER LEARNING</span><h2>Try the software yourself</h2><p>Run a reading cycle, investigate flagged accounts and explore the fictional operations workspace.</p></div><button className="ux-secondary" onClick={()=>navigate('simulator')}>Open simulator <ArrowRight size={17}/></button></section>
  </div>
}

function DecisionImpact({ scenario, choice }) {
  const isMissing = scenario === 'missing'
  if (choice === null) return <div className="decision-impact"><b>How to assess your response</b><p>Ask whether your action uses evidence, avoids treating an unknown as a fact, and protects the customer while the team checks the reading. Your written answer is not automatically graded.</p></div>
  const rows = isMissing ? [
    ['Customer', 'The bill may be delayed while the missing reading is checked; this avoids billing an unverified zero.'],
    ['Utility', 'Billing is delayed for this account, so a follow-up is needed to prevent a later backlog.'],
    ['Next handoff', 'Check the source or communication link, then arrange a re-read if needed. Use an estimate only if the fictional policy permits it.'],
  ] : [
    ['Customer', 'The account is held while staff verify the high usage; this may delay the bill.'],
    ['Utility', 'The team spends time checking the reading now rather than risking a later correction.'],
    ['Next handoff', 'Compare the account and reading history, then request a field check if evidence is still insufficient.'],
  ]
  if (choice === 1) {
    if (isMissing) {
      rows[0][1] = 'The customer could receive an understated bill now and a larger catch-up bill when a real reading arrives.'
      rows[1][1] = 'An understated bill can delay revenue and create correction work. The amount is not a confirmed loss.'
      rows[2][1] = 'Recover or verify the missing reading; do not turn missing data into a confirmed zero.'
    } else {
      rows[0][1] = 'An unsupported theft accusation could damage trust and trigger an unnecessary complaint.'
      rows[1][1] = 'Staff may spend time investigating the wrong cause while the reading and bill remain unresolved.'
      rows[2][1] = 'Withdraw the unsupported conclusion and compare the meter, account and reading history.'
    }
  } else if (choice === 2) {
    if (isMissing) {
      rows[0][1] = 'An unsupported theft accusation can harm the customer relationship while the cause remains unknown.'
      rows[1][1] = 'The utility may divert staff from recovering the missing data and delay billing.'
      rows[2][1] = 'Check the reading source and communications; request a re-read when appropriate.'
    } else {
      rows[0][1] = 'Replacing a correct high reading with a lower value could understate the bill and lead to a catch-up charge.'
      rows[1][1] = 'The utility may bill too little now and incur re-billing or correction work later.'
      rows[2][1] = 'Keep the original reading, check the evidence, and change it only when justified and authorized.'
    }
  }
  return <section className="decision-impact" aria-label="Decision consequences"><b>Follow the consequence</b><div className="decision-impact-rows">{rows.map(([label,text])=><div key={label}><strong>{label}</strong><span>{text}</span></div>)}</div>{((isMissing && choice===1)||(!isMissing && choice===2)) && <div className="decision-impact-example"><b>Illustrative billing comparison</b><p>{isMissing?'If actual use later turns out to be 195 kWh, a zero-usage charge would be ₹0 instead of ₹1,950.':'If 744 kWh is verified but it is replaced with 240 kWh, the usage charge would be ₹2,400 instead of ₹7,440 — a ₹5,040 difference.'}</p><small>Teaching example: flat ₹10/kWh, no fixed charges or taxes. {isMissing?'195 kWh is the historical average, not a known actual reading.':'The high reading is not yet verified; the comparison is hypothetical.'} This is not a real bill or confirmed loss.</small></div>}</section>
}

function ShadowPage({ step, setStep, choice, setChoice, reason, setReason, answered, setAnswered, navigate, openedAlert, setOpenedAlert, viewedHistory, setViewedHistory, guidedChoice, setGuidedChoice, guidedReason, setGuidedReason, fieldPhase, setFieldPhase, billingViewed, setBillingViewed }) {
  const [selection, setSelection] = useState(null)
  const [softwareTab, setSoftwareTab] = useState('overview')
  const [showRequest, setShowRequest] = useState(null)
  const [hint, setHint] = useState(false)
  const [feedback, setFeedback] = useState(null)
  const [pending, setPending] = useState(false)
  const [feedbackAttempt, setFeedbackAttempt] = useState(0)
  const isAssessment = step >= 4
  useEffect(() => { setSelection(null) }, [isAssessment])
  const assessmentOptions = [
    'Hold the account and request or investigate the missing reading',
    'Enter zero usage and send the bill without checking',
    'Conclude that the customer committed theft',
  ]
  const next = () => { setHint(false); setStep(Math.min(5, step + 1)) }
  useEffect(() => {
    if (step !== 3 && step !== 5) return undefined
    const explanation = (step === 3 ? guidedReason : reason).trim()
    if (!explanation) { setFeedback(null); setPending(false); return undefined }
    const controller = new AbortController()
    let active = true
    setFeedback(null); setPending(true)
    const scenario = step === 3 ? 'investigate_spike' : 'missing_reading'
    const selectedChoice = step === 3 ? ['compare','theft','change'][guidedChoice] : choice === null ? 'written' : ['reread','zero','theft'][choice]
    const endpoint = coachUrl
    if (!endpoint) { setFeedback({answer:'Personalized AI feedback is unavailable in the hosted preview. Use the evidence and consequences above to review your answer.',provider:'unavailable',used_llm:false}); setPending(false); return undefined }
    coachFetch({kind:'assessment', scenario, choice:selectedChoice, explanation:explanation.slice(0,600)},controller.signal)
      .then(response=>{if(!response.ok) throw new Error('Feedback unavailable');return response.json()})
      .then(result=>{if(active) setFeedback({answer:result.answer, provider:result.provider || (result.used_llm ? 'hosted AI' : 'local guidance'), used_llm:result.used_llm})})
      .catch(()=>{if(active) setFeedback({answer:'Feedback on your explanation is unavailable. Check the coach service and try again.', provider:'unavailable', used_llm:false})})
      .finally(()=>{if(active) setPending(false)})
    return ()=>{active=false;controller.abort()}
  }, [step, guidedReason, reason, guidedChoice, choice, feedbackAttempt])
  const feedbackPanel = explanation => explanation.trim() ? <div className="story-ai-feedback" aria-live="polite"><b>Feedback on your reasoning</b>{pending?<p>Reading your explanation…</p>:feedback?<div className="story-coach-answer"><p style={{whiteSpace:'pre-wrap'}}>{feedback.answer}</p><small>Response: {feedback.provider}. {feedback.used_llm?'Check it against the evidence.':'Local guidance does not grade your full reasoning.'}</small>{feedback.provider==='unavailable'&&<button className="ux-text-button" onClick={()=>setFeedbackAttempt(n=>n+1)}>Try again</button>}</div>:null}</div> : <p className="story-feedback-note">Add an optional explanation if you would like feedback on your reasoning.</p>
  const assess = () => { setAnswered(true); setFeedback(null); next() }
  return <div className="ux-page ux-shadow story-first">
    <div className="ux-breadcrumb"><button onClick={()=>navigate('home')}>My learning</button><ChevronRight size={15}/><span>Shadow an investigation</span></div>
    <header className="story-header"><div><span className="ux-kicker"><GraduationCap size={16}/> YOUR FIRST SHIFT · GUIDED MODULE</span><h1>What happens when a reading looks unusual?</h1><p>Follow Asha in the software, then investigate a different situation yourself.</p></div><span className="story-step-count">{step+1} / {stages.length}</span></header>
    <div className="ux-shadow-steps story-steps">{stages.map((label,i)=><div key={label} className={i===step?'current':i<step?'complete':''}><span>{i<step?<Check size={15}/>:i+1}</span><b>{label}</b></div>)}</div>
    <div className="story-stage">
      <div className="story-screen"><div className="story-screen-header"><div><span className="ux-section-kicker">SIMULATED UTILITY SOFTWARE</span><h2>{step>=4?'Assessment · a different reading':'Shadow Asha at her desk'}</h2></div><span className="story-sim-tag">FICTIONAL DATA</span></div>
        <p className="story-screen-instruction">{step===1?'A new alert has appeared. Open the alert in the software below.':step>=4?'Explore the missing-reading alert and use its evidence to make your decision.':'Explore the software. Right-click an item or use its Explain button to ask the robot coach.'}</p>
        <UtilitySoftware stage={step===0?0:step===1?1:step===2?2:step===3?3:step===4?2:3} scenario={step>=4?'missing':'spike'} decision={step>=5?(choice===null?'written':['hold','zero','theft'][choice]):step===3?(guidedChoice===0&&fieldPhase>=2?'verified':['hold','theft','change'][guidedChoice]):'hold'} mode="guided" showRequest={showRequest} onTabChange={tab=>{setSoftwareTab(tab);setSelection(null)}} guideTarget={step===1&&!openedAlert?"open_alert":step===2&&!viewedHistory?"readings":undefined} onExplain={setSelection} onEvent={event=>{if(event==='open_alert')setOpenedAlert(true);if(event==='nav:readings')setViewedHistory(true);if(event==='nav:billing'&&step===3&&fieldPhase>=2)setBillingViewed(true)}} />
      </div>
      <div className="story-dialogue"><div className="story-asha"><img src={(step===1||step===2||step===4)?managerThinking:manager} alt="Asha, a fictional utility operations manager"/><div><small>YOUR COLLEAGUE · OPERATIONS</small><b>Asha</b></div></div><div className="story-speech"><span>ASHA SAYS</span><p>“{step===3?(guidedChoice===0?(fieldPhase===0?'Good instinct. Let’s request verification before this reaches billing.':fieldPhase===1?'The field team has the request. Let’s wait for their result.':'The field re-read matches the reported register, and the account notes explain the increase. Let’s check billing readiness.'):guidedChoice===1?'Let’s pause. A spike by itself does not tell us that theft happened.':'Let’s pause before changing the reading. We need evidence that it is wrong.'):messages[step]}”</p></div></div>
    <div className="story-below">
      <main className="story-action-panel"><div className="ux-story-label"><span>{step>=4?'YOUR ASSESSMENT':'SHADOWING ASHA'}</span><b>Step {step+1} of {stages.length}</b></div>
        {step===0 && <><h2>Start at the operations desk</h2><p>A meter records a running total of electricity used. The difference between the previous and current reading is the usage that may be used to prepare a bill.</p><div className="ux-explainer"><Info size={18}/><p>For this fictional customer, 8,844 − 8,100 = <b>744 kWh</b> used during the period.</p></div></>}
        {step===1 && <><h2>Something needs attention</h2><p>The software compared this reading with earlier use. Find and open the highlighted alert in the software. An alert is a request to investigate—not proof of a fault.</p>{openedAlert&&<p className="story-success">✓ You opened the alert. Next, check the evidence with Asha.</p>}</>}
        {step===2 && <><h2>What should Asha check first?</h2><p>Use <b>View history</b> or <b>Meter readings</b> in the software to inspect the readings and past usage. Then pick the strongest first step; Asha will explain her reasoning next.</p>{viewedHistory&&<p className="story-success">✓ You opened the meter history.</p>}<fieldset className="ux-choices"><legend>Choose a first check</legend>{['Compare the reading, meter and past usage','Assume the customer committed theft','Change the reading immediately'].map((text,i)=><label key={text} className={guidedChoice===i?'selected':''}><input type="radio" name="guided-check" checked={guidedChoice===i} onChange={()=>{setGuidedChoice(i);setFieldPhase(0);setBillingViewed(false)}}/><span>{text}</span></label>)}</fieldset><label className="ux-label-input" htmlFor="guided-reason">Explain your thinking <small>optional</small></label><textarea id="guided-reason" value={guidedReason} onChange={e=>setGuidedReason(e.target.value)} maxLength={600} placeholder="Why would you choose this first?"/></>}
        {step===3 && <><h2>See what your choice could lead to</h2><div className={`ux-result ${guidedChoice===0?'good':'careful'}`}><b>{['You chose to check the evidence','You assumed theft','You chose to change the reading'][guidedChoice]}</b><p>{['Comparing the meter, reading and history helps the team identify what needs verification before billing.','The spike alone does not establish theft. An unsupported accusation could harm customer trust and distract the team from finding the real cause.','Changing a reading without verification could replace a correct value and lead to an inaccurate bill or a later correction.'][guidedChoice]}</p></div>{guidedReason.trim()&&<div className="ux-your-answer"><b>Your explanation</b><p>{guidedReason}</p><small>Your written reasoning is saved for this practice session; it is not automatically graded.</small></div>}<div className="ux-explainer"><Lightbulb size={18}/><div><b>Asha’s approach</b><p>Compare the readings and history first. With the evidence available here, Asha holds the account for verification; a genuine change in use is also possible. A field technician can help if the evidence does not settle the issue.</p></div></div><DecisionImpact scenario="spike" choice={guidedChoice}/>{guidedChoice===0&&<div className="ux-explainer" role="status"><div><b>Follow the handoff</b>{fieldPhase===0?<><p>Asha asks for a field re-read because the cause is still uncertain. This is one possible path, not a rule for every spike.</p><button className="ux-secondary" onClick={()=>setFieldPhase(1)}>Request a simulated re-read <ArrowRight size={15}/></button></>:fieldPhase===1?<><p>Work order sent to the fictional field team. No actual technician was dispatched.</p><button className="ux-secondary" onClick={()=>setFieldPhase(2)}>Receive the field result <ArrowRight size={15}/></button></>:<><p>The re-read confirms <b>8,844 kWh</b>. An account note reports newly installed equipment. Together, these facts support the high reading in this fictional case.</p><p>{billingViewed?'✓ You checked billing readiness.':'Select Billing in the simulated software to see the handoff.'}</p></>}</div></div>}{feedbackPanel(guidedReason)}{guidedChoice!==0&&<button className="ux-secondary" onClick={()=>setStep(2)}><ArrowLeft size={16}/> Reconsider your decision</button>}</>}
        {step===4 && <><h2>A new situation: the reading never arrived</h2><p>The next account has no reading for this period. A missing reading is not the same as a confirmed zero-use reading. What would you do before billing?</p><fieldset className="ux-choices"><legend>Choose a next step (optional if you write your own)</legend>{assessmentOptions.map((text,i)=><label key={text} className={choice===i?'selected':''}><input type="radio" name="assessment" checked={choice===i} onChange={()=>setChoice(i)}/><span>{text}</span></label>)}</fieldset><label className="ux-label-input" htmlFor="shadow-reason">Explain your thinking <small>optional when you choose an option; or answer in your own words</small></label><textarea id="shadow-reason" value={reason} onChange={e=>setReason(e.target.value)} maxLength={600} placeholder="What would you check, and why?"/><div className="ux-hint-row"><button className="ux-text-button" onClick={()=>setHint(!hint)}><Lightbulb size={17}/>{hint?'Hide hint':'Show a hint'}</button>{hint&&<p>Think about the difference between no data and a valid reading showing no use.</p>}</div></>}
        {step===5 && <><h2>Review your decision</h2><div className={`ux-result ${choice===0?'good':'careful'}`}><b>{choice===null?'Reflect on your approach':choice===0?'A reasonable next step':'Look at the evidence again'}</b><p>{choice===null?'Your written answer has not been automatically graded. Compare it with the evidence: a missing value is not a confirmed zero, and the team needs a reading or an approved estimate.':choice===0?'Holding the account and finding the missing reading protects the customer from billing based on an assumed zero. An approved estimate may be another route under the simulated policy.':choice===1?'No reading does not establish zero usage. Billing zero without evidence may underbill the customer and require a later correction.':'Missing data alone is not proof of theft. An unsupported accusation can harm the customer and distract from checking the meter or communications.'}</p></div><DecisionImpact scenario="missing" choice={choice}/>{choice!==0&&<button className="ux-secondary" onClick={()=>{setStep(4);setFeedback(null)}}><ArrowLeft size={16}/> Reconsider your decision</button>}{reason.trim()&&<div className="ux-your-answer"><b>Your explanation</b><p>{reason}</p><small>Your written response is not automatically graded.</small></div>}{feedbackPanel(reason)}<div className="ux-next-box"><div><b>Explore the software yourself</b><p>Your assessment is practice; the simulator has a separate workspace and does not submit this decision.</p></div><button className="ux-primary" onClick={()=>navigate('cases')}>Explore manager cases <ArrowRight size={18}/></button></div></>}
        <div className="ux-story-footer">{step>0&&<button className="ux-text-button" onClick={()=>setStep(step-1)}><ArrowLeft size={16}/> Previous</button>}{step<4&&<button className="ux-primary" disabled={(step===1&&!openedAlert)||(step===2&&(!viewedHistory||guidedChoice===null))||(step===3&&(guidedChoice!==0||fieldPhase<2||!billingViewed))} onClick={next}>{step===1&&!openedAlert?'Open the highlighted alert':step===2&&!viewedHistory?'Open meter history':step===2&&guidedChoice===null?'Choose a first check':step===3&&guidedChoice!==0?'Reconsider before continuing':step===3&&fieldPhase<2?'Follow the field handoff':step===3&&!billingViewed?'Check billing readiness':'Continue'} <ArrowRight size={17}/></button>}{step===4&&<button className="ux-primary" disabled={choice===null&&!reason.trim()} onClick={assess}>See feedback <ArrowRight size={17}/></button>}{step===5&&<button className="ux-text-button" onClick={()=>{setStep(0);setChoice(null);setReason('');setAnswered(false);setOpenedAlert(false);setViewedHistory(false);setGuidedChoice(null);setGuidedReason('');setFieldPhase(0);setBillingViewed(false);setFeedback(null)}}><RotateCcw size={16}/> Try again</button>}</div>
      </main>
      
    </div>
    </div>
    <FloatingCoach onShow={target=>setShowRequest({target})} selection={selection} scenario={step>=4?'missing_reading':'usage_spike'} context={{tab:softwareTab,target:selection?.target || null,stage:step===0?0:step===1?1:step===2?2:step===3?3:step===4?2:3,mode:'guided',fieldVerified:step===3&&guidedChoice===0&&fieldPhase>=2}}/><p className="story-fiction-note">Asha, the accounts and the software are fictional. Actual utility roles and policies vary.</p>
  </div>
}

function App() {
  const progressKey = `utilix-learning-v1:${getCurrentUserId()}`
  const [saved] = useState(() => { try { const data=JSON.parse(localStorage.getItem(progressKey) || '{}'); return data && typeof data==='object' ? data : {} } catch { return {} } })
  const [view, setView] = useState('home')
  const [sidebarHidden, setSidebarHidden] = useState(false)
  const [step, setStep] = useState(Number.isInteger(saved.step) && saved.step >= 0 && saved.step <= 5 ? saved.step : 0)
  const [choice, setChoice] = useState([0,1,2].includes(saved.choice) ? saved.choice : null)
  const [reason, setReason] = useState(typeof saved.reason==='string' ? saved.reason.slice(0,600) : '')
  const [answered, setAnswered] = useState(saved.answered === true)
  const [openedAlert, setOpenedAlert] = useState(saved.openedAlert === true)
  const [viewedHistory, setViewedHistory] = useState(saved.viewedHistory === true)
  const [guidedChoice, setGuidedChoice] = useState([0,1,2].includes(saved.guidedChoice) ? saved.guidedChoice : null)
  const [guidedReason, setGuidedReason] = useState(typeof saved.guidedReason==='string' ? saved.guidedReason.slice(0,600) : '')
  const [fieldPhase, setFieldPhase] = useState([0,1,2].includes(saved.fieldPhase) ? saved.fieldPhase : 0)
  const [billingViewed, setBillingViewed] = useState(saved.billingViewed === true)
  const [reviewedCases, setReviewedCases] = useState(Array.isArray(saved.reviewedCases) ? saved.reviewedCases.filter(x=>typeof x==='string').slice(0,10) : [])
  const [loaded, setLoaded] = useState({ simulator:saved.visitedSimulator===true, knowledge:false, ask:false })
  const [world, setWorld] = useState(saved.world && typeof saved.world==='object' ? saved.world : {version:1,cases:{},events:[]})
  const [caseId, setCaseId] = useState(null)
  const [syncStatus,setSyncStatus] = useState(authEnabled ? 'loading' : 'local')
  useEffect(()=>{if(!authEnabled)return;let active=true;readProgress(getCurrentUserId()).then(remote=>{if(!active)return;if(remote && (remote.modifiedAt||0)>(saved.modifiedAt||0)){
    setStep(Number.isInteger(remote.step)&&remote.step>=0&&remote.step<=5?remote.step:0);setChoice([0,1,2].includes(remote.choice)?remote.choice:null);setReason(typeof remote.reason==='string'?remote.reason.slice(0,600):'');setAnswered(remote.answered===true);setOpenedAlert(remote.openedAlert===true);setViewedHistory(remote.viewedHistory===true);setGuidedChoice([0,1,2].includes(remote.guidedChoice)?remote.guidedChoice:null);setGuidedReason(typeof remote.guidedReason==='string'?remote.guidedReason.slice(0,600):'');setFieldPhase([0,1,2].includes(remote.fieldPhase)?remote.fieldPhase:0);setBillingViewed(remote.billingViewed===true);setReviewedCases(Array.isArray(remote.reviewedCases)?remote.reviewedCases.filter(x=>typeof x==='string').slice(0,10):[]);setLoaded(x=>({...x,simulator:remote.visitedSimulator===true}));if(remote.world&&typeof remote.world==='object')setWorld(remote.world)
  }setSyncStatus('ready')}).catch(()=>{if(active)setSyncStatus('offline')});return()=>{active=false}},[])
  useEffect(()=>{if(syncStatus==='loading')return;const data={step,choice,reason,answered,openedAlert,viewedHistory,guidedChoice,guidedReason,fieldPhase,billingViewed,reviewedCases,visitedSimulator:loaded.simulator,world,modifiedAt:Date.now()};try{localStorage.setItem(progressKey,JSON.stringify(data))}catch{};if(syncStatus!=='ready')return;const timer=setTimeout(()=>writeProgress(getCurrentUserId(),data).catch(()=>setSyncStatus('offline')),1200);return()=>clearTimeout(timer)},[progressKey,step,choice,reason,answered,openedAlert,viewedHistory,guidedChoice,guidedReason,fieldPhase,billingViewed,reviewedCases,loaded.simulator,world,syncStatus])
  const [simStage, setSimStage] = useState(0)
  const [simScenario, setSimScenario] = useState('spike')
  const [simSelection, setSimSelection] = useState(null)
  const [knowledgeSelection, setKnowledgeSelection] = useState(null)
  const [simTab, setSimTab] = useState('overview')
  const [simShowRequest, setSimShowRequest] = useState(null)
  const [advancedLoaded, setAdvancedLoaded] = useState(false)
  const navigate = (next, requestedCase = null) => { if(next==='cases') setCaseId(requestedCase); setView(next); if (['simulator','knowledge','ask'].includes(next)) setLoaded(prev=>({...prev,[next]:true})); window.scrollTo(0,0) }
  if(syncStatus==='loading')return <div className="auth-loading">Opening your saved learning progress…</div>
  return <div className={`ux-shell ${sidebarHidden ? 'ux-shell-sidebar-hidden' : ''}`}><button className="ux-sidebar-toggle" type="button" aria-label={sidebarHidden?'Show sidebar':'Hide sidebar'} aria-expanded={!sidebarHidden} title={sidebarHidden?'Show sidebar':'Hide sidebar'} onClick={()=>setSidebarHidden(v=>!v)}>{sidebarHidden?<PanelLeftOpen size={19}/>:<PanelLeftClose size={19}/>}</button>{!sidebarHidden&&<Sidebar view={view} navigate={navigate}/>}<div className="ux-content">
    {syncStatus==='offline'&&<div className="hosted-preview-notice" role="status">Progress is currently saved only on this browser. Cloud sync is unavailable; reload to retry.</div>}
    {hostedPreview&&<div className="hosted-preview-notice" role="status"><b>Free hosted preview</b> · Learning content and the sample simulator work here. AI chat, personalized feedback and the full Python workspace are not connected yet.</div>}
    {view==='home'&&<HomePage step={step} answered={answered} visitedSimulator={loaded.simulator} navigate={navigate}/>}
    {view==='modules'&&<ModulesPage step={step} answered={answered} reviewedCases={reviewedCases} navigate={navigate}/>}
    {view==='lessons'&&<LearningLessons world={world} onWorldChange={setWorld} navigate={navigate}/>}
    {view==='knowledge'&&<><KnowledgeHub navigate={navigate} onExplainSelection={setKnowledgeSelection}/><FloatingCoach scenario="knowledge" context={{topic:knowledgeSelection?.topic || null}} selectionRequest={knowledgeSelection}/></>}
    {view==='ask'&&<AskPage navigate={navigate}/>}
    {view==='cases'&&<ManagerCases navigate={navigate} initialId={caseId} reviewedCases={reviewedCases} onReviewed={id=>setReviewedCases(previous=>previous.includes(id)?previous:[...previous,id])} onApplyToCycle={(id,choice,reason)=>{const result=transferCaseToCycle(world,id,choice,reason);if(result.error)return result.error;setWorld(result.world);return 'Hold transferred. Open Simulator → reading cycle → Billing to see the effect.'}}/>}
    {view==='shadow'&&<ShadowPage {...{step,setStep,choice,setChoice,reason,setReason,answered,setAnswered,navigate,openedAlert,setOpenedAlert,viewedHistory,setViewedHistory,guidedChoice,setGuidedChoice,guidedReason,setGuidedReason,fieldPhase,setFieldPhase,billingViewed,setBillingViewed}}/>}
    {view==='simulator'&&<OperationsSandbox world={world} onWorldChange={setWorld} navigate={navigate} onOpenCase={id=>navigate('cases',id)}/>}
    {advancedLoaded&&<div className="ux-embedded" hidden={view!=='workspace'}><button className="ux-text-button" onClick={()=>navigate('simulator')}><ArrowLeft size={16}/> Back to simulator</button><header className="ux-embedded-header"><div><span className="ux-section-kicker">STREAMLIT · SEPARATE SESSION</span><h1>Full operations workspace</h1></div><a href={`${base}/Simulator`} target="_blank" rel="noreferrer">Open in a new tab <SquareArrowOutUpRight size={15}/></a></header><p className="ux-embed-note">Choose a mission here to prepare a synthetic cycle. This workspace does not inherit actions from the sample above.</p><iframe src={workspaceUrl} title="Full operations workspace" allow="clipboard-write"/></div>}

  </div></div>
}

createRoot(document.getElementById('experience-root')).render(<AuthGate><App/></AuthGate>)
