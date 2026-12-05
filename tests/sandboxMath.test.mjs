import test from 'node:test'
import assert from 'node:assert/strict'
import {readNumber,usageCalc,rolloverCalc,reconcileCalc,billCalc} from '../src/sandboxMath.js'
test('meter usage rejects missing and negative differences',()=>{assert.equal(usageCalc('8100','8844').value,744);assert.equal(usageCalc('8100','').value,null);assert.equal(usageCalc('8100','100').value,null)})
test('rollover includes the zero transition and checks register range',()=>{assert.equal(rolloverCalc('99880','95','99999').value,215);assert.equal(rolloverCalc('99880','100000','99999').value,null);assert.equal(rolloverCalc('100','200','99999').value,null)})
test('billing and reconciliation treat zero as a value, not missing',()=>{assert.equal(billCalc('0','10','50'),50);assert.equal(billCalc('','10','0'),null);assert.equal(reconcileCalc('230','200'),30);assert.equal(reconcileCalc('180','200'),-20);assert.equal(readNumber(''),null)})
