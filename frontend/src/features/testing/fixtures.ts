/** 內測的假資料（MSW 與測試共用）。一律用中性名稱。 */
import type { Schemas } from "../../shared/api/types";

type DocState = "none" | "draft" | "confirmed";

const person = (n: number, name: string): Schemas["TestPersona"] => ({
  id: `per_demo-${n}`, name, age: 20 + n * 10, role: "讀者", background: "偶爾使用", goal: "預約一個座位", grounded_in: [], is_synthetic: true,
  source_persona_id: null, product_familiarity: "low", operation_experience: "medium", exploration_patience: "medium",
  strategy: { scan_scope: "viewport_first", entry_preference: "navigation_first", label_matching: "literal", switch_after: 2, give_up_after: 4, review_before_submit: false },
  strategy_summary: "先看選單，走不通就換方法",
});

const version = (state: DocState) => ({ version: state === "none" ? 0 : 1, status: state, job: { status: "idle" as const }, stale: false, stale_reasons: [], based_on: [] });

export const personaSet = (state: DocState): Schemas["PersonaSet"] => ({
  ...version(state), personas: state === "none" ? [] : [person(1, "範例人設一"), person(2, "範例人設二")], assumptions: [],
});

export const testPlan = (state: DocState): Schemas["TestPlan"] => ({
  ...version(state), persona_version: state === "none" ? null : 1, review_items: [],
  tasks: state === "none" ? [] : [{
    id: "tsk_demo-1", name: "預約座位", goal: "預約明天下午的一個座位", start_path: "/", available_data: [], stop_boundaries: [], acceptance_refs: [],
    success_criteria: [{ id: "crt_demo-1", description: "看到預約成功的訊息", check: "visible_text", expected: "預約成功" }],
    max_actions: 30, no_progress_limit: 4,
  }],
});

export const flow: Schemas["Flow"] = { phase: "testing", last_event_id: 0, default_run_budget_usd: 5, actions: [], active_run_id: null, paused_run_id: null, back_targets: [], blockers: [] };

const RUN_STATUS = {
  "run_demo-running": "running", "run_demo-paused": "paused_budget", "run_demo-completed": "completed",
  "run_demo-stopped": "stopped", "run_demo-failed": "failed", "run_demo-analyzing": "completed",
} as const;
export type DemoRunId = keyof typeof RUN_STATUS;

/** 一輪的狀態由編號決定（與後端假資料的編號相同）。 */
export function testRun(id: DemoRunId): Schemas["Run"] {
  const status = RUN_STATUS[id];
  const ended = status === "completed" || status === "stopped" || status === "failed";
  const second = status === "completed" ? "finished" : status === "running" ? "running" : "interrupted";
  return {
    id, project_id: "demo-upload", status, target_version: 1, persona_version: 1, plan_version: 1,
    reason_code: status === "failed" ? "interrupted" : null, message: status === "failed" ? "服務中斷過，工作沒有跑完" : null,
    analysis: { status: id === "run_demo-analyzing" ? "running" : ended ? "completed" : "not_started", message: null },
    progress: {
      stage: status === "running" ? "executing_task" : status === "paused_budget" ? "paused" : "ended",
      current_persona_id: status === "running" ? "per_demo-2" : null,
      last_reason: status === "running" ? "首頁沒有看到預約，先往下找。" : null,
      action_count: 3,
      personas: [
        { persona_id: "per_demo-1", name: "範例人設一", status: "finished", tasks_done: 1, tasks_total: 1, action_count: 2 },
        { persona_id: "per_demo-2", name: "範例人設二", status: second, tasks_done: second === "finished" ? 1 : 0, tasks_total: 1, action_count: 1 },
      ],
    },
    cost_usd: status === "paused_budget" ? 5.02 : 1.84, budget_usd: 5, created_at: "2026-12-25T08:00:00Z",
    started_at: "2026-12-25T08:00:00Z", ended_at: ended ? "2026-12-25T08:10:00Z" : null, stale: false, stale_reasons: [],
  };
}
