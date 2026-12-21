/** 專案內的功能導覽，依專案路徑顯示（12 號文件 §2）。
 *  1→100：測試計畫 → 證據判定 → 改版方案；0→1：目前只有共用的證據判定（KICK、DIRC、HNDF 尚未實作）。 */
import { NavLink } from "react-router-dom";
import { useProjectName } from "../useProjectName";
import styles from "./ProjectNav.module.css";

const ONE_TO_HUNDRED = [
  { to: "plan/view", label: "測試計畫" },
  { to: "evidence", label: "證據判定" },
  { to: "redesign", label: "改版方案" },
] as const;
const ZERO_TO_ONE = [{ to: "evidence", label: "證據判定" }] as const;

export function ProjectNav({ projectId }: { projectId: string }) {
  const { project } = useProjectName(projectId);
  const ITEMS = project?.path === "zero_to_one" ? ZERO_TO_ONE : ONE_TO_HUNDRED;
  return (
    <nav aria-label="專案功能" className={styles.nav}>
      <ol>
        {ITEMS.map((it) => (
          <li key={it.to}>
            <NavLink to={`/projects/${projectId}/${it.to}`} end={false}>
              {it.label}
            </NavLink>
          </li>
        ))}
      </ol>
    </nav>
  );
}
