#!/usr/bin/env node
'use strict';

const assert = require('node:assert/strict');
const { validateFidelity } = require('./validate-fidelity.js');

// Classifier labels and source authorship are deliberately not inputs to this API.
const source = 'The archive records an order entered in 2024. ' +
  'The witness described a narrow room with a locked window and a single chair. ' +
  'A clerk copied the same date into the register before closing the file. ' +
  'The note does not establish who entered the room or whether the order was carried out. ' +
  'Those limits govern what the surviving record can reliably support.';

const identical = validateFidelity(source, source, { mode: 'de-ai' });
assert.equal(identical.ok, true, 'High overlap must not fail legacy de-ai mode.');
assert.equal(identical.stats.fourGramOverlapPct, 100);

const recast = 'In 2024 an entry documented an instruction. ' +
  'Another inscription repeated its date, although implementation remains unknown. ' +
  'A person giving testimony mentioned sparse furnishings and a secured opening. ' +
  'Identities of visitors remain unestablished, and execution of the directive lacks confirmation.';
const lowOverlap = validateFidelity(source, recast, { mode: 'surgical' });
assert.equal(lowOverlap.ok, true, 'Low overlap alone is advisory.');
assert(lowOverlap.warnings.some(w => w.code === 'human-spine-review'));

for (const mode of ['surgical', 'compress', 'de-ai']) {
  const quoted = 'The witness said "the room was empty" in 2024.';
  assert.equal(validateFidelity(quoted, quoted.replace('empty', 'occupied'), { mode }).ok, false);
  assert.equal(validateFidelity(quoted, quoted.replace('2024', '2025'), { mode }).ok, false);
  const inversion = validateFidelity('The court ordered assets seized.', 'The court ordered assets frozen.', { mode });
  assert.equal(inversion.ok, false);
  assert(inversion.errors.some(e => e.code === 'legal-inversion-seized-frozen'));
  const style = validateFidelity('His reaction was kinetic.', 'His reaction was kinetic.', { mode });
  assert.equal(style.ok, true, 'An existing rhetorical device must not block the gate.');
  assert(style.warnings.some(w => w.code === 'rlhf-staged-staccato-beat'));
}

// Demonstrate a known limit: a semantic reversal can retain every recognized token.
// A mechanical pass must therefore never be reported as proof of fidelity.
assert.equal(validateFidelity('The order was carried out.', 'The order was not carried out.').ok, true);
console.log('Fidelity regressions passed: overlap is advisory; recognized locks still block; semantic limits remain explicit.');
