/** 進入內測後回原型頁看最新版（mvp-screens.md §3.1）。上傳專案沒有原型頁，不顯示。 */
import { useProject } from "../../shared/api/queries";
import { LinkButton } from "../../shared/ui";

export function PrototypeLink({ pid }: { pid: string }) {
  if (useProject(pid).data?.mode !== "0to1") return null;
  return <LinkButton small to={`/projects/${pid}/discovery/prototype`}>看目前的原型</LinkButton>;
}
