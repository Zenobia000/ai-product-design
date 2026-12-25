import { expect, test } from 'vitest'
import { finishedPersonas, numberIssues } from './report'
import type { Severity } from './types'

test('問題先比嚴重度，再比卡住的人設數，再同維持原順序', () => {
  const issue = (id: string, severity: Severity, people = 1) => ({ id, severity, affected_persona_ids: Array<string>(people).fill('p') })
  expect(numberIssues([issue('a', 'minor', 3), issue('b', 'major'), issue('c', 'blocker'), issue('d', 'major', 2), issue('e', 'major')]).map((i) => `${i.number}${i.id}`))
    .toEqual(['1c', '2d', '3b', '4e', '5a'])
})

test('一位人設要全部任務跑完才算跑完', () => {
  const r = (persona_id: string, status: 'finished' | 'interrupted') => ({ persona_id, status })
  expect(finishedPersonas([r('p1', 'finished'), r('p1', 'finished'), r('p2', 'finished'), r('p2', 'interrupted')]))
    .toEqual({ finished: 1, total: 2 })
})
