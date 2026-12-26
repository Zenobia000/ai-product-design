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
  ...{ source: "proposal" as const, not_done: [], lost_fixes: [] }, id: "rev_demo-1", proposal_id: "prp_demo-a", base_version: 1, to_version: status === "completed" ? 2 : null, status,
  stage: status === "running" ? "editing" : null, changes, unverified: ["真人是否看得到按鈕"], note: null, checkpoint_id: null,
  acceptance_verdict: status === "completed" ? "pass" : null, comparisons: status === "completed" ? [
    { page: "首頁", before_url: svg("修改前", false), after_url: svg("修改後", true) },
    { page: "預約頁", before_url: null, after_url: null },
  ] : [], created_at: AT,
  error: status === "failed" ? { code: "edit_failed", message: "修改後的頁面打不開" } : null,
});

// 圖片與預覽用 data: 網址：iframe 與下載連結不會經過 MSW。
const svg = (label: string, button: boolean) =>
  `data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="640" height="400"><rect width="640" height="400" fill="#f1f1f4"/><text x="32" y="56" font-size="24">範例首頁（${label}）</text>${button ? '<rect x="200" y="120" width="240" height="64" rx="12" fill="#29272e"/><text x="320" y="160" font-size="22" fill="#fff" text-anchor="middle">預約座位</text>' : '<text x="32" y="120" font-size="20">空間服務</text>'}</svg>`)}`;
const page = `data:text/html;charset=utf-8,${encodeURIComponent('<!doctype html><html lang="zh-Hant"><title>範例首頁</title><body style="font-family:sans-serif;padding:32px"><h1>範例首頁</h1><button style="font-size:20px;padding:12px 32px">預約座位</button></body></html>')}`;

export const versions: Schemas["Version"][] = [
  { version: 1, source: "upload", revision_id: null, preview_url: null, download_url: null, stale: false, created_at: AT },
  { version: 2, source: "revision", revision_id: "rev_demo-1", preview_url: page, download_url: page, stale: false, created_at: AT },
];

/** 上傳專案：預覽與下載還沒開放，後端回 null（契約 §3.4）。 */
export const UPLOAD_PROJECTS = ["demo-upload", "demo-reported", "demo-closed", "demo-long"];
export const uploadVersions = (list: Schemas["Version"][]) => list.map((v) => ({ ...v, preview_url: null, download_url: null }));

export const closingPrd: Schemas["ClosingPrd"] = {
  status: "ready", version: 1, title: "範例專案結案 PRD", target_version: 2, run_id: "run_demo-completed", based_on: [], stale: false, stale_reasons: [],
  job: { status: "idle" }, outcome: null, editions: [{ number: 1, version: 1, generated_at: AT }], sections: [{ title: "目標", body: "讓使用者在首頁就能開始預約。\n來源：上傳時填的說明" }],
  requirements: [{ id: "req_demo-1", text: "首頁有預約入口", acceptance: ["第一屏看得到「預約座位」按鈕"], source: "ai_test", evidence_ids: ["evd_demo-1"], run_id: "run_demo-completed", basis: "第 1 輪內測（第 1 版）的問題「找不到預約入口」", version: 2 }],
};
