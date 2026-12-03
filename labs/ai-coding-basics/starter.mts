import type { CasePage, CasePageResult } from './case-page.mjs';

// 教学起点。它能通过编译，但没有检查响应内容。
export function readCasePage(input: unknown): CasePageResult {
  return { ok: true, page: input as CasePage };
}
