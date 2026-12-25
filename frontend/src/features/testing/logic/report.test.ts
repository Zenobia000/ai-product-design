import { expect, test } from 'vitest'
import { affectedPersonaIds, canAnalyze, invalidRows, issueAnchor, numberIssues } from './report'
import type { Attempt, Severity } from './types'

const attempt = (id: string, extra: Partial<Attempt> = {}): Attempt => ({
  attempt_id: id, persona_id: 'p1', task_id: 't1', order: 1, schedule_status: 'finished', schedule_reason: null,
  outcome: 'completed', outcome_reason: 'success_criteria_met', outcome_message: null, ...extra,
})

test('問題依嚴重度排序，同級維持原順序', () => {
  const issue = (id: string, severity: Severity) => ({ id, severity })
  expect(numberIssues([issue('a', 'minor'), issue('b', 'major'), issue('c', 'blocker'), issue('d', 'major')]).map((i) => `${i.number}${i.id}`))
    .toEqual(['1c', '2b', '3d', '4a'])
})

test('受影響人設不重複計算', () => {
  const attempts = [attempt('a1'), attempt('a2'), attempt('a3', { persona_id: 'p2' }), attempt('a4', { persona_id: 'p3' })]
  expect(affectedPersonaIds({ affected_attempt_ids: ['a1', 'a2', 'a3'] }, attempts)).toEqual(['p1', 'p2'])
})

test('問題編號標在出問題的操作上，不是重現步驟開頭的正常操作', () => {
  const click = (x: number) => ({ screen_group_id: 'g', point: { x, y: 0 } })
  const actions = [{ action_id: 'ok', click: click(1) }, { action_id: 'bad', click: click(2) }, { action_id: 'none', click: null }]
  const steps = [{ action_id: 'ok' }]
  expect(issueAnchor({ related_action_ids: ['bad'], reproduction_steps: steps }, actions)).toEqual(click(2))
  expect(issueAnchor({ related_action_ids: ['none'], reproduction_steps: steps }, actions)).toEqual(click(1))
  expect(issueAnchor({ related_action_ids: ['none'], reproduction_steps: [{ action_id: 'none' }] }, actions)).toBeNull()
})

test('沒有任何完成或未完成的結果就沒有可分析的紀錄', () => {
  expect(canAnalyze([attempt('a', { outcome: null }), attempt('b', { outcome: 'execution_error' })])).toBe(false)
  expect(canAnalyze([attempt('a', { outcome: 'not_completed' })])).toBe(true)
})

test('沒有有效結果的項目依狀態與原因合併、依固定順序排列', () => {
  const off = (id: string, schedule_status: Attempt['schedule_status']) =>
    attempt(id, { schedule_status, schedule_reason: 'user_stopped', outcome: null, outcome_reason: null })
  const rows = invalidRows([
    attempt('ok'), off('n1', 'not_run'), off('i', 'interrupted'), off('n2', 'not_run'),
    attempt('b', { outcome: 'blocked_precondition', outcome_reason: 'login_required' }),
  ])
  expect(rows.map((r) => [r.result, r.attempts.length])).toEqual([['blocked_precondition', 1], ['interrupted', 1], ['not_run', 2]])
  expect(rows[1]!.reason).toBe('你停止測試時正在進行，不算成功或失敗')
})
