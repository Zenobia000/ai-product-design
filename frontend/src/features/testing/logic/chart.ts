// 卡點圖與點擊圖的座標與名稱。截圖尺寸一律取資料帶來的 viewport，不寫死。
import type { Action, Point, ScreenGroup } from './types'

/** 視窗 CSS px → 截圖上的百分比位置。 */
export const toPercent = (p: Point, viewport: { width: number; height: number }) => ({
  left: `${(p.x * 100) / viewport.width}%`,
  top: `${(p.y * 100) / viewport.height}%`,
})

/** 這張畫面上實際送出的點擊；persona 有給就只看那一位。 */
export function clicksOf(group: ScreenGroup, actions: Action[], persona?: string): Action[] {
  const ids = new Set(group.click_action_ids)
  return actions.filter((a) => ids.has(a.action_id) && a.click && (!persona || a.persona_id === persona))
}

type Labelled = Pick<ScreenGroup, 'screen_group_id' | 'page_title' | 'page_key' | 'open_layers' | 'scroll'>

/** 分頁標題（沒有就用路徑），加上捲動位置與開啟的彈窗，讓同一頁的不同狀態分得開。 */
export const screenGroupLabel = (g: Omit<Labelled, 'screen_group_id'>): string =>
  [
    g.page_title ?? g.page_key,
    g.scroll.y > 0 && `往下捲 ${g.scroll.y} px`,
    g.open_layers.length > 0 && `開啟：${g.open_layers.join('、')}`,
  ].filter(Boolean).join('・')

/** 同名的畫面加序號。請傳全部畫面，名稱才不會隨篩選改變。 */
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
