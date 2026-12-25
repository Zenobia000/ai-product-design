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

export type ChartFilter = { personaIds: string[]; taskIds: string[] }
export type ScreenGroup = {
  screenGroupId: string
  pageKey: string
  pageTitle: string | null
  openLayers: string[]
  viewport: Size
  scroll: Point
  representativeEvidenceId: string
  clickActionIds: string[]
  clickCount: number
  personaIds: string[]
  taskIds: string[]
}
export type ChartData = {
  metric: 'agent_click_density'
  filter: ChartFilter
  groups: ScreenGroup[]
  totals: { clickCount: number; personaCount: number; taskCount: number }
}
export type ChartSource = {
  attempts: Pick<Attempt, 'attemptId' | 'order'>[]
  actions: Action[]
  evidence: Evidence[]
}

const compare = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0)
const unique = (xs: string[]) => [...new Set(xs)].sort()

/** 只算 phase=task、kind=click、dispatched=true 的事件，一筆算一次（連點兩下也算一次）。 */
export function chartData({ attempts, actions, evidence }: ChartSource, filter: ChartFilter): ChartData {
  const orders = new Map(attempts.map((a) => [a.attemptId, a.order]))
  const order = (x: { attemptId: string }) => orders.get(x.attemptId) ?? Number.NaN
  const inScope = (x: { phase: string; personaId: string; taskId: string }) =>
    x.phase === 'task' && filter.personaIds.includes(x.personaId) && filter.taskIds.includes(x.taskId)
  const shots = evidence.filter(inScope).sort(
    (a, b) => order(a) - order(b) || compare(a.capturedAt, b.capturedAt) || compare(a.evidenceId, b.evidenceId),
  )
  const clicks = actions
    .filter((a) => inScope(a) && a.kind === 'click' && a.dispatched)
    .sort((a, b) => order(a) - order(b) || a.sequence - b.sequence)

  const groups = new Map<string, ScreenGroup>()
  for (const e of shots) {
    if (groups.has(e.screenGroupId)) continue
    const own = clicks.filter((c) => c.click?.screenGroupId === e.screenGroupId)
    groups.set(e.screenGroupId, {
      screenGroupId: e.screenGroupId,
      pageKey: e.state.pageKey,
      pageTitle: e.pageTitle,
      openLayers: e.state.openLayers,
      viewport: e.viewport,
      scroll: e.scroll,
      representativeEvidenceId: e.evidenceId,
      clickActionIds: own.map((c) => c.actionId),
      clickCount: own.length,
      personaIds: unique(own.map((c) => c.personaId)),
      taskIds: unique(own.map((c) => c.taskId)),
    })
  }
  return {
    metric: 'agent_click_density',
    filter,
    groups: [...groups.values()],
    totals: {
      clickCount: clicks.length,
      personaCount: new Set(clicks.map((c) => c.personaId)).size,
      taskCount: new Set(clicks.map((c) => c.taskId)).size,
    },
  }
}

type Labelled = Pick<ScreenGroup, 'screenGroupId' | 'pageTitle' | 'pageKey' | 'openLayers' | 'scroll'>

/** 分頁標題（沒有就用路徑），加上捲動位置與開啟的彈窗，讓同一頁的不同狀態分得開。 */
export const screenGroupLabel = (g: Omit<Labelled, 'screenGroupId'>): string =>
  [
    g.pageTitle ?? new URL(g.pageKey).pathname,
    g.scroll.y > 0 && `往下捲 ${g.scroll.y} px`,
    g.openLayers.length > 0 && `開啟：${g.openLayers.join('、')}`,
  ].filter(Boolean).join('・')

/** 同名的畫面加序號。請傳未篩選的全部畫面，名稱才不會隨篩選改變。 */
export function screenGroupNames(groups: Labelled[]): Map<string, string> {
  const names = new Map<string, string>()
  const used = new Map<string, number>()
  for (const g of groups) {
    const label = screenGroupLabel(g)
    const n = (used.get(label) ?? 0) + 1
    used.set(label, n)
    names.set(g.screenGroupId, n > 1 ? `${label}（${n}）` : label)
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
