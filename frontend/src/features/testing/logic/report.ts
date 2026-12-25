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

/** 被測試工具擋下的連線（契約 §3.4）。host 是受測網頁自己選的字串，只當純文字顯示。 */
export type Blocked = { host: string; port: number; reason: 'not_allowed' | 'internal_address' | 'port_not_allowed'; count: number }
/** 舊資料與還沒更新型別的後端沒有這個欄位。 */
export type MaybeBlocked = { blocked_connections?: Blocked[] | null }

export const BLOCKED_REASON: Record<Blocked['reason'], string> = {
  not_allowed: '不在可連線的範圍', internal_address: '內部網路位址', port_not_allowed: '不允許的連接埠',
}

/** 整輪合併：同一個位置與原因只列一次，次數相加。 */
export function blockedConnections(results: object[]): Blocked[] {
  const all = new Map<string, Blocked>()
  for (const b of results.flatMap((r) => (r as MaybeBlocked).blocked_connections ?? [])) {
    const key = JSON.stringify([b.host, b.port, b.reason])
    all.set(key, { ...b, count: b.count + (all.get(key)?.count ?? 0) })
  }
  return [...all.values()]
}

/** 後端給的測試環境提醒，原文顯示。契約併入、型別重生後直接讀 issue.environment_note。 */
export const environmentNote = (issue: object) => (issue as { environment_note?: string | null }).environment_note;
