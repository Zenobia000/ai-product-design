import { Notice } from "../../shared/ui/Notice";
import type { ResearchReport } from "./types";

/** 研究報告的提醒分兩頁顯示：競品、差異化的放競品那頁，其餘（含沒有分類的）留在痛點頁。 */
export function warningsFor(report: ResearchReport | null | undefined, page: "pains" | "competitors") {
  return (report?.warnings ?? []).filter((w) => {
    const kind = report?.warning_kinds?.[w];
    return w.trim() && (kind === "competitors" || kind === "differentiators" ? "competitors" : "pains") === page;
  });
}

/** 競品那頁用；略過那頁時改放在概念書上方。 */
export function CompetitorWarnings({ report }: { report: ResearchReport | null | undefined }) {
  const warnings = warningsFor(report, "competitors");
  if (!warnings.length) return null;
  return <Notice tone="warn" title="競品資料的提醒"><ul>{warnings.map((w) => <li key={w}>{w}</li>)}</ul></Notice>;
}
