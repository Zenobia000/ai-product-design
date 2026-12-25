// 代碼 → 畫面文字。原因與策略文字取自 catalog/（複製自 1→100 專案的契約目錄），這裡不另寫一份。
import reasonCatalog from './catalog/reason-codes.v1.json'
import strategyCatalog from './catalog/persona-strategy.v1.json'
import type { Action, Outcome, Point, Severity } from './types'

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

const DIRECTION: Record<string, string> = { up: '上', down: '下', left: '左', right: '右' }
const DESTINATION: Record<string, string> = {
  back: '返回上一頁',
  reload: '重新整理頁面',
  start_page: '回到起始頁',
  previous_tab: '回到上一個分頁',
}

export function actionText({ kind, target, params, click }: Pick<Action, 'kind' | 'target' | 'params' | 'click'>): string {
  const point = click?.point ?? (params.requested_point as Point | null | undefined)
  const name = target?.label
    ? `「${target.label}」`
    : point ? `畫面位置（${Math.round(point.x)}, ${Math.round(point.y)}）` : '沒有文字的項目'
  switch (kind) {
    case 'click': return `${params.click_count === 2 ? '連點兩下' : '點擊'}${name}`
    case 'type_text': return params.sensitive
      ? `在${name}輸入測試帳號的${params.credential_field === 'password' ? '密碼' : '帳號'}（內容不保存）`
      : params.text ? `在${name}輸入「${String(params.text)}」` : `清空${name}`
    case 'press_key': return `按下 ${String(params.key)} 鍵`
    case 'scroll': {
      const direction = DIRECTION[String(params.direction)]
      return direction && typeof params.amount_px === 'number' ? `往${direction}捲動 ${params.amount_px} px` : '捲動畫面'
    }
    case 'hover': return `把游標移到${name}`
    case 'select_option': return `在${name}選擇「${String(params.option_label)}」`
    case 'navigate': return DESTINATION[String(params.destination)] ?? '換頁'
    case 'respond_dialog': return params.response === 'accept' ? '在對話框按下確定' : '在對話框按下取消'
  }
}

const NOT_DONE: Record<Action['status'], string | null> = {
  succeeded: null,
  failed: '操作失敗',
  rejected: '操作被攔下',
  unknown: '已送出，但無法確認結果',
}

export function actionResult(a: Pick<Action, 'status' | 'error' | 'state_changed' | 'no_progress_streak'>): string {
  // 被攔下的操作沒有送出，不寫畫面有沒有改變。
  const changed = a.status === 'rejected' ? null : a.state_changed === null
    ? (a.status === 'succeeded' ? '無法確認畫面是否改變' : null)
    : a.state_changed ? '畫面有改變' : '畫面沒有改變'
  return [
    NOT_DONE[a.status],
    a.error?.message.replace(/。$/, ''),
    changed,
    a.no_progress_streak >= 2 && `連續 ${a.no_progress_streak} 次沒有進展`,
  ].filter(Boolean).join('，')
}

/** 只代表系統執行時間，不是真人完成任務的時間。 */
export function elapsedText(ms: number): string {
  const total = Math.max(0, Math.floor(ms / 1000))
  const hours = Math.floor(total / 3600)
  const two = (n: number) => String(n).padStart(2, '0')
  const minutes = Math.floor(total / 60)
  return `${hours ? `${hours} 小時 ${two(minutes % 60)}` : minutes} 分 ${two(total % 60)} 秒`
}
