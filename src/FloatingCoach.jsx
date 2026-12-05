import React, { useEffect, useRef, useState } from 'react'
import { GripHorizontal, Send, X } from 'lucide-react'
import robot from '../assets/utilix_coach.png'
import './floating-coach.css'
import {coachUrl} from './runtime.js'
import {coachFetch} from './coachClient.js'

export default function FloatingCoach({ selection, scenario = 'usage_spike', context = {}, onShow, selectionRequest }) {
  const [open, setOpen] = useState(false)
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState([])
  const [waiting, setWaiting] = useState(false)
  const [elapsed, setElapsed] = useState(0)
  const request = useRef(0)
  const messageList = useRef(null)
  const panelRef = useRef(null)
  const [position, setPosition] = useState(() => ({ x: Math.max(8, window.innerWidth - 84), y: Math.max(8, window.innerHeight - 84) }))
  const drag = useRef(null)
  const dragged = useRef(false)
  const clamp = (x, y) => ({ x: Math.max(8, Math.min(x, window.innerWidth - 72)), y: Math.max(8, Math.min(y, window.innerHeight - 72)) })
  useEffect(() => {
    const resize = () => setPosition(p => clamp(p.x, p.y))
    window.addEventListener('resize', resize)
    return () => window.removeEventListener('resize', resize)
  }, [])
  const startDrag = (event) => {
    if (event.button !== 0 || event.target.closest('[data-no-drag]')) return
    drag.current = { x: event.clientX, y: event.clientY, start: position }
    dragged.current = false
    event.currentTarget.setPointerCapture(event.pointerId)
  }
  const moveDrag = (event) => {
    if (!drag.current) return
    const dx = event.clientX - drag.current.x, dy = event.clientY - drag.current.y
    if (Math.hypot(dx, dy) > 4) dragged.current = true
    if (dragged.current) setPosition(clamp(drag.current.start.x + dx, drag.current.start.y + dy))
  }
  const endDrag = () => { drag.current = null }
  const keyboardMove = (event) => {
    const moves = { ArrowLeft: [-20, 0], ArrowRight: [20, 0], ArrowUp: [0, -20], ArrowDown: [0, 20] }
    if (!moves[event.key]) return
    event.preventDefault()
    const [dx, dy] = moves[event.key]
    setPosition(p => clamp(p.x + dx, p.y + dy))
  }
  const panelWidth = Math.min(370, window.innerWidth - 16)
  const panelHeight = Math.min(540, window.innerHeight - 96)
  const panelLeft = Math.max(8, Math.min(position.x + 64 - panelWidth, window.innerWidth - panelWidth - 8))
  const panelTop = position.y >= panelHeight + 12 ? position.y - panelHeight - 10 : Math.min(position.y + 74, window.innerHeight - panelHeight - 8)
  useEffect(() => { if (selection) setOpen(true) }, [selection])
  useEffect(() => { request.current++; setMessages([]); setWaiting(false) }, [scenario, context.fieldVerified])
  useEffect(() => { if (!waiting) { setElapsed(0); return }; const timer = setInterval(() => setElapsed(v => v + 1), 1000); return () => clearInterval(timer) }, [waiting])
  useEffect(() => { if (open && messageList.current) messageList.current.scrollTop = messageList.current.scrollHeight }, [messages, waiting, open])
  const showEvidence = target => {
    onShow?.(target)
    window.setTimeout(() => {
      const node = document.querySelector('.uso-coach-highlight')
      const panel = panelRef.current
      if (!node || !panel) return
      const item = node.getBoundingClientRect(), box = panel.getBoundingClientRect()
      if (item.left < box.right && item.right > box.left && item.top < box.bottom && item.bottom > box.top) {
        setPosition(p => clamp(item.left + item.width / 2 > window.innerWidth / 2 ? 8 : window.innerWidth - 72, p.y))
      }
    }, 180)
  }
  async function ask(e, inputText, inputContext) {
    e?.preventDefault()
    const text = (inputText || question).trim()
    if (!text || waiting || !coachUrl) return
    const version = ++request.current
    const history = messages.filter(m => m.role === 'user' || m.role === 'assistant').slice(-6).map(({ role, content }) => ({ role, content: content.slice(0, 800) }))
    setMessages(prev => [...prev, { role: 'user', content: text }])
    setQuestion(''); setWaiting(true)
    const controller = new AbortController()
    const timer = setTimeout(() => controller.abort(), 30000)
    try {
      const response = await coachFetch({ question: text, scenario, selection: selection?.title || null, context: inputContext || context, history }, controller.signal)
      if (!response.ok) throw new Error('Coach unavailable')
      const result = await response.json()
      if (version === request.current) setMessages(prev => [...prev, { role: 'assistant', content: result.answer, actions: Array.isArray(result.actions) ? result.actions : [], provider: result.used_llm ? (result.provider || 'hosted AI') : 'local knowledge' }])
    } catch {
      if (version === request.current) setMessages(prev => [...prev, { role: 'error', content: 'I could not reach the coach. Check that the local coach service is running, then try again.' }])
    } finally { clearTimeout(timer); if (version === request.current) setWaiting(false) }
  }
  useEffect(() => { if (scenario === 'reading_cycle' && selection && coachUrl) ask(null, 'Explain this selected item and what I should check next.', context) }, [selection])
  useEffect(() => { if (!selectionRequest) return; setOpen(true); if (coachUrl) ask(null, `Please explain this selected passage in simple terms: ${selectionRequest.text}`.slice(0,600), {topic:selectionRequest.topic || null}) }, [selectionRequest])
  return <div className="floating-coach-root" style={{left: position.x, top: position.y}}>
    {open && <section ref={panelRef} className="floating-coach-panel" aria-label="Utilix robot coach" style={{left: panelLeft, top: panelTop, width: panelWidth, height: panelHeight}}>
      <header onPointerDown={startDrag} onPointerMove={moveDrag} onPointerUp={endDrag} onPointerCancel={endDrag}><img src={robot} alt=""/><div><b>Ask Utilix</b><small>Drag to move · Your learning coach</small></div><GripHorizontal size={17} aria-hidden="true"/><button data-no-drag type="button" aria-label="Close coach" onClick={() => setOpen(false)}><X size={19}/></button></header>
      <div className="floating-coach-messages" ref={messageList}>
        {selectionRequest && scenario==='knowledge' ? <div className="floating-coach-selection"><strong>Selected passage</strong><p>{selectionRequest.text}</p></div> : selection ? <div className="floating-coach-selection"><strong>{selection.title}</strong><p>{selection.text}</p><small>Ask a follow-up about this item below.</small></div> : <div className="floating-coach-selection greeting"><strong>Hi, I’m Utilix! 👋</strong><p>{scenario === 'knowledge' ? 'Ask me about utility concepts or the topic you are reading.' : 'Right-click a software item and choose Explain this, or ask me a question about the screen.'}</p></div>}
        {messages.map((m, i) => <div key={i} className={`floating-message ${m.role}`}><p style={{whiteSpace:'pre-wrap'}}>{m.content?.replace(/\*\*/g, '')}</p>{onShow && m.actions?.length > 0 && <div className="floating-coach-actions">{m.actions.map(action=><div key={action.target}><span>{action.reason}</span><button type="button" onClick={()=>showEvidence(action.target)}>{action.label} ↗</button></div>)}</div>}{m.provider && <small>Response: {m.provider}</small>}</div>)}
        {waiting && <div className="floating-thinking" role="status" aria-live="polite"><span className="thinking-dots"><i/><i/><i/></span>{elapsed < 3 ? 'Thinking about your question…' : elapsed < 10 ? 'Working through the case context…' : 'Still working on your answer…'}</div>}
      </div>
      {!coachUrl&&<div className="floating-coach-note" role="status">AI questions are unavailable in this hosted preview. You can still explore the software explanations.</div>}<form onSubmit={ask}><label className="floating-sr-only" htmlFor="floating-coach-question">Ask Utilix a question</label><input id="floating-coach-question" value={question} onChange={e => setQuestion(e.target.value)} maxLength={600} placeholder="Ask a follow-up…"/><button type="submit" aria-label="Send question" disabled={!coachUrl || waiting || !question.trim()}><Send size={18}/></button></form>
      <small className="floating-coach-note">Use fictional details. Answers may use a configured AI provider.</small>
    </section>}
    <button className="floating-coach-launch" type="button" onPointerDown={startDrag} onPointerMove={moveDrag} onPointerUp={endDrag} onPointerCancel={endDrag} onKeyDown={keyboardMove} onClick={() => { if (!dragged.current) setOpen(v => !v); dragged.current = false }} aria-label={open ? 'Close Utilix coach; use arrow keys to move' : 'Open Utilix coach; use arrow keys to move'} aria-expanded={open} title="Drag to move · Click to chat"><img src={robot} alt=""/><span className="floating-sr-only">Ask Utilix</span></button>
  </div>
}
