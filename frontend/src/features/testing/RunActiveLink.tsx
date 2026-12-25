/** 409 run_active：帶使用者去正在跑的那一輪。後端另附 project_id、run_id、project_title；
 *  沒有專案或輪次就不給連結，只留呼叫端顯示的錯誤文字。名稱沒附時用專案清單查。 */
import { ApiFailure } from "../../shared/api/client";
import { useProjects } from "../../shared/api/queries";
import { LinkButton } from "../../shared/ui";

export function RunActiveLink({ error }: { error: unknown }) {
  if (!(error instanceof ApiFailure) || error.code !== "run_active") return null;
  const { project_id: pid, run_id: rid, project_title: title } = error.detail;
  if (typeof pid !== "string" || typeof rid !== "string") return null;
  return typeof title === "string" && title ? <Go pid={pid} rid={rid} title={title} /> : <Lookup pid={pid} rid={rid} />;
}

function Lookup({ pid, rid }: { pid: string; rid: string }) {
  const title = useProjects().data?.find((p) => p.id === pid)?.title;
  return title ? <Go pid={pid} rid={rid} title={title} /> : null;
}

function Go({ pid, rid, title }: { pid: string; rid: string; title: string }) {
  return <p><LinkButton to={`/projects/${encodeURIComponent(pid)}/testing/runs/${encodeURIComponent(rid)}`}>看「{title}」正在跑的那一輪</LinkButton></p>;
}
