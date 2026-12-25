import { createContext, useContext, type ReactNode } from "react";
import s from "./States.module.css";

/** 流程失敗時設為 true：空狀態與骨架不顯示，避免和失敗原因互相矛盾。 */
export const FailedContext = createContext(false);

export function EmptyState({ title, children, action }: { title: string; children?: ReactNode; action?: ReactNode }) {
  if (useContext(FailedContext)) return null;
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
