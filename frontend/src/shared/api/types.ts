/** API 型別。有 schema 的型別由 contracts/openapi.json 產生（npm run gen:api）；
 *  0→1 既有端點在契約裡沒有回應 schema，仍照後端 snapshot() 手寫。 */
export type StageKey = "clarify" | "research" | "design" | "develop" | "verify";
export type StageStatus = "pending" | "running" | "waiting" | "done" | "failed";
/** 0to1＝從想法開始；1to100＝上傳既有介面 */
export type Mode = "0to1" | "1to100";
export type Phase = "discovery" | "testing" | "iteration" | "closed";

export interface PendingAction {
  type: "answer" | "decide";
  kind: string;
  label: string;
  short: string;
  question: string;
  checkpoint_id: string | null;
}

export interface ProjectSummary {
  id: string;
  title: string;
  short_title?: string;
  status_label?: string;
  mode: Mode;
  phase: Phase;
  /** 上傳專案固定是空陣列，不套 0→1 的五階段 */
  stages: { key: StageKey; label: string; status: StageStatus }[];
  /** 因花費上限暫停（不是失敗） */
  paused?: { reason: string; limit_usd: number; spent_usd: number } | null;
  stale_artifacts?: string[];
  pending_action?: PendingAction | null;
  updated_at: string;
}

/** 有 schema 的型別直接用契約產生的。 */
import type { components } from "./schema.gen";
export type Schemas = components["schemas"];
export type BudgetState = Schemas["BudgetState"];
export type Impact = Schemas["Impact"];
export type Flow = Schemas["Flow"];
