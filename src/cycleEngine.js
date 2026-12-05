export const initialReadings = [
 {id:'ACC-201',meter:'MTR-201',previous:8100,current:8844,average:240},
 {id:'ACC-202',meter:'MTR-202',previous:5460,current:null,average:195},
 {id:'ACC-203',meter:'MTR-203',previous:3000,current:2970,average:180},
 {id:'ACC-204',meter:'MTR-204',previous:4010,current:4200,average:190},
 {id:'ACC-205',meter:'MTR-205',previous:1200,current:1435,average:230},
 {id:'ACC-206',meter:'MTR-206',previous:7100,current:7290,average:200},
 {id:'ACC-207',meter:'MTR-207',previous:600,current:780,average:175},
 {id:'ACC-208',meter:'MTR-208',previous:9100,current:9320,average:225},
]
export function detectReading(r) {
 if (r.current == null) return {type:'Missing reading',why:'The expected current register was not received.',recommendation:'Hold and investigate the collection source or request a re-read.'}
 const usage = r.current-r.previous
 if (usage < 0) return {type:'Negative difference',why:'The current register is lower than the previous one.',recommendation:'Hold and check for a replacement, rollover or reading error.'}
 if (r.average > 0 && usage >= 100 && usage > 3*r.average) return {type:'High usage',why:`${usage} kWh exceeds three times the ${r.average} kWh historical average.`,recommendation:'Hold and compare the meter, reading history and account context.'}
 return null
}
export function scoreReview(rows,selected) { const truth=new Set(rows.filter(r=>detectReading(r)).map(r=>r.id));const picks=new Set(selected);return {found:[...truth].filter(x=>picks.has(x)).length,missed:[...truth].filter(x=>!picks.has(x)).length,falseAlarms:[...picks].filter(x=>!truth.has(x)).length,total:truth.size} }
export function billPreview(r, rate=10) {if(r.current==null||r.current<r.previous)return null;return {units:r.current-r.previous,rate,total:(r.current-r.previous)*rate}}
export const linkedCaseReadings = {
 'usage-spike-first-review':{id:'ACC-1001',meter:'MTR-1001',previous:8100,current:8844,average:240,choice:'compare'},
 'missing-reading':{id:'ACC-1024',meter:'MTR-1024',previous:5460,current:null,average:195,choice:'investigate'},
}
export function transferCaseToCycle(world,caseId,choice,reason='') {
 const linked=linkedCaseReadings[caseId]; if(!linked||choice!==linked.choice)return {world,error:'This decision cannot be transferred to the reading cycle.'}
 const cycle=world?.cycle||{readings:initialReadings,ran:false,decisions:{},audit:[]};const existing=(cycle.readings||initialReadings).find(r=>r.id===linked.id)
 if(existing && ['previous','current','average','meter'].some(key=>existing[key]!==linked[key]))return {world,error:'The simulator reading has changed. Review the current evidence in the simulator instead.'}
 const row={id:linked.id,meter:linked.meter,previous:linked.previous,current:linked.current,average:linked.average};const rows=existing?cycle.readings:[...(cycle.readings||initialReadings),row];
 const action={action:'hold',reason:(reason.trim()||'Case review: hold and investigate.').slice(0,400),source:'guided case'}
 return {world:{...world,cycle:{...cycle,readings:rows,ran:true,decisions:{...(cycle.decisions||{}),[row.id]:action},audit:[{text:`${row.id}: held following guided case review. Reason: ${action.reason}`,time:Date.now()},...(cycle.audit||[])].slice(0,50)}}}
}
import {managerCases} from './managerCases.js'
const recommendedCaseOutcomes = {
 'verified-zero':{status:'eligible',units:0,formula:'Confirmed unchanged register: 12,400 − 12,400 = 0 kWh.'},
 'confirmed-rollover':{status:'eligible',units:215,formula:'(99,999 − 99,880) + 1 + 95 = 215 kWh.'},
 'meter-replacement':{status:'eligible',units:200,formula:'Old meter: 45,720 − 45,600 = 120 kWh; new meter: 180 − 100 = 80 kWh.'},
 'seasonal-spike':{status:'eligible',units:2480,formula:'Verified 2,480 kWh; the comparable seasonal period supports the reading.'},
 'meter-account-mismatch':{status:'held',formula:'The incoming meter ID does not match the active service point.'},
 'estimate-reconciliation':{status:'adjustment',units:30,formula:'230 kWh actual less 200 kWh estimated = 30 kWh difference. Charges require the applicable tariff and approved adjustment.'},
 'zero-active-business':{status:'held',formula:'A received zero conflicts with the account context; verify the source and meter.'},
 'billing-cycle-gate':{status:'gate-review',formula:'The training policy blocks release until pending exceptions are reviewed; held accounts are excluded.'},
}
export function applyGuidedCase(world,caseId,choice,reason='') {
 const caseItem=managerCases.find(c=>c.id===caseId);const option=caseItem?.options.find(o=>o.id===choice)
 if(!caseItem||!option)return {world,error:'Case decision was not found.'}
 let next=world||{};let appliedToReading=false
 if(linkedCaseReadings[caseId]&&option.recommended){const result=transferCaseToCycle(next,caseId,choice,reason);if(result.error)return result;next=result.world;appliedToReading=true}
 const prescribed=recommendedCaseOutcomes[caseId]||{status:'held',formula:caseItem.alert}
 const status=option.recommended?prescribed.status:'needs-review'
 const entry={caseId,account:caseItem.account.id,period:caseItem.account.period,title:caseItem.title,choice:option.label,recommended:option.recommended,status,formula:prescribed.formula,units:option.recommended&&Number.isFinite(prescribed.units)?prescribed.units:null,impact:option.businessImpact,nextStep:option.nextStep,reason:reason.trim().slice(0,400),appliedToReading,time:Date.now()}
 const cycle=next.cycle||{readings:initialReadings,ran:false,decisions:{},audit:[]}
 return {world:{...next,cycle:{...cycle,caseReviews:{...(cycle.caseReviews||{}),[caseId]:entry},audit:[{text:`${entry.account}: ${entry.choice} — ${option.status}`,time:Date.now()},...(cycle.audit||[])].slice(0,50)}}}
}
export function openWorldCycle(world) {const c=world?.cycle||{};return {...c,readings:Array.isArray(c.readings)?c.readings:initialReadings,decisions:c.decisions||{},orders:c.orders||{},audit:Array.isArray(c.audit)?c.audit:[],ran:c.ran===true}}
const appendLog=(c,text)=>[{text,time:Date.now()},...(c.audit||[])].slice(0,80)
export function simulateEvent(world,accountId,type) {
 const c=openWorldCycle(world), row=c.readings.find(r=>r.id===accountId);if(!row||!['missing','spike','negative'].includes(type))return {error:'Choose an account and a valid event.'}
 if(c.orders[accountId] && c.orders[accountId].status!=='returned')return {error:'Finish the existing field request before changing this reading.'}
 const current=type==='missing'?null:type==='negative'?Math.max(0,row.previous-30):row.previous+Math.max(120,Math.ceil(row.average*4))
 if(type==='negative'&&current>=row.previous)return {error:'This register is too low for a negative-difference example.'}
 const decisions={...c.decisions};delete decisions[accountId];const orders={...c.orders};delete orders[accountId]
 const readings=c.readings.map(r=>r.id===accountId?{...r,current}:r)
 return {world:{...world,cycle:{...c,readings,decisions,orders,ran:true,audit:appendLog(c,`${accountId}: simulated ${type} reading received and checks run.`)}}}
}
export function changeWorldDecision(world,id,action,reason) {
 const c=openWorldCycle(world),row=c.readings.find(r=>r.id===id),flag=row&&detectReading(row)
 if(!c.ran||(!flag&&c.orders[id]?.status!=='returned')||!['hold','accept'].includes(action)||!reason?.trim())return {error:'Choose a flagged record and explain the decision.'}
 if(action==='accept'&&!billPreview(row))return {error:'A missing or negative reading cannot be accepted for billing in this exercise.'}
 return {world:{...world,cycle:{...c,decisions:{...c.decisions,[id]:{action,reason:reason.trim().slice(0,400),source:'workspace'}},audit:appendLog(c,`${id}: ${action==='hold'?'held for follow-up':'reading accepted'}; ${reason.trim().slice(0,400)}`)}}}
}
export function advanceWorldOrder(world,id,action) {
 const c=openWorldCycle(world),row=c.readings.find(r=>r.id===id),order=c.orders[id];if(!row)return {error:'Account not found.'}
 if(action==='request'&&(!c.ran||!detectReading(row)||order&&order.status!=='returned'))return {error:'Select a flagged reading without an active work order.'}
 if(action==='dispatch'&&order?.status!=='requested'||action==='return'&&order?.status!=='dispatched'||!['request','dispatch','return'].includes(action))return {error:'That field step is not available yet.'}
 let readings=c.readings, decisions={...c.decisions}, next
 if(action==='request'){next={status:'requested',originalCurrent:row.current};decisions[id]={action:'hold',reason:'Held while a simulated field request is in progress.',source:'field'}}
 if(action==='dispatch')next={...order,status:'dispatched'}
 if(action==='return'){const returned=row.current===null?row.previous+row.average:row.current;next={...order,status:'returned',returnedReading:returned,note:row.current===null?'This training event sets a fictional re-read to the previous register plus the historical average; the value is scripted, not proof of actual use.':'The fictional field re-read reports the same register value. A negative difference may still need further investigation.'};readings=readings.map(r=>r.id===id?{...r,current:returned}:r);decisions[id]={action:'hold',reason:'Field result returned; manager review is still required.',source:'field'}}
 return {world:{...world,cycle:{...c,readings,decisions,orders:{...c.orders,[id]:next},audit:appendLog(c,`${id}: field request ${action==='request'?'created':action==='dispatch'?'dispatched':'returned for review'}.`)}}}
}
