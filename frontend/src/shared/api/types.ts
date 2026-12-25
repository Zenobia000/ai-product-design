/** API 型別。後端還沒有 openapi.json，先依 docs/06_api/MVP-merge-contract.md 與 0→1 後端 snapshot() 手寫；
 *  有 OpenAPI 之後用 `npm run gen:api` 產生 schema.gen.ts，這裡改成 re-export。 */
export type StageKey = "clarify" | "research" | "design" | "develop" | "verify";
export type StageStatus = "pending" | "running" | "waiting" | "done" | "failed";
export type Entry = "discovery" | "upload";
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
  entry: Entry;
  phase: Phase;
  /** 上傳專案回什麼還沒定（契約缺口 G10），所以可缺 */
  stages?: { key: StageKey; label: string; status: StageStatus }[];
  stale_artifacts?: string[];
  pending_action?: PendingAction | null;
  updated_at: string;
}
