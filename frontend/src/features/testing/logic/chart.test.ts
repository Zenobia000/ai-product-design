import { expect, test } from 'vitest'
import { clicksOf, screenGroupNames, toPercent } from './chart'
import type { Action, ScreenGroup } from './types'

const group = (id: string, extra: Partial<ScreenGroup> = {}) => ({
  screen_group_id: id, page_key: '/a', page_title: null, open_layers: [], scroll: { x: 0, y: 0 }, click_action_ids: [], ...extra,
}) as unknown as ScreenGroup
const action = (id: string, persona: string, clicked = true) =>
  ({ action_id: id, persona_id: persona, click: clicked ? { point: { x: 1, y: 1 } } : null }) as unknown as Action

test('座標依資料的 viewport 換成百分比，手機尺寸也一樣', () => {
  expect(toPercent({ x: 640, y: 200 }, { width: 1280, height: 800 })).toEqual({ left: '50%', top: '25%' })
  expect(toPercent({ x: 195, y: 211 }, { width: 390, height: 844 })).toEqual({ left: '50%', top: '25%' })
})

test('只列這張畫面上的點擊，可以只看一位人設', () => {
  const g = group('g', { click_action_ids: ['c1', 'c2', 'c3'] })
  const actions = [action('c1', 'p1'), action('c2', 'p2'), action('c3', 'p1', false), action('other', 'p1')]
  expect(clicksOf(g, actions).map((a) => a.action_id)).toEqual(['c1', 'c2'])
  expect(clicksOf(g, actions, 'p2').map((a) => a.action_id)).toEqual(['c2'])
})

test('同名畫面加序號；捲動與彈窗讓名稱分開', () => {
  const names = screenGroupNames([
    group('g1', { page_title: '同名' }),
    group('g2', { page_title: '同名' }),
    group('g3', { scroll: { x: 0, y: 600 }, open_layers: ['選單'] }),
  ])
  expect([...names.values()]).toEqual(['同名', '同名（2）', '/a・往下捲 600 px・開啟：選單'])
})
