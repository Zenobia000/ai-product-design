/** 階段軌（ai-guide-spec §2；.pen 競品超越版 Stage Rail）。
 *  階段與狀態由後端規則推算（ADR-010 §2.4），前端只顯示。0→1 四段、1→100 六段，不混用。
 *  狀態不只靠顏色：✓、aria-current="step" 與隱藏文字。尚未開放的階段不是連結。 */
import { Fragment } from "react";
import { Link } from "react-router-dom";
import type { GuideStage } from "../../../api/manual";
import { GUIDE_COPY as C } from "../copy";
import { pageRoute } from "../routes";
import styles from "./StageRail.module.css";

export function StageRail({ projectId, stages }: { projectId: string; stages: GuideStage[] }) {
  const ci = stages.findIndex((s) => s.status === "current");
  return (
    <nav aria-label={C.railLabel} className={styles.rail}>
      <ol>
        {stages.map((s, i) => (
          <Fragment key={s.key}>
            {i > 0 && (
              <li aria-hidden="true" className={styles.connItem}>
                <span className={`${styles.conn} ${ci >= 0 && i <= ci ? styles.past : ""}`} />
              </li>
            )}
            <li className={`${styles.step} ${styles[s.status]}`}>
              <span className={styles.dot} aria-hidden="true">
                {s.status === "done" ? "✓" : ""}
              </span>
              {/* 後端說畫面有做（available）且前端也有這個路由，才是連結 */}
              {s.available && pageRoute(projectId, s.route) ? (
                <Link to={pageRoute(projectId, s.route)!} aria-current={s.status === "current" ? "step" : undefined}>
                  {s.label}
                </Link>
              ) : (
                <span className={styles.label} aria-current={s.status === "current" ? "step" : undefined}>
                  {s.label}
                </span>
              )}
              <span className="sr-only">（{C.stageStatus[s.status]}）</span>
              {!(s.available && pageRoute(projectId, s.route)) && <small className={styles.notOpen}>{C.notOpen}</small>}
            </li>
          </Fragment>
        ))}
      </ol>
    </nav>
  );
}
