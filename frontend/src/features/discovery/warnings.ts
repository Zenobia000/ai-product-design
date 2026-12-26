import type { ResearchReport } from "./types";

/** 研究報告的提醒分兩頁顯示：競品、差異化的放競品那頁，其餘（含沒有分類的）留在痛點頁。 */
export function warningsFor(report: ResearchReport | null | undefined, page: "pains" | "competitors") {
  return (report?.warnings ?? []).filter((w) => {
    const kind = report?.warning_kinds?.[w];
    return w.trim() && (kind === "competitors" || kind === "differentiators" ? "competitors" : "pains") === page;
  });
}
