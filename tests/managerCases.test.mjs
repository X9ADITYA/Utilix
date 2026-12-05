import test from 'node:test'
import assert from 'node:assert/strict'
import { managerCases } from '../src/managerCases.js'

test('ten distinct manager cases have evidence, choices and meaningful consequences', () => {
  assert.ok(managerCases.length >= 10)
  assert.equal(new Set(managerCases.map(c => c.id)).size, managerCases.length)
  for (const c of managerCases) {
    assert.ok(c.title && c.summary && c.alert && c.question && c.hint && c.lesson && c.knowledgeTopic, c.id)
    assert.ok(c.account?.id && c.account?.meter && c.account?.period, c.id)
    assert.ok(c.evidence.length >= 3 && c.investigation.length >= 2, c.id)
    assert.ok(c.options.length >= 3, c.id)
    assert.equal(c.options.filter(o => o.recommended).length, 1, c.id)
    assert.equal(new Set(c.options.map(o => o.id)).size, c.options.length, c.id)
    for (const o of c.options) assert.ok(o.label && o.status && o.feedback && o.customerImpact && o.businessImpact && o.nextStep, `${c.id}:${o.id}`)
    assert.match(c.source.url, /^https:\/\//)
  }
})

test('synthetic arithmetic is internally consistent', () => {
  for (const c of managerCases.filter(c => c.math)) {
    const m = c.math
    if (m.kind === 'difference') assert.equal(m.current - m.previous, m.usage, c.id)
    if (m.kind === 'rollover') assert.equal(m.maximum + 1 - m.previous + m.current, m.usage, c.id)
    if (m.kind === 'replacement') assert.equal((m.oldEnd - m.oldStart) + (m.newEnd - m.newStart), m.usage, c.id)
    if (m.kind === 'reconciliation') {
      assert.equal(m.current - m.previous, m.actual, c.id)
      assert.equal(m.actual - m.estimate, m.difference, c.id)
    }
  }
})
