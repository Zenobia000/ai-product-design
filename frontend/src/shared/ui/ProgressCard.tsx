import { useEffect, useState } from "react";
import { Button } from "./Button";
import { ConfirmDialog } from "./Dialog";
import { Tag } from "./Tag";
import { usd } from "../time";
import s from "./ProgressCard.module.css";

export type ProgressStep = { id: string; label: string; detail?: string; state: "done" | "running" | "waiting" | "stopped" | "failed" };
export type ProgressCardProps = {
  title: string;
  startedAt?: string | undefined;
  steps?: ProgressStep[] | undefined;
  current?: { title: string; detail?: string } | undefined;
  spentUsd?: number | undefined;
  connection: "live" | "reconnecting";
  /** 沒有停止端點就不傳。 */
  stop?: { label: string; onConfirm(): Promise<void> } | undefined;
};

const STATE = { done: "完成", running: "進行中", waiting: "等待中", stopped: "已停止", failed: "失敗" } as const;
const TONE = { done: "ok", running: "warn", waiting: "plain", stopped: "stale", failed: "bad" } as const;

function Elapsed({ since }: { since: string }) {
  const [now, setNow] = useState(Date.now);
  useEffect(() => { const t = setInterval(() => setNow(Date.now()), 1000); return () => clearInterval(t); }, []);
  const sec = Math.max(0, Math.floor((now - Date.parse(since)) / 1000));
  return <span>已執行 {Math.floor(sec / 60)} 分 {sec % 60} 秒</span>;
}

export function ProgressCard({ title, startedAt, steps, current, spentUsd, connection, stop }: ProgressCardProps) {
  const [asking, setAsking] = useState(false);
  const [stopping, setStopping] = useState(false);
  const done = steps?.filter((x) => x.state === "done").length ?? 0;
  const active = steps?.find((x) => x.state === "running");
  return (
    <section className={s.card} aria-label={title}>
      <div className={s.head}>
        {(!steps || active) && <span className={s.spinner} aria-hidden="true" />}
        <h2>{title}</h2>
      </div>
      <p className={s.meta}>
        {startedAt && <Elapsed since={startedAt} />}
        {steps && <span>已完成 {done}／{steps.length}</span>}
        {spentUsd !== undefined && <span>目前花費 {usd(spentUsd)}</span>}
      </p>
      {steps && (
        <>
          <div className={s.bar} aria-hidden="true">{steps.map((x) => <i key={x.id} data-state={x.state} />)}</div>
          <ul className={s.steps}>
            {steps.map((x) => (
              <li key={x.id} data-state={x.state} aria-current={x.state === "running" ? "step" : undefined}>
                <span>{x.label}{x.detail && <small>　{x.detail}</small>}</span>
                <Tag tone={TONE[x.state]}>{STATE[x.state]}</Tag>
              </li>
            ))}
          </ul>
        </>
      )}
      {current && <div><h3>{current.title}</h3>{current.detail && <p>{current.detail}</p>}</div>}
      <p className="sr-only" role="status">{stopping ? "停止中" : (active?.label ?? title)}</p>
      {connection === "reconnecting" && <p className={s.meta}>進度暫時無法更新，正在重新連線</p>}
      {stop && <div><Button busy={stopping} onClick={() => setAsking(true)}>{stopping ? "停止中" : stop.label}</Button></div>}
      {asking && stop && (
        <ConfirmDialog title={`${stop.label}？`} confirm={stop.label} onClose={() => setAsking(false)}
          onConfirm={() => { setAsking(false); setStopping(true); stop.onConfirm().catch(() => setStopping(false)); }}>
          <p>已完成的紀錄會保留，停下後可看部分結果。</p>
        </ConfirmDialog>
      )}
    </section>
  );
}
