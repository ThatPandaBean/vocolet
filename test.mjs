// Checks the WAV conversion and the file name helpers. Run: node test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const page = readFileSync(new URL('index.html', import.meta.url), 'utf8');
const code = page.split('// ---- helpers')[1].split('// ---- end helpers ----')[0];
const { toWav, safeName, clockText } =
  new Function(code.slice(code.indexOf('\n')) + 'return { toWav, safeName, clockText };')();

const v = new DataView(toWav(Float32Array.of(0, 1, -1, 2, -2, NaN), 48000));
const text = at => String.fromCharCode(...new Uint8Array(v.buffer, at, 4));
assert.equal(v.byteLength, 44 + 12);
assert.deepEqual([text(0), text(8), text(12), text(36)], ['RIFF', 'WAVE', 'fmt ', 'data']);
assert.equal(v.getUint32(4, true), v.byteLength - 8);
assert.equal(v.getUint16(22, true), 1);          // mono
assert.equal(v.getUint32(24, true), 48000);
assert.equal(v.getUint32(28, true), 96000);      // bytes per second
assert.equal(v.getUint16(34, true), 16);
assert.equal(v.getUint32(40, true), 12);
assert.deepEqual([0, 1, 2, 3, 4, 5].map(i => v.getInt16(44 + i * 2, true)), [0, 32767, -32768, 32767, -32768, 0]);

assert.equal(safeName('my take.wav', '.wav', 'x'), 'my take');
assert.equal(safeName('a/b\\c:d*e?f"g<h>i|j', '.wav', 'x'), 'abcdefghij');
assert.equal(safeName('  ... ', '.wav', 'x'), 'x');
assert.equal(clockText(65.9), '01:05');
assert.equal(clockText(3725), '1:02:05');
assert.equal(clockText(Infinity), '--:--');

console.log('ok');
