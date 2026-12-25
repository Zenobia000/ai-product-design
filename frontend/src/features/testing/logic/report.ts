// 內測報告的整理。不改變、不補造任何資料。
import type { Issue, Report } from './types'

const RANK = { blocker: 0, major: 1, minor: 2 }

/** 先比嚴重度，同級比卡住的人設數（多的在前），再同維持原順序；編號各處一致。 */
export const numberIssues = <T extends Pick<Issue, 'severity' | 'affected_persona_ids'>>(issues: T[]): (T & { number: number })[] =>
  [...issues]
    .sort((a, b) => RANK[a.severity] - RANK[b.severity] || b.affected_persona_ids.length - a.affected_persona_ids.length)
    .map((issue, i) => ({ ...issue, number: i + 1 }))

/** 全部任務都跑完的人設數與總人設數。 */
export function finishedPersonas(results: Pick<Report['results'][number], 'persona_id' | 'status'>[]) {
  const done = new Map<string, boolean>()
  for (const r of results) done.set(r.persona_id, (done.get(r.persona_id) ?? true) && r.status === 'finished')
  return { finished: [...done.values()].filter(Boolean).length, total: done.size }
}
