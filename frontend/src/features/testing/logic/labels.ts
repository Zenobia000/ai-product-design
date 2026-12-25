// 代碼 → 畫面文字。原因與策略文字取自 catalog/（複製自 1→100 專案的契約目錄），這裡不另寫一份。
import reasonCatalog from './catalog/reason-codes.v1.json'
import strategyCatalog from './catalog/persona-strategy.v1.json'
import type { Action, Outcome, Severity } from './types'

const lookup = (list: { code: string; label: string }[]) => {
  const map = new Map(list.map((x) => [x.code, x.label]))
  return (code: string) => map.get(code) ?? '原因不明'
}
export const reasonLabel = lookup(reasonCatalog.reasons)
/** 任務為什麼停下；另可為條件不足與執行錯誤的原因。 */
export const stopLabel = lookup([...reasonCatalog.reasons, ...reasonCatalog.loopStopReasons])
export const reviewLabel = lookup(reasonCatalog.reviewReasons)
export const previewLabel = lookup(reasonCatalog.previewLimits)

export type Result = Outcome | 'interrupted' | 'not_run'
export const RESULT: Record<Result, string> = {
  completed: '完成',
  not_completed: '未完成',
  blocked_precondition: '條件不足',
  execution_error: '執行錯誤',
  interrupted: '中斷',
  not_run: '未執行',
}
export const SEVERITY: Record<Severity, string> = { blocker: '阻斷', major: '重大阻礙', minor: '輕微困擾' }
export const VERDICT = { met: '達成', not_met: '沒有達成', uncertain: '無法確認' }
export const LEVEL = { low: '低', medium: '中', high: '高' }
export const STAGE = {
  waiting: '準備中',
  checking_start_conditions: '檢查起始條件',
  executing_task: '正在操作',
  judging_result: '正在判定結果',
  stopping: '停止中',
  ended: '已結束',
}

/** 公開貼文不算真人資料，所以只說有幾則依據，不說「已校準」。 */
export const groundedLabel = (groundedIn: unknown[]): string =>
  groundedIn.length > 0 ? `有依據 ${groundedIn.length} 則` : '沒有依據'

const snake = (name: string) => name.replace(/[A-Z]/g, (c) => `_${c.toLowerCase()}`)

export function strategyText(strategy: Record<string, string | number | boolean>): string {
  const label = (field: string) =>
    strategyCatalog.fields.find((f) => f.field === field)?.options.find((o) => o.value === strategy[snake(field)])?.label ?? ''
  return `${label('scanScope')}，${label('entryPreference')}；${label('labelMatching')}。${label('switchAfter')}沒反應就換方法，${label('giveUpAfter')}走不通就放棄；送出前：${label('reviewBeforeSubmit')}。`
}

type Described = Pick<Action, 'kind' | 'target'> & { click?: Pick<NonNullable<Action['click']>, 'click_count' | 'point'> | null }

/** 契約的操作紀錄沒有輸入內容、按鍵、捲動方向與選項，所以這幾種只寫做了什麼。 */
export function actionText({ kind, target, click }: Described): string {
  const name = target?.label
    ? `「${target.label}」`
    : click ? `畫面位置（${Math.round(click.point.x)}, ${Math.round(click.point.y)}）` : '沒有文字的項目'
  switch (kind) {
    case 'click': return `${click?.click_count === 2 ? '連點兩下' : '點擊'}${name}`
    case 'type_text': return `在${name}輸入文字`
    case 'press_key': return '按下鍵盤按鍵'
    case 'scroll': return '捲動畫面'
    case 'hover': return `把游標移到${name}`
    case 'select_option': return `在${name}選擇選項`
    case 'navigate': return '換頁'
    case 'respond_dialog': return '回應對話框'
  }
}

const NOT_DONE: Record<Action['status'], string | null> = {
  succeeded: null,
  failed: '操作失敗',
  rejected: '操作被攔下',
  unknown: '已送出，但無法確認結果',
}
const PROGRESS: Record<Action['progress_result'], string> = {
  progress: '有進展',
  no_progress: '沒有進展',
  indeterminate: '無法確認是否有進展',
}

export function actionResult(a: Pick<Action, 'status' | 'error' | 'progress_result'>): string {
  // 被攔下的操作沒有送出，不寫有沒有進展。
  return [NOT_DONE[a.status], a.error?.message.replace(/。$/, ''), a.status === 'rejected' ? null : PROGRESS[a.progress_result]]
    .filter(Boolean).join('，')
}

/** 只代表系統執行時間，不是真人完成任務的時間。 */
export function elapsedText(ms: number): string {
  const total = Math.max(0, Math.floor(ms / 1000))
  const hours = Math.floor(total / 3600)
  const two = (n: number) => String(n).padStart(2, '0')
  const minutes = Math.floor(total / 60)
  return `${hours ? `${hours} 小時 ${two(minutes % 60)}` : minutes} 分 ${two(total % 60)} 秒`
}
