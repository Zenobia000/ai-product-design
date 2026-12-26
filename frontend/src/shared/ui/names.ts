import type { Schemas } from "../api/types";

type Kind = NonNullable<Schemas["CheckpointContext"]["artifact"]> | Schemas["ImpactItem"]["item"];

/** 後端的結果代號 → 畫面上的名稱。契約多一種而這裡沒補，型別檢查與 names.test.ts 都會失敗。 */
export const RESULT_NAMES: Record<Kind, string> = {
  // 0→1
  idea_brief: "產品需求",
  research_report: "痛點收集",
  persona_debate: "人設辯論",
  gap_questionnaire: "競品缺口與專家問卷",
  evidence_report: "真人證據",
  design_spec: "設計方案",
  poc_build: "開發原型",
  acceptance_report: "驗收報告",
  lookup_data: "原型的查詢資料",
  // 1→100
  discovery: "0→1 後續結果",
  personas: "受測人設",
  plan: "測試計畫",
  report: "內測報告",
  proposals: "改版方案",
  revision: "改版結果",
  closing_prd: "結案 PRD",
};

/** 畫面不可露出代號。 */
export const resultName = (kind: string) => (Object.hasOwn(RESULT_NAMES, kind) ? RESULT_NAMES[kind as Kind] : "其他結果");
