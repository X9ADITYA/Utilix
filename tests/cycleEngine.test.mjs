import test from 'node:test'
import assert from 'node:assert/strict'
import {detectReading,scoreReview,billPreview,initialReadings} from '../src/cycleEngine.js'
test('detects missing, negative and high usage from actual readings',()=>{assert.equal(detectReading(initialReadings[0]).type,'High usage');assert.equal(detectReading(initialReadings[1]).type,'Missing reading');assert.equal(detectReading(initialReadings[2]).type,'Negative difference');assert.equal(detectReading(initialReadings[3]),null)})
test('scores selected records against actual rule flags',()=>assert.deepEqual(scoreReview(initialReadings,['ACC-201','ACC-204']),{found:1,missed:2,falseAlarms:1,total:3}))
test('billing refuses missing and negative readings',()=>{assert.equal(billPreview(initialReadings[1]),null);assert.equal(billPreview(initialReadings[2]),null);assert.deepEqual(billPreview(initialReadings[3]),{units:190,rate:10,total:1900})})
import {transferCaseToCycle} from '../src/cycleEngine.js'
test('guided case transfer uses matching evidence and changes billing decision',()=>{const r=transferCaseToCycle({},'usage-spike-first-review','compare','Check history');assert.equal(r.world.cycle.decisions['ACC-1001'].action,'hold');assert.equal(r.world.cycle.readings.find(x=>x.id==='ACC-1001').current,8844)})
test('guided case transfer refuses changed evidence and unsupported decisions',()=>{let w={cycle:{readings:[{id:'ACC-1001',meter:'MTR-1001',previous:8100,current:9000,average:240}]}};assert.match(transferCaseToCycle(w,'usage-spike-first-review','compare').error,/changed/);assert.ok(transferCaseToCycle({},'usage-spike-first-review','theft').error)})
