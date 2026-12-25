// 內測純邏輯用到的欄位子集。名稱照 tester 的 JSON Schema（camelCase）。
// 假設：公開 API 的報告回應格式未定（畫面規格 §6 G11）；定案後改用 openapi 產生的型別。

export type Point = { x: number; y: number }
export type Size = { width: number; height: number }

export type Severity = 'blocker' | 'major' | 'minor'
export type Phase = 'preparation' | 'task'
export type Outcome = 'completed' | 'not_completed' | 'blocked_precondition' | 'execution_error'
export type ActionKind =
  | 'click' | 'type_text' | 'press_key' | 'scroll' | 'hover' | 'select_option' | 'navigate' | 'respond_dialog'

export type Click = { point: Point; screenGroupId: string }

export type Action = {
  actionId: string
  attemptId: string
  personaId: string
  taskId: string
  phase: Phase
  sequence: number
  kind: ActionKind
  dispatched: boolean
  click: Click | null
  target: { label: string | null } | null
  params: Record<string, unknown>
  status: 'succeeded' | 'failed' | 'rejected' | 'unknown'
  stateChanged: boolean | null
  noProgressStreak: number
  error: { message: string } | null
}

export type Evidence = {
  evidenceId: string
  attemptId: string
  personaId: string
  taskId: string
  phase: Phase
  capturedAt: string
  pageTitle: string | null
  viewport: Size
  scroll: Point
  state: { pageKey: string; openLayers: string[] }
  screenGroupId: string
}

export type Attempt = {
  attemptId: string
  personaId: string
  taskId: string
  order: number
  scheduleStatus: 'pending' | 'running' | 'finished' | 'interrupted' | 'not_run'
  scheduleReason: string | null
  outcome: Outcome | null
  outcomeReason: string | null
  outcomeMessage: string | null
}

export type Issue = {
  issueId: string
  severity: Severity
  affectedAttemptIds: string[]
  relatedActionIds: string[]
  reproductionSteps: { actionId: string }[]
}
