// 點擊圖的座標換算與統計。移植自 1→100 專案 src/shared/chart-data.ts。
import type { Action, Attempt, Evidence, Point, Size } from './types'

// 座標：視窗 CSS px → 截圖 px → 顯示 px；頁面座標另加捲動。
export const toImage = (p: Point, viewport: Size, image: Size): Point => ({
  x: (p.x * image.width) / viewport.width,
  y: (p.y * image.height) / viewport.height,
})
export const toDisplay = (p: Point, viewport: Size, shown: Size): Point => ({
  x: (p.x * shown.width) / viewport.width,
  y: (p.y * shown.height) / viewport.height,
})
export const toPage = (p: Point, scroll: Point): Point => ({ x: p.x + scroll.x, y: p.y + scroll.y })

export type ChartFilter = { persona_ids: string[]; task_ids: string[] }
export type ScreenGroup = {
  screen_group_id: string
  page_key: string
  page_title: string | null
  open_layers: string[]
  viewport: Size
  scroll: Point
  representative_evidence_id: string
  click_action_ids: string[]
  click_count: number
  persona_ids: string[]
  task_ids: string[]
}
export type ChartData = {
  metric: 'agent_click_density'
  filter: ChartFilter
  groups: ScreenGroup[]
  totals: { click_count: number; persona_count: number; task_count: number }
}
export type ChartSource = {
  attempts: Pick<Attempt, 'attempt_id' | 'order'>[]
  actions: Action[]
  evidence: Evidence[]
}

const compare = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0)
const unique = (xs: string[]) => [...new Set(xs)].sort()

/** 只算 phase=task、kind=click、dispatched=true 的事件，一筆算一次（連點兩下也算一次）。 */
export function chartData({ attempts, actions, evidence }: ChartSource, filter: ChartFilter): ChartData {
  const orders = new Map(attempts.map((a) => [a.attempt_id, a.order]))
  const order = (x: { attempt_id: string }) => orders.get(x.attempt_id) ?? Number.NaN
  const inScope = (x: { phase: string; persona_id: string; task_id: string }) =>
    x.phase === 'task' && filter.persona_ids.includes(x.persona_id) && filter.task_ids.includes(x.task_id)
  const shots = evidence.filter(inScope).sort(
    (a, b) => order(a) - order(b) || compare(a.captured_at, b.captured_at) || compare(a.evidence_id, b.evidence_id),
  )
  const clicks = actions
    .filter((a) => inScope(a) && a.kind === 'click' && a.dispatched)
    .sort((a, b) => order(a) - order(b) || a.sequence - b.sequence)

  const groups = new Map<string, ScreenGroup>()
  for (const e of shots) {
    if (groups.has(e.screen_group_id)) continue
    const own = clicks.filter((c) => c.click?.screen_group_id === e.screen_group_id)
    groups.set(e.screen_group_id, {
      screen_group_id: e.screen_group_id,
      page_key: e.state.page_key,
      page_title: e.page_title,
      open_layers: e.state.open_layers,
      viewport: e.viewport,
      scroll: e.scroll,
      representative_evidence_id: e.evidence_id,
      click_action_ids: own.map((c) => c.action_id),
      click_count: own.length,
      persona_ids: unique(own.map((c) => c.persona_id)),
      task_ids: unique(own.map((c) => c.task_id)),
    })
  }
  return {
    metric: 'agent_click_density',
    filter,
    groups: [...groups.values()],
    totals: {
      click_count: clicks.length,
      persona_count: new Set(clicks.map((c) => c.persona_id)).size,
      task_count: new Set(clicks.map((c) => c.task_id)).size,
    },
  }
}

type Labelled = Pick<ScreenGroup, 'screen_group_id' | 'page_title' | 'page_key' | 'open_layers' | 'scroll'>

/** 分頁標題（沒有就用路徑），加上捲動位置與開啟的彈窗，讓同一頁的不同狀態分得開。 */
export const screenGroupLabel = (g: Omit<Labelled, 'screen_group_id'>): string =>
  [
    g.page_title ?? new URL(g.page_key).pathname,
    g.scroll.y > 0 && `往下捲 ${g.scroll.y} px`,
    g.open_layers.length > 0 && `開啟：${g.open_layers.join('、')}`,
  ].filter(Boolean).join('・')

/** 同名的畫面加序號。請傳未篩選的全部畫面，名稱才不會隨篩選改變。 */
export function screenGroupNames(groups: Labelled[]): Map<string, string> {
  const names = new Map<string, string>()
  const used = new Map<string, number>()
  for (const g of groups) {
    const label = screenGroupLabel(g)
    const n = (used.get(label) ?? 0) + 1
    used.set(label, n)
    names.set(g.screen_group_id, n > 1 ? `${label}（${n}）` : label)
  }
  return names
}

// Agent 點擊密度：每次點擊權重 1，高斯半徑 40 CSS px（標準差為半徑的一半）。
// max 是這張畫面的最大值，也是顏色上限；沒有點擊時 max 為 0，不可畫熱度。
export const DENSITY = { radius: 40, cell: 4 }
export type Density = { columns: number; rows: number; values: Float64Array; max: number }

export function clickDensity(points: Point[], viewport: Size): Density {
  const { radius, cell } = DENSITY
  const sigma = radius / 2
  const reach = sigma * 4
  const columns = Math.ceil(viewport.width / cell)
  const rows = Math.ceil(viewport.height / cell)
  const values = new Float64Array(columns * rows)
  const weight = (dx: number, dy: number) => Math.exp(-(dx * dx + dy * dy) / (2 * sigma * sigma))
  const spots = new Map<string, Point & { count: number }>()
  for (const { x, y } of points) {
    const spot = spots.get(`${x},${y}`)
    if (spot) spot.count++
    else spots.set(`${x},${y}`, { x, y, count: 1 })
  }
  for (const s of spots.values()) {
    const lastRow = Math.min(rows - 1, Math.floor((s.y + reach) / cell))
    const lastColumn = Math.min(columns - 1, Math.floor((s.x + reach) / cell))
    for (let r = Math.max(0, Math.floor((s.y - reach) / cell)); r <= lastRow; r++)
      for (let c = Math.max(0, Math.floor((s.x - reach) / cell)); c <= lastColumn; c++) {
        const i = r * columns + c
        values[i] = (values[i] ?? 0) + s.count * weight((c + 0.5) * cell - s.x, (r + 0.5) * cell - s.y)
      }
  }
  // 格子中心不一定剛好落在點擊位置，所以點擊位置本身也要算，最大值才不會偏低。
  let max = 0
  for (const v of values) if (v > max) max = v
  for (const a of spots.values()) {
    let v = 0
    for (const b of spots.values()) v += b.count * weight(a.x - b.x, a.y - b.y)
    if (v > max) max = v
  }
  return { columns, rows, values, max }
}
