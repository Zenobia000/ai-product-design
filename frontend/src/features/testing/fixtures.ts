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

export const flow: Schemas["Flow"] = { phase: "testing", last_event_id: 0, default_run_budget_usd: 5, actions: [], active_run_id: null, paused_run_id: null, back_targets: [], blockers: [], history: [] };

/** 示範專案 demo-reported：已跑完兩輪內測，可以產生方案。 */
export const reportedFlow: Schemas["Flow"] = {
  ...flow, phase: "iteration", current_version: 2, actions: ["propose", "retest", "revise", "back", "finish"],
  back_targets: [{ step: "personas", label: "改受測人設", needs_cost_ack: false }, { step: "plan", label: "改測試計畫", needs_cost_ack: false }],
};

const RUN_STATUS = {
  "run_demo-running": "running", "run_demo-paused": "paused_budget", "run_demo-completed": "completed",
  "run_demo-stopped": "stopped", "run_demo-failed": "failed", "run_demo-analyzing": "completed",
  "run_demo-mobile": "completed",
} as const;
export type DemoRunId = keyof typeof RUN_STATUS;

/** 一輪的狀態由編號決定（與後端假資料的編號相同）。 */
export function testRun(id: DemoRunId): Schemas["Run"] {
  const status = RUN_STATUS[id];
  const ended = status === "completed" || status === "stopped" || status === "failed";
  const second = status === "completed" ? "finished" : status === "running" ? "running" : "interrupted";
  return { demo: false,
    device: id === "run_demo-mobile" ? "mobile" : "desktop",
    viewport: id === "run_demo-mobile" ? { width: 390, height: 844, device_scale_factor: 1 } : { width: 1280, height: 800, device_scale_factor: 1 },
    id, project_id: "demo-upload", status, target_version: 1, persona_version: 1, plan_version: 1,
    reason_code: status === "failed" ? "interrupted" : null, message: status === "failed" ? "服務中斷過，工作沒有跑完" : null,
    analysis: { status: id === "run_demo-analyzing" ? "running" : ended ? "completed" : "not_started", message: null, ...{ models_used: [] as string[] } },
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

const GROUP = "sgr_0000000000000001";

export function testReport(rid: DemoRunId): Schemas["Report"] {
  const run = testRun(rid);
  const ready = run.analysis.status === "completed";
  const phone = rid === "run_demo-mobile";
  const { viewport, device } = run;
  const action = (n: number, persona: string, kind: "scroll" | "click", why: string): Schemas["Action"] => ({
    action_id: `act_demo-${n}`, attempt_id: `att_${persona}`, persona_id: persona, task_id: "tsk_demo-1", sequence: n, kind,
    target: kind === "click" ? { role: "link", label: "空間服務" } : null, model_reason: why, status: "succeeded",
    progress_result: kind === "click" ? "progress" : "no_progress",
    input: kind === "scroll" ? { sensitive: false, direction: "down", amount_px: 600 } : { sensitive: false }, before_evidence_id: "evd_demo-1", after_evidence_id: "evd_demo-1", error: null,
    click: kind === "click" ? { point: phone ? { x: 100, y: 240 } : { x: 320, y: 240 }, click_count: 1, screen_group_id: GROUP, scroll: { x: 0, y: 0 }, viewport } : null,
    started_at: `2026-12-25T08:00:0${n}Z`, ended_at: null,
  });
  return {
    run_id: rid, device, viewport, target_version: 1, is_synthetic: true, stale: false, stale_reasons: [], preview_ai_called: false, analysis: run.analysis,
    completeness: run.status === "completed" ? "full" : "partial", evidence_missing: 0,
    results: run.progress.personas.map((p) => ({
      attempt_id: `att_${p.persona_id}`, persona_id: p.persona_id, persona_name: p.name, task_id: "tsk_demo-1", task_name: "預約座位",
      status: p.status, outcome: p.status === "finished" ? "completed" : null, reason_code: null,
      message: p.status === "finished" ? "所有成功條件都有畫面證據" : run.message, needs_review: false, action_count: p.action_count,
      models_used: { decide: p.action_count ? ["claude-haiku-5-5"] : [], judge: p.status === "finished" ? ["claude-haiku-5-5"] : [] }, evidence_ids: ["evd_demo-1"], ...{ blocked_connections: [] as never[], blocked_connections_truncated: false },
    })),
    issues: ready ? [{
      id: "iss_demo-1", severity: "major", title: "找不到預約入口", observed_fact: "人設在首頁來回捲動，沒有點到「空間服務」",
      impact: "繞了好幾步才找到預約入口", possible_cause: "「空間服務」沒有提到座位", recommendation: "首頁直接放「預約座位」按鈕",
      affected_persona_ids: ["per_demo-2"], evidence_ids: ["evd_demo-1"], related_action_ids: ["act_demo-1"],
      markers: [{ screen_group_id: GROUP, point: phone ? { x: 195, y: 211 } : { x: 640, y: 240 }, persona_ids: ["per_demo-2"] }],
    }] : [],
    observations: [],
    actions: [action(1, "per_demo-2", "scroll", "首頁沒有看到預約，先往下找。"), action(2, "per_demo-1", "click", "這個選單可能有座位。")],
    chart: {
      metric: "agent_click_density", filter: { persona_ids: ["per_demo-1", "per_demo-2"], task_ids: ["tsk_demo-1"] },
      totals: { click_count: 1, persona_count: 2, task_count: 1 },
      groups: [{
        screen_group_id: GROUP, page_key: "/", page_title: "首頁", open_layers: [], scroll: { x: 0, y: 0 }, viewport,
        representative_evidence_id: "evd_demo-1", click_action_ids: ["act_demo-2"], click_count: 1, persona_ids: ["per_demo-1"], task_ids: ["tsk_demo-1"],
      }],
    },
    evidence: [{ id: "evd_demo-1", image_url: `/api/projects/demo-upload/testing/runs/${rid}/evidence/evd_demo-1.png`, captured_at: "2026-12-25T08:00:00Z", persona_id: "per_demo-1", task_id: "tsk_demo-1" }],
  };
}
