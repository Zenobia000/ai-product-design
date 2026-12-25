import { realHandlers } from "../features/discovery/fixtures/handlers";
import { http, HttpResponse } from "msw";
import { discoveryHandlers } from "../features/discovery/mocks";
import { directHandlers, iterationHandlers, lostFixHandlers } from "../features/iteration/mocks";
import { flow, testRun } from "../features/testing/fixtures";
import { testingHandlers } from "../features/testing/mocks";
import type { Schemas } from "../shared/api/types";
import type { ProjectSummary } from "../shared/api/types";

const stages = (current: number, status: "running" | "waiting"): ProjectSummary["stages"] =>
  (["clarify", "research", "design", "develop", "verify"] as const).map((key, i) => ({
    key, label: ["需求", "研究", "設計", "開發", "測試"][i]!, status: i < current ? "done" : i === current ? status : "pending",
  }));

/** 假資料一律用中性名稱，不帶設計稿的示範專案。 */
export const mockProjects: ProjectSummary[] = [
  {
    id: "demo-discovery", title: "範例專案甲", mode: "0to1", phase: "discovery", status_label: "等你回答",
    stages: stages(0, "waiting"), updated_at: "2026-12-25T02:00:00Z",
    pending_action: { type: "answer", kind: "confirm_brief", label: "等你回答", short: "回答問題", question: "主要給誰用？", checkpoint_id: null },
  },
  { id: "demo-pains", title: "範例專案丁", mode: "0to1", phase: "discovery", status_label: "等你決定", stages: stages(1, "waiting"), updated_at: "2026-12-22T09:00:00Z" },
  { id: "demo-upload", title: "範例專案乙", mode: "1to100", stages: [], phase: "testing", status_label: "準備測試計畫", updated_at: "2026-12-24T09:00:00Z" },
  { id: "demo-reported", title: "範例專案庚", mode: "1to100", stages: [], phase: "iteration", status_label: "內測完成", updated_at: "2026-12-21T09:00:00Z" },
  { id: "demo-long", title: "範例專案辛（長內容）", mode: "1to100", stages: [], phase: "iteration", status_label: "內測完成", updated_at: "2026-12-20T09:00:00Z" },
  { id: "demo-closed", title: "範例專案己", mode: "1to100", stages: [], phase: "closed", status_label: "已結案", updated_at: "2026-12-20T09:00:00Z" },
  { id: "demo-iteration", title: "範例專案丙", mode: "0to1", phase: "iteration", stages: stages(3, "waiting"), status_label: "內測完成", updated_at: "2026-12-23T09:00:00Z" },
];

export const handlers = [
  // demo 專案的 0→1 快照要排在通用的 /projects/:pid 前面
  ...realHandlers,
  ...lostFixHandlers,
  ...directHandlers,
  ...discoveryHandlers,
  http.get("/api/projects", () => HttpResponse.json(mockProjects)),
  http.get("/api/projects/:pid", ({ params }) => {
    const project = mockProjects.find((p) => p.id === params.pid);
    return project ? HttpResponse.json(project) : HttpResponse.json({ detail: "找不到專案", code: "not_found" }, { status: 404 });
  }),
  http.post("/api/projects", () => HttpResponse.json(mockProjects[0], { status: 201 })),
  // 先放線 B 的假資料，下面是總覽頁的預設值（msw 取第一個符合的）
  ...testingHandlers,
  ...iterationHandlers,
  // 回應一律標契約型別：少欄位時型別檢查就失敗
  http.get("/api/projects/:pid/flow", ({ params }) =>
    HttpResponse.json<Schemas["Flow"]>({ ...flow, phase: mockProjects.find((p) => p.id === params.pid)?.phase ?? "discovery", actions: params.pid === "demo-iteration" ? ["propose", "retest"] : [] })),
  http.get("/api/projects/:pid/testing/runs", ({ params }) =>
    HttpResponse.json<Schemas["Run"][]>(params.pid === "demo-iteration" ? [{ ...testRun("run_demo-completed"), id: "run_demo1", target_version: 1 }] : [])),
  http.get("/api/projects/:pid/versions", ({ params }) =>
    HttpResponse.json<Schemas["Version"][]>(params.pid === "demo-iteration" ? [{ version: 1, source: "prototype", created_at: "2026-12-23T07:00:00Z", stale: false }] : [])),
  http.get("/api/projects/:pid/usage", () => HttpResponse.json({ total: { prompt_tokens: 0, completion_tokens: 0, cost_usd: 0.42 }, budget: { limit_usd: 3, spent_usd: 0.42, exceeded: false } })),
];
