import { createContext, useContext, type ReactNode } from "react";
import s from "./States.module.css";

/** 流程失敗時設為 true：空狀態與骨架不顯示，避免和失敗原因互相矛盾。 */
export const FailedContext = createContext(false);

/** AI 還在做的步驟名稱；有值時空狀態改成進度，避免看起來像使用者漏了步驟。 */
export const WorkingContext = createContext<string | null>(null);

export function EmptyState({ title, children, action }: { title: string; children?: ReactNode; action?: ReactNode }) {
  const failed = useContext(FailedContext);
  const working = useContext(WorkingContext);
  if (failed) return null;
  if (working) return <div className={s.empty}><p>正在{working}，完成後會出現在這裡。</p><Skeleton label={`正在${working}`} /></div>;
  return <div className={s.empty}><h2>{title}</h2>{children && <p>{children}</p>}{action}</div>;
}

export function Skeleton({ label = "讀取中", lines = 3 }: { label?: string; lines?: number }) {
  if (useContext(FailedContext)) return null;
  return (
    <div className={s.skeleton} role="status">
      <span className="sr-only">{label}</span>
      {Array.from({ length: lines }, (_, i) => <i key={i} aria-hidden="true" />)}
    </div>
  );
}
