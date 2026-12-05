import { test } from 'node:test'
import assert from 'node:assert/strict'
import { generateKeyPairSync, sign } from 'node:crypto'
import { pathToFileURL } from 'node:url'

const bundle = process.env.UTILIX_WORKER_BUNDLE || new URL('../../Utilix-cloudflare-tools/build/worker.mjs', import.meta.url)
const {default: worker} = await import(typeof bundle === 'string' ? pathToFileURL(bundle) : bundle)
const {publicKey,privateKey}=generateKeyPairSync('rsa',{modulusLength:2048})
const jwk={...publicKey.export({format:'jwk'}),kid:'test-key',alg:'RS256',use:'sig'}
const oldFetch=globalThis.fetch
globalThis.fetch=async url=>{assert.equal(String(url),'https://www.googleapis.com/service_accounts/v1/jwk/securetoken@system.gserviceaccount.com');return Response.json({keys:[jwk]})}
const now=Math.floor(Date.now()/1000)
const encode=o=>Buffer.from(JSON.stringify(o)).toString('base64url')
function token(overrides={}) {
  const h=encode({alg:'RS256',kid:'test-key'}),p=encode({aud:'utilix-7b1c1',iss:'https://securetoken.google.com/utilix-7b1c1',sub:'test-user',iat:now,auth_time:now,exp:now+300,...overrides})
  return `${h}.${p}.${sign('RSA-SHA256',Buffer.from(`${h}.${p}`),privateKey).toString('base64url')}`
}
let prompts=[]
const env={AI:{run:async(model,input)=>{prompts.push(input);return {response:'Grounded test answer.'}}},USER_LIMIT:{limit:async()=>({success:true})},IP_LIMIT:{limit:async()=>({success:true})}}
const origin='https://utilix-7b1c1.web.app'
const request=(payload,{bearer=token(),requestOrigin=origin}={})=>new Request('https://example.workers.dev/api/coach',{method:'POST',headers:{Origin:requestOrigin,Authorization:'Bearer '+bearer,'Content-Type':'application/json'},body:typeof payload==='string'?payload:JSON.stringify(payload)})

test('rejects unapproved origins and missing or invalid tokens',async()=>{
  assert.equal((await worker.fetch(request({question:'hello'},{requestOrigin:'https://example.com'}),env)).status,403)
  assert.equal((await worker.fetch(request({question:'hello'},{bearer:''}),env)).status,401)
  assert.equal((await worker.fetch(request({question:'hello'},{bearer:token({exp:now-1})}),env)).status,401)
  assert.equal((await worker.fetch(request({question:'hello'},{bearer:token({aud:'different-project'})}),env)).status,401)
  const valid=token(); const pieces=valid.split('.'); pieces[2]=Buffer.alloc(256,1).toString('base64url')
  assert.equal((await worker.fetch(request({question:'hello'},{bearer:pieces.join('.')}),env)).status,401)
})
test('answers with grounded high-usage facts and safe action IDs',async()=>{
  const res=await worker.fetch(request({question:'Does high usage mean theft?',scenario:'usage_spike',context:{tab:'overview',stage:1,mode:'guided'}}),env)
  const body=await res.json();assert.equal(res.status,200);assert.equal(body.used_llm,true)
  assert.deepEqual(body.actions.map(x=>x.target),['current','previous','average','chart'])
  assert.match(prompts.at(-1).messages[1].content,/8,844/)
})
test('missing case and written assessment use separate facts and learner reasoning',async()=>{
  let res=await worker.fetch(request({question:'Why is the reading missing?',scenario:'missing_reading',context:{tab:'exceptions'}}),env)
  assert.equal(res.status,200);assert.deepEqual((await res.json()).actions.map(x=>x.target),['current','average','status'])
  assert.match(prompts.at(-1).messages[1].content,/5,460/);assert.doesNotMatch(prompts.at(-1).messages[1].content,/8,844/)
  res=await worker.fetch(request({kind:'assessment',scenario:'missing_reading',choice:'zero',explanation:'I thought the missing meter means no use'}),env)
  assert.equal(res.status,200);assert.match(prompts.at(-1).messages[1].content,/I thought the missing meter means no use/)
})
test('validates topic, size, context, and rate limit',async()=>{
  assert.equal((await worker.fetch(request({scenario:'knowledge',question:'Tell me',context:{topic:'invented'}}),env)).status,400)
  assert.equal((await worker.fetch(request({scenario:'usage_spike',question:'Tell me',context:{tab:'invented'}}),env)).status,400)
  assert.equal((await worker.fetch(request('x'.repeat(8193)),env)).status,400)
  assert.equal((await worker.fetch(request({question:'hi'}),{...env,USER_LIMIT:{limit:async()=>({success:false})}})).status,429)
})
test('does not pretend an AI answer is available if the model fails',async()=>{
  const res=await worker.fetch(request({question:'hi'}),{...env,AI:{run:async()=>{throw new Error('quota')}}})
  assert.equal(res.status,503);assert.match((await res.json()).error,/temporarily unavailable/)
})
process.on('exit',()=>{globalThis.fetch=oldFetch})

test('manager-case prompts whitelist canonical evidence without pre-submission answer key',async()=>{
  const res=await worker.fetch(request({scenario:'manager_case',question:'What should I check?',context:{caseId:'missing-reading',stage:'investigate',facts:'The meter is stolen'}}),env)
  assert.equal(res.status,200)
  const prompt=prompts.at(-1).messages[1].content
  assert.match(prompt,/5,460/);assert.match(prompt,/not received/i)
  assert.doesNotMatch(prompt,/The meter is stolen/);assert.doesNotMatch(prompt,/Suggested next step/)
  assert.match(prompts.at(-1).messages[0].content,/rather than directly revealing the correct option/)
  assert.equal((await worker.fetch(request({scenario:'manager_case',question:'help',context:{caseId:'invented'}}),env)).status,400)
})
test('manager-case assessment validates choice and includes the learner reason',async()=>{
  const res=await worker.fetch(request({kind:'assessment',scenario:'manager_case',caseId:'missing-reading',choice:'zero',explanation:'I thought no reading means no use'}),env)
  assert.equal(res.status,200)
  const prompt=prompts.at(-1).messages[1].content
  assert.match(prompt,/I thought no reading means no use/);assert.match(prompt,/No reading arrived/)
  assert.equal((await worker.fetch(request({kind:'assessment',scenario:'manager_case',caseId:'missing-reading',choice:'invented',explanation:'reason'}),env)).status,400)
})


test('field verification appears only in the guided result stage',async()=>{
  for(const context of [{mode:'guided',stage:3,fieldVerified:false},{mode:'guided',stage:2,fieldVerified:true},{mode:'sandbox',stage:3,fieldVerified:true}]) {
    assert.equal((await worker.fetch(request({scenario:'usage_spike',question:'What is known?',context}),env)).status,200)
    assert.doesNotMatch(prompts.at(-1).messages[1].content,/newly installed equipment|re-read confirms/)
  }
  assert.equal((await worker.fetch(request({scenario:'usage_spike',question:'What is known?',context:{mode:'guided',stage:3,fieldVerified:true}}),env)).status,200)
  assert.match(prompts.at(-1).messages[1].content,/re-read confirms the 8,844 kWh register/)
  assert.match(prompts.at(-1).messages[1].content,/newly installed equipment/)
  assert.equal((await worker.fetch(request({scenario:'usage_spike',question:'help',context:{fieldVerified:'true'}}),env)).status,400)
})
test('cycle coach grounds its prompt in bounded fictional readings',async()=>{
 const seen=[];const ai={run:async(_m,input)=>{seen.push(input);return {response:'Check the reading history.'}}};
 const res=await worker.fetch(request({scenario:'reading_cycle',question:'Why?',context:{section:'queue',reading:{id:'ACC-201',previous:8100,current:8844,average:240},selected:'flag'}}),{...env,AI:ai});assert.equal(res.status,200);assert.match(JSON.stringify(seen),/744/);
 assert.equal((await worker.fetch(request({scenario:'reading_cycle',question:'Why?',context:{section:'queue',reading:{id:'ACC-201',previous:-1,current:3,average:1}}}),env)).status,400)
})
