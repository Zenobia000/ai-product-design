/** 改版與結案的假資料。名稱與內容一律中性。 */
import type { Schemas } from "../../shared/api/types";

const AT = "2026-12-25T09:00:00Z";
const changes: Schemas["ProposedChange"][] = [{ text: "首頁直接放「預約座位」按鈕", issue_ids: ["iss_demo-1"] }];

export const proposalSet: Schemas["ProposalSet"] = {
  status: "ready", version: 1, run_id: "run_demo-completed", base_version: 1, selectable_base_versions: [1], editable: true,
  reason: null, reason_code: null, note: null, selected_ids: [], based_on: [], stale: false, stale_reasons: [], job: { status: "idle" },
  proposals: [
    { id: "prp_demo-a", label: "A", title: "首頁直接預約", summary: "把預約放到首頁第一屏", tradeoff: "首頁其他內容往下移", expected_effect: "更快找到預約入口", changes, unverified: ["真人是否看得到按鈕"] },
    { id: "prp_demo-b", label: "B", title: "改清楚選單名稱", summary: "選單改叫「預約座位」", tradeoff: "仍要多按一下", expected_effect: "看得懂入口在哪", changes: [{ text: "「空間服務」改名", issue_ids: ["iss_demo-1"] }], unverified: [] },
  ],
};

export const revision = (status: Schemas["Revision"]["status"] = "completed"): Schemas["Revision"] => ({
  id: "rev_demo-1", proposal_id: "prp_demo-a", base_version: 1, to_version: status === "completed" ? 2 : null, status,
  stage: status === "running" ? "editing" : null, changes, unverified: ["真人是否看得到按鈕"], note: null, checkpoint_id: null,
  acceptance_verdict: status === "completed" ? "pass" : null, comparisons: [], created_at: AT,
  error: status === "failed" ? { code: "edit_failed", message: "修改後的頁面打不開" } : null,
});

export const versions: Schemas["Version"][] = [
  { version: 1, source: "upload", revision_id: null, preview_url: null, download_url: null, stale: false, created_at: AT },
  { version: 2, source: "revision", revision_id: "rev_demo-1", preview_url: null, download_url: "/api/projects/demo-reported/poc.html?version=2", stale: false, created_at: AT },
];

export const closingPrd: Schemas["ClosingPrd"] = {
  status: "ready", version: 1, title: "範例專案結案 PRD", target_version: 2, run_id: "run_demo-completed", based_on: [], stale: false, stale_reasons: [],
  job: { status: "idle" }, outcome: null, sections: [{ title: "目標", body: "讓使用者在首頁就能開始預約。" }],
  requirements: [{ id: "req_demo-1", text: "首頁有預約入口", acceptance: ["第一屏看得到「預約座位」按鈕"], source: "ai_test", evidence_ids: ["evd_demo-1"], run_id: "run_demo-completed", version: 2 }],
};
