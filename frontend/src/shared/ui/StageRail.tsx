import { Link } from "react-router";
import s from "./StageRail.module.css";

export type StageId = "clarify" | "research" | "design" | "develop" | "verify";
export type StageItem = { id: StageId; state: "done" | "current" | "waiting" | "failed" | "paused" | "idle" | "skipped"; stale?: boolean | undefined; to?: string | undefined };

export const STAGE_LABEL: Record<StageId, string> = { clarify: "需求", research: "研究", design: "設計", develop: "開發", verify: "測試" };
const STATE_LABEL: Record<StageItem["state"], string> = { done: "已完成", current: "目前階段", waiting: "等你", failed: "失敗", paused: "已暫停", idle: "未開始", skipped: "這個專案沒有這一步" };
const MARK: Record<StageItem["state"], string> = { done: "✓", current: "●", waiting: "●", failed: "!", paused: "‖", idle: "○", skipped: "◌" };

export function StageRail({ stages }: { stages: StageItem[] }) {
  return (
    <ol className={s.rail}>
      {stages.map((stage) => {
        const soon = stage.id === "verify" ? "，真人測試尚未開放" : "";
        const name = `${STAGE_LABEL[stage.id]}：${STATE_LABEL[stage.state]}${stage.stale ? "，依舊版產生" : ""}${soon}`;
        const body = <><span className={s.mark} aria-hidden="true">{MARK[stage.state]}</span><span aria-hidden="true">{STAGE_LABEL[stage.id]}{stage.stale && <small>舊版</small>}</span><span className="sr-only">{name}</span></>;
        return (
          <li key={stage.id} data-state={stage.state} aria-current={stage.state === "current" || stage.state === "waiting" ? "step" : undefined}>
            {stage.to ? <Link to={stage.to}>{body}</Link> : <span>{body}</span>}
          </li>
        );
      })}
    </ol>
  );
}
