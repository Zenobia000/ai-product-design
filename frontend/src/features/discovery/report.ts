/** 第二層報告彈窗的網址狀態、交接物讀取與檔案下載。 */
import { useQuery } from "@tanstack/react-query";
import { useSearchParams } from "react-router";
import { ApiFailure, api } from "../../shared/api/client";
import { projectKey } from "../../shared/api/queries";

/** `?view=report`：重新整理後彈窗仍開著，返回鍵可關閉。 */
export function useReportView() {
  const [params, setParams] = useSearchParams();
  return {
    open: params.get("view") === "report",
    // 保留其他參數（例如從改版頁過來的 from）
    show: () => setParams((p) => { p.set("view", "report"); return p; }),
    close: () => setParams((p) => { p.delete("view"); return p; }, { replace: true }),
  };
}

/** 交接物的最新版；還沒產生回 null。 */
export const useArtifact = <T>(pid: string, kind: "persona_debate" | "gap_questionnaire" | "research_report") =>
  useQuery({
    queryKey: [...projectKey(pid), "artifact", kind],
    queryFn: async () => {
      const refs = await api<{ type: string; version: number }[]>(`/projects/${pid}/artifacts`);
      const version = Math.max(0, ...refs.filter((r) => r.type === kind).map((r) => r.version));
      return version ? api<T>(`/projects/${pid}/artifacts/${kind}?version=${version}`) : null;
    },
  });

export async function download(path: string, name: string) {
  const response = await fetch(`/api${path}`);
  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as { detail?: unknown } | null;
    throw new ApiFailure(response.status, undefined, typeof body?.detail === "string" ? body.detail : "下載失敗");
  }
  const url = URL.createObjectURL(await response.blob());
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 10_000);
}
