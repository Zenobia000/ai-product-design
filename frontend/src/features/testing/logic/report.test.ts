import { expect, test } from 'vitest'
import { finishedPersonas, numberIssues } from './report'
import type { Severity } from './types'

test('問題依嚴重度排序，同級維持原順序', () => {
  const issue = (id: string, severity: Severity) => ({ id, severity })
  expect(numberIssues([issue('a', 'minor'), issue('b', 'major'), issue('c', 'blocker'), issue('d', 'major')]).map((i) => `${i.number}${i.id}`))
    .toEqual(['1c', '2b', '3d', '4a'])
})

test('一位人設要全部任務跑完才算跑完', () => {
  const r = (persona_id: string, status: 'finished' | 'interrupted') => ({ persona_id, status })
  expect(finishedPersonas([r('p1', 'finished'), r('p1', 'finished'), r('p2', 'finished'), r('p2', 'interrupted')]))
    .toEqual({ finished: 1, total: 2 })
})
