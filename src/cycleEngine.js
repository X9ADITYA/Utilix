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
