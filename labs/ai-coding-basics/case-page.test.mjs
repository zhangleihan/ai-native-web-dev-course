import { test } from 'node:test';
import assert from 'node:assert/strict';

const useStarter = process.env.USE_STARTER === '1';
const { readCasePage } = useStarter
  ? await import('./dist/starter.mjs')
  : await import('./dist/case-page.mjs');

const item = { id: 'case-1', title: '链路中断', difficulty: 'beginner' };
const rejected = { ok: false, code: 'INVALID_CASE_PAGE' };

test('接受正常列表', () => {
  const page = { items: [item], total: 1 };
  assert.deepEqual(readCasePage(page), { ok: true, page });
});

test('保留合法空结果', () => {
  const page = { items: [], total: 0 };
  assert.deepEqual(readCasePage(page), { ok: true, page });
});

test('接受总数大于本页条数的分页结果', () => {
  const page = { items: [item], total: 12 };
  assert.deepEqual(readCasePage(page), { ok: true, page });
});

test('拒绝 null', () => {
  assert.deepEqual(readCasePage(null), rejected);
});

test('拒绝非数组的 items', () => {
  assert.deepEqual(readCasePage({ items: '[]', total: 0 }), rejected);
});

test('拒绝未定义的难度', () => {
  assert.deepEqual(readCasePage({ items: [{ ...item, difficulty: 'easy' }], total: 1 }), rejected);
});

test('拒绝空白标题', () => {
  assert.deepEqual(readCasePage({ items: [{ ...item, title: ' ' }], total: 1 }), rejected);
});

test('拒绝字符串总数', () => {
  assert.deepEqual(readCasePage({ items: [], total: '0' }), rejected);
});

test('拒绝小于当前条数的总数', () => {
  assert.deepEqual(readCasePage({ items: [item], total: 0 }), rejected);
});
