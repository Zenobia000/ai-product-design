/** 專案導覽（左側；樣式對齊 .pen「页面 1」Project Nav），依專案路徑顯示（12 號文件 §2）。
 *  1→100：測試計畫 → 證據判定 → 改版方案；0→1：目前只有共用的證據判定（KICK、DIRC、HNDF 尚未實作）。
 *  目前所在項目除了顏色，也用粗體與「目前」的 aria-current 表示（不只靠顏色）。 */
import { Link, useLocation } from "react-router-dom";
import { COPY } from "../copy";
import { useProjectName } from "../useProjectName";
import styles from "./ProjectNav.module.css";

const ONE_TO_HUNDRED = [
  { to: "plan/view", label: "測試計畫", match: "/plan" },
  { to: "evidence", label: "證據判定", match: "/evidence" },
  { to: "redesign", label: "改版方案", match: "/redesign" },
] as const;
const ZERO_TO_ONE = [{ to: "evidence", label: "證據判定", match: "/evidence" }] as const;

export function ProjectNav({ projectId }: { projectId: string }) {
  const { project } = useProjectName(projectId);
  const items = project?.path === "zero_to_one" ? ZERO_TO_ONE : ONE_TO_HUNDRED;
  const { pathname } = useLocation();
  // 子頁（/plan、/plan/view、/redesign/new、/evidence/issues/…）都算在同一項
  const isActive = (match: string) => pathname.startsWith(`/projects/${projectId}${match}`);
  return (
    <nav aria-label="專案功能" className={styles.nav}>
      <p className={styles.label}>目前專案</p>
      <Link to="/projects" className={styles.back}>
        <span aria-hidden="true">←</span> 所有專案
      </Link>
      {project && (
        <div className={styles.project}>
          <strong>{project.name}</strong>
          <span>{COPY.pathLabel[project.path]}</span>
        </div>
      )}
      <ol>
        {items.map((it) => (
          <li key={it.to}>
            <Link
              to={`/projects/${projectId}/${it.to}`}
              className={isActive(it.match) ? `${styles.item} ${styles.active}` : styles.item}
              aria-current={isActive(it.match) ? "page" : undefined}
            >
              {it.label}
            </Link>
          </li>
        ))}
      </ol>
    </nav>
  );
}
