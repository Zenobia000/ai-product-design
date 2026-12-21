/** AI 觀察與真人證據的呈現（tria-prec-screens-spec §2 D1~D4；SourceBadge）。
 *  AI 觀察＝虛線框＋「◇ AI 觀察・不是證據」；真人證據＝實線框＋「● 真人證據」。不只靠顏色。 */
import type { ReactNode } from "react";
import type { Evidence, IssueOut } from "../../api/manual";
import { COPY } from "../copy";
import styles from "./Evidence.module.css";

export function SourceBadge({ kind }: { kind: "ai" | "human" }) {
  return <span className={`${styles.badge} ${kind === "ai" ? styles.badgeAi : styles.badgeHuman}`}>{COPY.source[kind]}</span>;
}

export function HumanEvidenceCard({ evidence, children }: { evidence: Evidence; children?: ReactNode }) {
  return (
    <div className={`card ${styles.human}`} id={`evidence-${evidence.id}`} tabIndex={-1}>
      <div className="row">
        <span>「{evidence.content}」</span>
        <SourceBadge kind="human" />
      </div>
      <dl className="meta" style={{ marginTop: 8 }}>
        <dt>證據</dt>
        <dd>
          {evidence.id} v{evidence.version}
        </dd>
        <dt>研究問題或任務</dt>
        <dd>
          測試計畫 {evidence.question_or_task_ref.id} v{evidence.question_or_task_ref.version}
        </dd>
        <dt>輪次</dt>
        <dd>
          {evidence.round_ref.id} v{evidence.round_ref.version}
        </dd>
        <dt>同意範圍</dt>
        <dd>{evidence.consent_scope}</dd>
        <dt>審核人</dt>
        <dd>{evidence.reviewer_id}</dd>
        <dt>版本</dt>
        <dd>
          {evidence.prototype_version_ref
            ? `${evidence.prototype_version_ref.id} v${evidence.prototype_version_ref.version}`
            : "無"}
        </dd>
      </dl>
      {children}
    </div>
  );
}

/** AI 觀察（候選問題的 AI 來源資訊）。只當參考，不列為判定依據（D4）。 */
export function AiObservationCard({ issue }: { issue: IssueOut }) {
  return (
    <div className={`card ${styles.ai}`} id={`ai-${issue.id}`} tabIndex={-1}>
      <div className="row">
        <strong>{issue.title}</strong>
        <SourceBadge kind="ai" />
      </div>
      <dl className="meta" style={{ marginTop: 8 }}>
        <dt>位置</dt>
        <dd>{issue.location || "（缺）"}</dd>
        <dt>步驟</dt>
        <dd>{issue.steps?.length ? issue.steps.join(" → ") : "（缺）"}</dd>
        <dt>原型版本</dt>
        <dd>
          {issue.prototype_version_ref
            ? `${issue.prototype_version_ref.id} v${issue.prototype_version_ref.version}`
            : "（缺）"}
        </dd>
        <dt>AI 看到的步驟</dt>
        <dd>{issue.trace_step_ids?.join("、") || "（缺）"}</dd>
      </dl>
    </div>
  );
}
