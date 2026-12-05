import test from 'node:test'
import assert from 'node:assert/strict'
import {detectReading,scoreReview,billPreview,initialReadings} from '../src/cycleEngine.js'
test('detects missing, negative and high usage from actual readings',()=>{assert.equal(detectReading(initialReadings[0]).type,'High usage');assert.equal(detectReading(initialReadings[1]).type,'Missing reading');assert.equal(detectReading(initialReadings[2]).type,'Negative difference');assert.equal(detectReading(initialReadings[3]),null)})
test('scores selected records against actual rule flags',()=>assert.deepEqual(scoreReview(initialReadings,['ACC-201','ACC-204']),{found:1,missed:2,falseAlarms:1,total:3}))
test('billing refuses missing and negative readings',()=>{assert.equal(billPreview(initialReadings[1]),null);assert.equal(billPreview(initialReadings[2]),null);assert.deepEqual(billPreview(initialReadings[3]),{units:190,rate:10,total:1900})})
