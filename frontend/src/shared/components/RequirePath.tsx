/** 路徑不符就導回（12 號文件 §2）：1→100 的頁面開到 0→1 專案時，導回專案清單並說明原因。
 *  0→1 的專案首頁（研究設定，KICK-1）尚未實作，所以先導回 /projects。他案或不存在則交給頁面顯示無權限。 */
import type { ReactNode } from "react";
import { Navigate, useParams } from "react-router-dom";
import type { ProjectPath } from "../../api/manual";
import { COPY } from "../copy";
import { useProjectName } from "../useProjectName";

export function RequirePath({ path, children }: { path: ProjectPath; children: ReactNode }) {
  const { pid = "" } = useParams();
  const { project } = useProjectName(pid);
  if (project && project.path !== path) {
    return <Navigate to="/projects" replace state={{ flash: COPY.wrongPath(project.name, project.path) }} />;
  }
  return <>{children}</>;
}
