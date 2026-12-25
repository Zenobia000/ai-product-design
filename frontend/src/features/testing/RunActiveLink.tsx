/** 409 run_active：帶使用者去正在跑的那一輪。欄位名稱是假設（契約只寫「附那一輪的專案與編號」）；
 *  缺任一個或找不到專案名稱就不給連結，只留呼叫端顯示的錯誤文字。 */
import { ApiFailure } from "../../shared/api/client";
import { useProjects } from "../../shared/api/queries";
import { LinkButton } from "../../shared/ui";

export function RunActiveLink({ error }: { error: unknown }) {
  if (!(error instanceof ApiFailure) || error.code !== "run_active") return null;
  const { project_id: pid, run_id: rid } = error.detail;
  return typeof pid === "string" && typeof rid === "string" ? <Go pid={pid} rid={rid} /> : null;
}

function Go({ pid, rid }: { pid: string; rid: string }) {
  const title = useProjects().data?.find((p) => p.id === pid)?.title;
  if (!title) return null;
  return <p><LinkButton to={`/projects/${encodeURIComponent(pid)}/testing/runs/${encodeURIComponent(rid)}`}>看「{title}」正在跑的那一輪</LinkButton></p>;
}
