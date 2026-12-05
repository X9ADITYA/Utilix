import React, { useEffect, useState } from 'react'
import { ArrowRight, BookOpen, MessageCircle, Send, Sparkles } from 'lucide-react'
import robot from '../assets/utilix_coach.png'
import './ask-page.css'
import {coachUrl} from './runtime.js'
import {coachFetch} from './coachClient.js'

export default function AskPage({navigate}) {
  const [messages,setMessages]=useState([])
  const [text,setText]=useState('')
  const [busy,setBusy]=useState(false)
  const [service,setService]=useState('checking')
  const endpoint=coachUrl
  useEffect(()=>{if(!endpoint){setService('Unavailable in hosted preview');return}fetch(new URL('/api/health',endpoint)).then(r=>r.json()).then(r=>setService(r.configured_provider ? `${r.configured_provider} configured` : 'Local knowledge mode')).catch(()=>setService('Coach service unavailable'))},[endpoint])
  async function ask(e, suggested) {
    e?.preventDefault()
    const question=(suggested || text).trim()
    if(!question || busy || !endpoint)return
    const history=messages.filter(m=>m.role==='user'||m.role==='assistant').slice(-6).map(({role,content})=>({role,content:content.slice(0,800)}))
    setMessages(v=>[...v,{role:'user',content:question}]);setText('');setBusy(true)
    const controller=new AbortController(), timer=setTimeout(()=>controller.abort(),45000)
    try{
      const response=await coachFetch({question,scenario:'knowledge',context:{topic:null},history},controller.signal)
      if(!response.ok)throw new Error('request failed')
      const result=await response.json()
      setMessages(v=>[...v,{role:'assistant',content:result.answer,provider:result.used_llm ? result.provider || 'hosted AI' : 'local knowledge',sources:result.sources || []}])
    } catch { setMessages(v=>[...v,{role:'error',content:'I could not reach the coach. Check the coach service and try your question again.'}]) }
    finally{clearTimeout(timer);setBusy(false)}
  }
  return <div className="ux-page ask-page"><header className="ask-header"><div><span className="ux-kicker"><Sparkles size={15}/> YOUR LEARNING COMPANION</span><h1>Ask Utilix</h1><p>Ask about utility work, the software, or a concept you want to understand.</p></div><span className="ask-service">{service==='checking'?'Checking coach…':service}</span></header><div className="ask-layout"><section className="ask-chat" aria-label="Conversation with Utilix"><div className="ask-chat-heading"><img src={robot} alt=""/><div><b>Utilix learning coach</b><small>Ask follow-up questions in your own words</small></div></div><div className="ask-messages" aria-live="polite">{!endpoint&&<p role="status">AI chat is not connected in this hosted preview. The knowledge hub and sample simulator remain available.</p>}{messages.length===0&&<div className="ask-welcome"><h2>Hey! What can I help you understand?</h2><p>Start with a question, or choose one below.</p><div>{['How does a meter reading become a bill?','What should I check when usage is unusually high?','What is the difference between a missing reading and zero usage?'].map(q=><button key={q} onClick={()=>ask(null,q)} disabled={busy || !endpoint}>{q} <ArrowRight size={15}/></button>)}</div></div>}{messages.map((m,i)=><div className={`ask-message ${m.role}`} key={i}><b>{m.role==='user'?'You':m.role==='assistant'?'Utilix':'Connection'}</b><p>{m.content?.replace(/\*\*/g,'')}</p>{m.provider&&<small>Response: {m.provider}{m.sources.length>0 ? ` · Sources: ${[...new Set(m.sources)].join(', ')}` : ''}</small>}</div>)}{busy&&<div className="ask-thinking" role="status">Utilix is thinking about your question…</div>}</div><form onSubmit={ask}><label className="floating-sr-only" htmlFor="ask-page-input">Your question</label><input id="ask-page-input" value={text} onChange={e=>setText(e.target.value)} placeholder="Ask a question about utility work…" maxLength={600}/><button type="submit" disabled={!endpoint||!text.trim()||busy} aria-label="Send question"><Send size={18}/></button></form><small className="ask-note">Use fictional details. Provider responses can be inaccurate, so check important decisions against the case evidence.</small></section><aside className="ask-side"><span className="kh-icon"><BookOpen size={22}/></span><h2>Learn as you go</h2><p>Explore the concepts, then try them in the simulated workspace.</p><button className="ux-secondary" onClick={()=>navigate('knowledge')}>Knowledge hub <ArrowRight size={16}/></button><button className="ux-secondary" onClick={()=>navigate('simulator')}>Explore simulator <ArrowRight size={16}/></button><p className="ask-side-note">The indicator shows whether a provider is configured. Each answer identifies whether it came from hosted AI or local knowledge.</p></aside></div></div>
}
