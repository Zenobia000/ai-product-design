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
