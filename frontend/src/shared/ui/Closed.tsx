/**
 * 專案結案後的停用（mvp-screens.md §1.5）：寫入動作整個不顯示，右欄改放 ClosedNotice。
 * 用法：const closed = useClosed(pid); aside={closed ? <ClosedNotice /> : 決定卡}
 */
import { useParams } from "react-router";
import { useProject } from "../api/queries";
import { LinkButton } from "./Button";
import { Notice } from "./Notice";

export const useClosed = (pid: string | undefined) => useProject(pid).data?.phase === "closed";

export function ClosedNotice() {
  const { pid = "" } = useParams();
  return <Notice tone="info" title="專案已結案，重新打開後才能修改" actions={<LinkButton to={`/projects/${pid}/iteration/closing-prd`}>看結案 PRD</LinkButton>} />;
}
