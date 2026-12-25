import { describe, expect, test } from 'vitest'
import { chartData, clickDensity, DENSITY, screenGroupNames, toDisplay, toImage, toPage, type ChartFilter } from './chart'
import type { Action, Evidence } from './types'

const VIEWPORT = { width: 1280, height: 800 }
const at = (d: ReturnType<typeof clickDensity>, x: number, y: number) =>
  d.values[Math.floor(y / DENSITY.cell) * d.columns + Math.floor(x / DENSITY.cell)]!

test('座標換算：等比例、不取整數，頁面座標加上捲動', () => {
  expect(toDisplay({ x: 321.5, y: 77.25 }, VIEWPORT, { width: 640, height: 400 })).toEqual({ x: 160.75, y: 38.625 })
  expect(toImage({ x: 640, y: 524 }, VIEWPORT, VIEWPORT)).toEqual({ x: 640, y: 524 })
  expect(toPage({ x: 640, y: 524 }, { x: 10, y: 600 })).toEqual({ x: 650, y: 1124 })
})

describe('點擊密度', () => {
  test('沒有點擊就沒有熱度', () => {
    const d = clickDensity([], VIEWPORT)
    expect(d.max).toBe(0)
    expect(d.values.every((v) => v === 0)).toBe(true)
  })
  test('同一點每點一次加 1；位置不在格子中心也不會偏低', () => {
    expect(clickDensity([{ x: 161, y: 63 }], VIEWPORT).max).toBeCloseTo(1)
    expect(clickDensity(Array.from({ length: 11 }, () => ({ x: 161, y: 63 })), VIEWPORT).max).toBeCloseTo(11)
  })
  test('最濃處在點擊位置，40 px 外明顯變淡，遠處為 0', () => {
    const d = clickDensity([{ x: 640, y: 524 }], VIEWPORT)
    expect(at(d, 640, 524)).toBeGreaterThan(0.98)
    expect(at(d, 680, 524)).toBeLessThan(0.15)
    expect(at(d, 900, 524)).toBe(0)
  })
  test('兩個相鄰點擊會疊加，相距很遠則各自為 1', () => {
    expect(clickDensity([{ x: 100, y: 100 }, { x: 110, y: 100 }], VIEWPORT).max).toBeGreaterThan(1.8)
    expect(clickDensity([{ x: 100, y: 100 }, { x: 900, y: 600 }], VIEWPORT).max).toBeCloseTo(1)
  })
  test('邊緣的點擊不會超出範圍或繞到另一側', () => {
    const d = clickDensity([{ x: 0, y: 0 }, { x: 1280, y: 800 }], VIEWPORT)
    expect(d.values).toHaveLength(320 * 200)
    expect(at(d, 1279, 0)).toBe(0)
    expect(at(d, 0, 799)).toBe(0)
  })
})

describe('統計規則', () => {
  const shot = (id: string, group: string, y = 0, extra: Partial<Evidence> = {}): Evidence => ({
    evidence_id: id, screen_group_id: group, attempt_id: 'a1', persona_id: 'p1', task_id: 't1', phase: 'task', captured_at: id,
    page_title: null, viewport: VIEWPORT, scroll: { x: 0, y }, state: { page_key: 'http://x/', open_layers: [] }, ...extra,
  })
  const click = (id: string, group: string, extra: Partial<Action> = {}): Action => ({
    action_id: id, attempt_id: 'a1', persona_id: 'p1', task_id: 't1', phase: 'task', kind: 'click', dispatched: true,
    status: 'succeeded', sequence: 1, click: { screen_group_id: group, point: { x: 1, y: 1 } }, target: null, params: {},
    state_changed: null, no_progress_streak: 0, error: null, ...extra,
  })
  const run = (evidence: Evidence[], actions: Action[], filter: ChartFilter = { persona_ids: ['p1', 'p2'], task_ids: ['t1'] }) =>
    chartData({ attempts: [{ attempt_id: 'a1', order: 1 }, { attempt_id: 'a2', order: 2 }], evidence, actions }, filter)

  test('同一網址但捲動位置不同，點擊不會疊到另一張畫面', () => {
    const c = run([shot('e1', 'top'), shot('e2', 'down', 600)], [click('c1', 'top'), click('c2', 'down'), click('c3', 'down')])
    expect(c.groups.map((g) => [g.screen_group_id, g.scroll.y, g.click_action_ids])).toEqual([['top', 0, ['c1']], ['down', 600, ['c2', 'c3']]])
  })
  test('失敗但已送出的點擊要算；攔下、準備階段與其他操作不算', () => {
    const c = run([shot('e1', 'top')], [
      click('failed', 'top', { status: 'failed' }),
      click('rejected', 'top', { status: 'rejected', dispatched: false, click: null }),
      click('prep', 'top', { phase: 'preparation' }),
      click('scroll', 'top', { kind: 'scroll', click: null }),
    ])
    expect(c.groups[0]!.click_action_ids).toEqual(['failed'])
    expect(c.totals).toEqual({ click_count: 1, persona_count: 1, task_count: 1 })
  })
  test('篩選是人設且任務；沒選就是零筆；看過但沒點的畫面仍列出', () => {
    const evidence = [shot('e1', 'top'), shot('e2', 'other', 0, { attempt_id: 'a2', persona_id: 'p2' })]
    const actions = [click('c1', 'top')]
    expect(run(evidence, actions).groups.map((g) => g.click_count)).toEqual([1, 0])
    expect(run(evidence, actions, { persona_ids: ['p2'], task_ids: ['t1'] }).totals.click_count).toBe(0)
    expect(run(evidence, actions, { persona_ids: ['p1'], task_ids: [] }).groups).toEqual([])
  })
  test('同名畫面加序號；捲動與彈窗讓名稱分開', () => {
    const groups = run([
      shot('e1', 'g1', 0, { page_title: '同名' }),
      shot('e2', 'g2', 0, { page_title: '同名' }),
      shot('e3', 'g3', 600, { state: { page_key: 'http://x/a', open_layers: ['選單'] } }),
    ], []).groups
    expect([...screenGroupNames(groups).values()]).toEqual(['同名', '同名（2）', '/a・往下捲 600 px・開啟：選單'])
  })
})
