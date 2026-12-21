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

// TODO(gen): GET /api/v1/projects/{pid}/rounds 已上線（8aebf22），但回應沒有 response_model，
// 產生器只帶出 dict。形狀依工程開發1 說明與實際回應；CORE 補回應模型後改用產生的型別。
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

// ── AI 管家（guide）：依 docs/06_api/GUIDE-api-draft.md（工程開發1，feat/guide-backend 1b04b03）。
// 後端尚未合入整合版；全部 TODO(gen)，合入後重產型別、刪掉這一段。

/** 頁面詞（後端回的 route）。前端在 features/guide/routes.ts 對到實際網址。 */
export type GuidePage =
  | "plan" | "precheck" | "evidence" | "redesign" | "compare" | "adoption" | "deliverables" | "direction" | "kickoff" | "handoff";

export type StageStatus = "done" | "current" | "upcoming";
export interface GuideStage {
  key: string;
  label: string;
  status: StageStatus;
  route: GuidePage;
  /** 這個階段的畫面本輪有沒有做；false 時前端標「尚未開放」 */
  available: boolean;
}
export interface NextAction {
  action_id: string;
  label: string;
  route: GuidePage;
  detail?: string | null;
  reason?: string | null;
  citations?: Citation[];
}
export type GuideAiStatus = "available" | "unavailable" | "budget_exhausted";
/** GET /api/v1/projects/{pid}/guide/stage（不用模型，地端掛了也照常回） */
export interface GuideStageOut {
  path: ProjectPath;
  stages: GuideStage[];
  current_stage: string | null;
  summary: string;
  waiting_for: { who: string; what: string } | null;
  next_actions: NextAction[];
  ai: { status: GuideAiStatus; reason: string | null; checked_at: string | null };
}

/** 引用：回應時帶 kind、label（儲存的只有 id、version）。AI 觀察的 label 前綴「AI 觀察・不是證據」。 */
export interface Citation {
  id: string;
  version: number;
  kind: string;
  label: string;
}

export type AssistantStatus = "DONE" | "PARTIAL" | "REFUSED" | "UNAVAILABLE" | "BLOCKED_BUDGET" | "ERROR";
export interface DroppedItem {
  kind: "citation" | "action" | "field" | "decision_key";
  detail: string;
  reason: string;
}
export interface GuideMessage {
  message_id: string;
  project_id: string;
  thread_id: string;
  role: "user" | "assistant";
  mode?: "guide" | "revise" | null;
  status?: AssistantStatus | null;
  content: string;
  citations?: Citation[];
  next_actions?: NextAction[];
  refusal?: boolean;
  redirect_route?: GuidePage | null;
  proposal_ref?: Ref | null;
  dropped?: DroppedItem[];
  notices?: string[];
  error?: string | null;
  created_by: string;
  created_at: string;
}
export interface GuideMessageList {
  thread_id: string;
  items: GuideMessage[];
}
/** POST /guide/messages（必帶 Idempotency-Key）。mode 由前端依畫面決定（草案 §7 #1） */
export interface SendMessageIn {
  thread_id?: string | null;
  message: string;
  mode: "guide" | "revise";
  target_ref?: Ref | null;
  page?: GuidePage | null;
}
export interface SendMessageOut {
  user_message: GuideMessage;
  assistant_message: GuideMessage;
  proposal?: EditProposalOut | null;
}

export interface EditItem {
  field: string;
  field_label: string;
  before: unknown;
  after: unknown;
  reason?: string | null;
  citations?: Citation[];
}
export type EditProposalStatus = "pending" | "applied" | "stale";
export interface EditProposalOut {
  id: string;
  version: number;
  origin: "ai_draft";
  target_ref: Ref;
  target_label: string;
  instruction_ref: Ref;
  edits: EditItem[];
  status: EditProposalStatus;
  applied: { ref: Ref; confirmed_by: string; confirmed_at: string } | null;
  created_by: string;
  created_at: string;
}
/** POST …/guide/proposals/{id}/apply（不帶冪等鍵；靠 expected_prev_version） */
export interface ApplyOut {
  proposal: EditProposalOut;
  target: { ref: Ref; created_by: string; created_at: string };
  reused: boolean;
}
