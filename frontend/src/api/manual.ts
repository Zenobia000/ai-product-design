/** 手寫型別（docs/12_frontend_architecture.md §3.2）。
 *  CORE 端點（專案、原型版本、帳號）目前回 dict，產生器帶不出回應形狀，先手寫；
 *  PLAN 已改用產生的型別。CORE 補上回應模型後重跑 `npm run gen:api`，再刪掉這裡的手寫定義。
 *  欄位名與 ADR-004 附錄 A 一致，不另取別名。 */
import type { components } from "./schema.gen";

export type Schemas = components["schemas"];

// TODO(gen): 共同信封（ADR-004 A.1）
export interface Envelope {
  schema_version: string;
  id: string;
  version: number;
  prev_version: number | null;
  project_id: string;
  created_by: string;
  created_at: string;
  sensitivity: "exportable" | "sensitive" | "unknown";
  review_flag: string;
}

export interface Ref {
  id: string;
  version: number;
}

// TODO(gen)
export type ProjectPath = "zero_to_one" | "one_to_hundred";

// TODO(gen)
export interface Project extends Envelope {
  path: ProjectPath;
  name: string;
  status: string;
  source_project_ref: Ref | null;
}

// TODO(gen)
export interface PrototypeVersion extends Envelope {
  label: string;
  url: string;
  allowed_domains: string[];
  approval_status?: string;
}

// PLAN：由產生器提供（工程開發2 T40，feat/plan-tria-core-alignment df79a59）
export type TestPlanInput = Schemas["TestPlanInput"];
export type TestPlan = Schemas["PlanOut"];
export type TestPlanSummary = Schemas["PlanSummary"];
export type Completeness = Schemas["Completeness"];

export const PLAN_FIELDS = [
  "target_segment",
  "research_question",
  "prototype_version_ref",
  "core_tasks",
  "sample_criteria",
  "success_criteria",
  "retest_threshold",
] as const;
export type PlanField = (typeof PLAN_FIELDS)[number];

// TRIA、REDS：由產生器提供（T40、REDS-1，已併入 5fb575f）
export type Evidence = Schemas["Evidence"];
export type EvidenceInput = Schemas["EvidenceInput"];
export type IssueOut = Schemas["IssueOut"];
export type Judgment = Schemas["Judgment"];
export type JudgedVerdict = Schemas["JudgedVerdict"];
export type Verdict = Schemas["Verdict"];
export type ProposalOut = Schemas["ProposalOut"];
export type ProposalInput = Schemas["ProposalInput"];
export type ApprovalStatus = Schemas["ApprovalStatus"];

// TODO(gen): 輪次列表端點 GET /api/v1/projects/{pid}/rounds 在 feat/postgres-and-seed（683ff5e），
// 尚未整合。形狀依工程開發1 說明（2026-12-21）；第五次整合後以產生的型別取代。
export interface Round extends Envelope {
  round_no: number;
  prototype_version_ref: Ref | null;
  test_plan_ref: Ref | null;
  carried_items?: unknown[];
  gaps?: unknown[];
}

// TODO(gen)
export interface DemoAccount {
  user_id: string;
  projects: string[];
}
