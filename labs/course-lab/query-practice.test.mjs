import { after, before, test } from 'node:test';
import assert from 'node:assert/strict';
import { once } from 'node:events';
import { createApp } from './server/app.mjs';
import { seed } from './server/fixtures.mjs';
import { MemoryStore } from './server/memory-store.mjs';

let server;
let base;

before(async () => {
  const store = new MemoryStore();
  await seed(store, 'classroom-test-password');
  server = createApp({ store }).listen(0, '127.0.0.1');
  await once(server, 'listening');
  base = 'http://127.0.0.1:' + server.address().port;
});

after(async () => {
  if (!server?.listening) return;
  await new Promise((resolve, reject) => {
    server.close(error => error ? reject(error) : resolve());
  });
});

test('合法条件无匹配时返回空列表', async () => {
  const response = await fetch(base + '/api/cases?industry=not-in-fixture');
  assert.equal(response.status, 200);
  assert.deepEqual(await response.json(), { items: [], total: 0 });
});

test('非法难度返回参数错误', async () => {
  const response = await fetch(base + '/api/cases?difficulty=unknown');
  assert.equal(response.status, 400);
  const body = await response.json();
  assert.equal(body.error.code, 'VALIDATION_ERROR');
});

