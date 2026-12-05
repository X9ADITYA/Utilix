import test from 'node:test'
import assert from 'node:assert/strict'
import {initialPlayState,playgroundAction,playgroundView} from '../src/playgroundEngine.js'
const action=(s,a)=>playgroundAction(s,a)
test('equipment changes meter only when time advances, and online reading leads to bill preview',()=>{let s=action(initialPlayState,'toggle-load');s=action(s,'advance');s=action(s,'advance');assert.equal(s.register,8120);s=action(s,'send');s=action(s,'validate');assert.equal(playgroundView(s).bill.total,200)})
test('offline reading creates exception, field response remains held until review',()=>{let s=action(initialPlayState,'toggle-load');s=action(s,'advance');s=action(s,'toggle-link');s=action(s,'send');s=action(s,'validate');assert.equal(playgroundView(s).flag.type,'Missing reading');s=action(s,'hold');s=action(s,'request');s=action(s,'dispatch');s=action(s,'return');assert.equal(s.received,8110);assert.equal(playgroundView(s).eligible,false);s=action(s,'accept');assert.equal(playgroundView(s).bill.total,100)})
test('cannot skip field steps or accept missing readings',()=>{let s=action(initialPlayState,'toggle-link');s=action(s,'send');s=action(s,'validate');s=action(s,'accept');assert.equal(s.decision,null);s=action(s,'return');assert.equal(s.field,'none')})
