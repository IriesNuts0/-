import test from 'node:test';
import assert from 'node:assert/strict';
import { estimateFees } from '../src/calculator.ts';

test('zero payments and receipts do not create payment fees', () => {
  const [t, a, o] = estimateFees(0, 0);
  assert.deepEqual([t.maintenance,t.payments,a.maintenance,a.payments,o.maintenance,o.payments], [490,0,0,0,0,0]);
});
test('respects included payments and Alfa receipt threshold', () => {
  const [, a, o] = estimateFees(5, 1_000_000);
  assert.equal(a.maintenance, 0); assert.equal(a.payments, 298); assert.equal(o.payments, 0);
  const [t2,a2,o2] = estimateFees(6,1_000_001);
  assert.equal(t2.payments,294); assert.equal(a2.maintenance,990); assert.equal(a2.payments,447); assert.equal(o2.payments,49);
});
test('rejects invalid inputs', () => {
  for (const args of [[-1,0],[1,-1],[0.5,0],[10001,0],[0,10000000001],[NaN,0]]) assert.throws(()=>estimateFees(...args),RangeError);
});
