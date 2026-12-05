import {detectReading,billPreview} from './cycleEngine.js'
export const initialPlayState={previous:8100,register:8100,hours:0,loadOn:false,connected:true,received:undefined,validated:false,decision:null,field:'none',log:['A new fictional billing period is ready.']}
const log=(state,msg)=>[msg,...state.log].slice(0,12)
export function playgroundAction(state,action){
 const s={...state};
 if(action==='toggle-load'){s.loadOn=!s.loadOn;s.log=log(s,`Customer equipment turned ${s.loadOn?'on':'off'}.`)}
 else if(action==='advance'){const usage=s.loadOn?10:0;s.hours++;s.register+=usage;s.received=undefined;s.validated=false;s.decision=null;s.field='none';s.log=log(s,`One simulated hour passed: ${usage} kWh used.`)}
 else if(action==='toggle-link'){s.connected=!s.connected;s.log=log(s,`Meter communication is ${s.connected?'online':'offline'}.`)}
 else if(action==='send'){s.received=s.connected?s.register:null;s.validated=false;s.decision=null;s.field='none';s.log=log(s,s.connected?`Reading ${s.register} kWh received by the utility.`:'No reading arrived because the simulated link is offline.')}
 else if(action==='validate'){if(s.received===undefined)return s;s.validated=true;s.decision=null;const f=detectReading({previous:s.previous,current:s.received,average:30});s.log=log(s,f?`${f.type} flagged for review.`:'Reading passed the simple training checks.')}
 else if(action==='hold'){if(!s.validated||!detectReading({previous:s.previous,current:s.received,average:30}))return s;s.decision='hold';s.log=log(s,'The account was held for investigation.')}
 else if(action==='accept'){if(!s.validated||!billPreview({previous:s.previous,current:s.received}))return s;s.decision='accept';s.log=log(s,'The reviewer accepted the available reading.')}
 else if(action==='request'){if(s.decision!=='hold'||s.field!=='none')return s;s.field='requested';s.log=log(s,'A simulated re-read was requested.')}
 else if(action==='dispatch'){if(s.field!=='requested')return s;s.field='dispatched';s.log=log(s,'The field request was dispatched.')}
 else if(action==='return'){if(s.field!=='dispatched')return s;s.field='returned';s.received=s.register;s.validated=true;s.decision='hold';s.log=log(s,`The fictional field re-read reports ${s.register} kWh. Human review remains required.`)}
 else if(action==='reset')return {...initialPlayState,log:[...initialPlayState.log]};
 return s
}
export function playgroundView(s){const flag=s.validated?detectReading({previous:s.previous,current:s.received,average:30}):null;const pending=s.validated&&!!flag&&!s.decision;const eligible=s.validated&&s.received!==null&&s.received!==undefined&&s.decision!=='hold'&&(!flag||s.decision==='accept');return {flag,pending,eligible,bill:eligible?billPreview({previous:s.previous,current:s.received}):null}}
