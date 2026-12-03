type Difficulty = 'beginner' | 'intermediate' | 'advanced';

type CaseSummary = {
  id: string;
  title: string;
  difficulty: Difficulty;
};

export type CasePage = { items: CaseSummary[]; total: number };

export type CasePageResult =
  | { ok: true; page: CasePage }
  | { ok: false; code: 'INVALID_CASE_PAGE' };

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function isCaseSummary(value: unknown): value is CaseSummary {
  if (!isRecord(value)) return false;
  return typeof value.id === 'string' && value.id.trim() !== ''
    && typeof value.title === 'string' && value.title.trim() !== ''
    && (value.difficulty === 'beginner'
      || value.difficulty === 'intermediate'
      || value.difficulty === 'advanced');
}

export function readCasePage(input: unknown): CasePageResult {
  const invalid = { ok: false, code: 'INVALID_CASE_PAGE' } as const;
  if (!isRecord(input)) return invalid;

  const { items, total } = input;
  if (!Array.isArray(items) || !items.every(isCaseSummary)) return invalid;
  if (typeof total !== 'number' || !Number.isSafeInteger(total) || total < items.length) {
    return invalid;
  }

  return { ok: true, page: { items, total } };
}
