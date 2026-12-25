// 內測報告的結果統計。移植自 1→100 專案 src/report/model.ts；不改變、不補造任何資料。
import { reasonLabel, type Result } from './labels'
import type { Action, Attempt, Click, Issue } from './types'

const RANK = { blocker: 0, major: 1, minor: 2 }

/** 依嚴重度排序，同級維持原順序；編號在清單與圖表一致。 */
export const numberIssues = <T extends Pick<Issue, 'severity'>>(issues: T[]): (T & { number: number })[] =>
  [...issues].sort((a, b) => RANK[a.severity] - RANK[b.severity]).map((issue, i) => ({ ...issue, number: i + 1 }))

/** 這個問題影響到哪幾位人設；圈的大小與「{n}／{總數} 位人設」都用它。 */
export function affectedPersonaIds(issue: Pick<Issue, 'affected_attempt_ids'>, attempts: Pick<Attempt, 'attempt_id' | 'persona_id'>[]): string[] {
  const personas = attempts.filter((a) => issue.affected_attempt_ids.includes(a.attempt_id)).map((a) => a.persona_id)
  return [...new Set(personas)]
}

/** 問題編號的位置：相關操作中第一個有點擊座標的；都沒有才看重現步驟，因為重現步驟的開頭常是正常的前置操作。 */
export function issueAnchor(issue: Pick<Issue, 'related_action_ids' | 'reproduction_steps'>, actions: Pick<Action, 'action_id' | 'click'>[]): Click | null {
  const clicks = new Map(actions.map((a) => [a.action_id, a.click]))
  const ids = [...issue.related_action_ids, ...issue.reproduction_steps.map((s) => s.action_id)]
  return ids.map((id) => clicks.get(id)).find((c) => c != null) ?? null
}

export const resultOf = (a: Pick<Attempt, 'outcome' | 'schedule_status'>): Result =>
  a.outcome ?? (a.schedule_status === 'interrupted' ? 'interrupted' : 'not_run')

/** 至少一項任務有「完成」或「未完成」的結果，才有可以分析的紀錄。 */
export const canAnalyze = (attempts: Pick<Attempt, 'outcome'>[]): boolean =>
  attempts.some((a) => a.outcome === 'completed' || a.outcome === 'not_completed')

export function reasonOf(a: Pick<Attempt, 'schedule_status' | 'schedule_reason' | 'outcome_reason'>): string {
  const reason = a.schedule_reason
  if (a.schedule_status === 'interrupted')
    return reason === 'user_stopped' ? '你停止測試時正在進行，不算成功或失敗' : `${reasonLabel(reason ?? '')}；當時正在進行，不算成功或失敗`
  if (a.schedule_status === 'not_run')
    return reason === 'user_stopped' ? '停止前還沒開始' : `${reasonLabel(reason ?? '')}；這一項還沒開始`
  return reasonLabel(a.outcome_reason ?? '')
}

export type InvalidRow = { result: Result; reason: string; message: string | null; attempts: Attempt[] }
const INVALID: Result[] = ['blocked_precondition', 'execution_error', 'interrupted', 'not_run']

/** 條件不足、執行錯誤、中斷、未執行：同狀態、同原因、同說明的合成一列。 */
export function invalidRows(attempts: Attempt[]): InvalidRow[] {
  const rows = new Map<string, InvalidRow>()
  for (const a of attempts) {
    const result = resultOf(a)
    if (!INVALID.includes(result)) continue
    const reason = reasonOf(a)
    const message = a.outcome_message === reason ? null : a.outcome_message
    const key = JSON.stringify([result, reason, message])
    const row = rows.get(key)
    if (row) row.attempts.push(a)
    else rows.set(key, { result, reason, message, attempts: [a] })
  }
  return [...rows.values()].sort((a, b) => INVALID.indexOf(a.result) - INVALID.indexOf(b.result))
}
