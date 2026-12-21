/** 專案內的功能導覽（1→100：測試計畫 → 證據判定 → 改版方案）。
 *  路徑不符就導回、0→1 的另一組導覽，等 1→100 種子專案（T39）合入後補（12 號文件 §2）。 */
import { NavLink } from "react-router-dom";
import styles from "./ProjectNav.module.css";

const ITEMS = [
  { to: "plan/view", label: "測試計畫" },
  { to: "evidence", label: "證據判定" },
  { to: "redesign", label: "改版方案" },
] as const;

export function ProjectNav({ projectId }: { projectId: string }) {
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
