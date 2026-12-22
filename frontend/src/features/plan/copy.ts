/** S5、S6 文案（docs/design/entry-screens-spec.md §3 S5、S6 與 §5 文案表）。 */
import type { PlanField } from "../../api/manual";

export const FIELD_LABEL: Record<PlanField, string> = {
  target_segment: "目標族群",
  research_question: "問題",
  prototype_version_ref: "原型版本",
  core_tasks: "核心任務",
  sample_criteria: "樣本條件",
  success_criteria: "成功條件",
  retest_threshold: "複測門檻",
};

export const FIELD_HINT: Record<PlanField, string> = {
  target_segment: "這一輪要找誰來測？",
  research_question: "這一輪想回答什麼問題？",
  prototype_version_ref: "要測的原型版本（資料歸 CORE 原型版本登錄）",
  core_tasks: "受測者要完成的任務；每項一筆",
  sample_criteria: "人數、篩選條件",
  success_criteria: "怎樣算任務成功",
  retest_threshold: "複測要達到什麼程度（例：複測輪完成率大於 70%）",
};

export const PLAN_COPY = {
  formTitle: (name: string) => `1→100 測試計畫：${name}`,
  viewTitle: (name: string) => `1→100 測試計畫：${name}`,
  back: "← 返回專案清單",
  protoLabel: "原型版本名稱",
  protoUrl: "原型連結",
  protoHalf: "登錄新的原型版本時，名稱與連結都要填。",
  protoChoose: "請選擇（可先不選，存成草稿）",
  protoNew: "＋ 登錄新的原型版本…",
  protoNone: "這個專案還沒有原型版本，可以在下拉選單選「登錄新的原型版本」。",
  addTask: "＋ 新增一項任務",
  removeTask: (n: number) => `刪除第 ${n} 項任務`,
  taskLabel: (n: number) => `核心任務 第 ${n} 項`,
  progressTitle: "完成度",
  filled: "已填",
  missing: "缺漏",
  draftOk: "缺項仍可儲存為草稿。",
  save: "儲存",
  saving: "儲存中…",
  saveFailed: (reason: string) => `儲存失敗：${reason}。內容未保存，你輸入的內容仍在畫面上，請重試。`,
  savedComplete: "已儲存。測試計畫完整，團隊成員可以查閱。",
  savedDraft: (n: number) => `已存為草稿。還有 ${n} 個欄位缺漏。`,
  complete: "完整",
  draft: "草稿",
  versionLine: (v: number, by: string, at: string) => `版本 ${v}｜建立者 ${by}｜${at}`,
  noPlan: "這個專案還沒有測試計畫。",
  newPlan: "建立新的測試計畫",
  createPlan: "建立測試計畫",
  startRound: "開始第一輪",
  startRoundHint:
    "開始第一輪屬下一個切片（PLAN-3），尚未開放。之後比較 v1／v2 時，PM 以「採用／調整／暫緩／結束」做決定。",
  editHint: "修改計畫（另存新版）屬下一個切片（PLAN-2）。",
  loading: "測試計畫載入中",
};
