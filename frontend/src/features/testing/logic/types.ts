// 內測純邏輯用到的欄位子集。公開 API 一律 snake_case（tester 的 camelCase 由 backend 轉換）。
// 欄位以之後的 openapi.json 為準；產生型別後換掉這裡的手寫宣告。

export type Point = { x: number; y: number }
export type Size = { width: number; height: number }

export type Severity = 'blocker' | 'major' | 'minor'
export type Phase = 'preparation' | 'task'
export type Outcome = 'completed' | 'not_completed' | 'blocked_precondition' | 'execution_error'
export type ActionKind =
  | 'click' | 'type_text' | 'press_key' | 'scroll' | 'hover' | 'select_option' | 'navigate' | 'respond_dialog'

export type Click = { point: Point; screen_group_id: string }

export type Action = {
  action_id: string
  attempt_id: string
  persona_id: string
  task_id: string
  phase: Phase
  sequence: number
  kind: ActionKind
  dispatched: boolean
  click: Click | null
  target: { label: string | null } | null
  params: Record<string, unknown>
  status: 'succeeded' | 'failed' | 'rejected' | 'unknown'
  state_changed: boolean | null
  no_progress_streak: number
  error: { message: string } | null
}

export type Evidence = {
  evidence_id: string
  attempt_id: string
  persona_id: string
  task_id: string
  phase: Phase
  captured_at: string
  page_title: string | null
  viewport: Size
  scroll: Point
  state: { page_key: string; open_layers: string[] }
  screen_group_id: string
}

export type Attempt = {
  attempt_id: string
  persona_id: string
  task_id: string
  order: number
  schedule_status: 'pending' | 'running' | 'finished' | 'interrupted' | 'not_run'
  schedule_reason: string | null
  outcome: Outcome | null
  outcome_reason: string | null
  outcome_message: string | null
}

export type Issue = {
  issue_id: string
  severity: Severity
  affected_attempt_ids: string[]
  related_action_ids: string[]
  reproduction_steps: { action_id: string }[]
}
