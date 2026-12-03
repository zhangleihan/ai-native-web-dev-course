import assert from 'node:assert/strict';
import { setTimeout as delay } from 'node:timers/promises';
import { collect, fixture } from './scripts/http-client.mjs';

const pollIntervalMs = 425;
const f = await fixture({ intervalMs: 150, historyLimit: 8 });

async function poll(path, signal) {
  const samples = [];
  while (true) {
    const { status, data } = await f.json(path, { signal });
    assert.equal(status, 200);
    samples.push({ step: data.step, seq: data.seq, status: data.status });
    if (data.status !== 'RUNNING') return samples;
    await delay(pollIntervalMs, undefined, { signal });
  }
}

async function subscribe(path, signal) {
  const response = await fetch(f.base + '/api' + path + '/events', { signal });
  return collect(response);
}

try {
  const task = await f.create('normal');
  const path = '/tasks/' + task.id;
  const signal = AbortSignal.timeout(5000);
  const [samples, events] = await Promise.all([poll(path, signal), subscribe(path, signal)]);
  const progress = events.filter(event => event.type === 'progress');
  const lastSample = samples.at(-1);
  const lastEvent = events.at(-1);
  assert.deepEqual(progress.map(event => event.data.step), [1, 2, 3, 4, 5, 6]);
  assert.equal(lastEvent?.type, 'done');
  assert.equal(lastSample.status, 'COMPLETED');
  assert.equal(lastSample.status, lastEvent.data.status);
  assert.equal(lastSample.seq, lastEvent.data.seq);
  console.table(samples);
  console.log('SSE 进度事件编号', progress.map(event => event.id).join(', '));
  console.log('进度 GET 次数', { 轮询: samples.length, SSE: 1 });
} finally {
  await f.close();
}
