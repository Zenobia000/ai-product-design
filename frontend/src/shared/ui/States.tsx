import type { ReactNode } from "react";
import s from "./States.module.css";

export const EmptyState = ({ title, children, action }: { title: string; children?: ReactNode; action?: ReactNode }) => (
  <div className={s.empty}><h2>{title}</h2>{children && <p>{children}</p>}{action}</div>
);

export const Skeleton = ({ label = "讀取中", lines = 3 }: { label?: string; lines?: number }) => (
  <div className={s.skeleton} role="status">
    <span className="sr-only">{label}</span>
    {Array.from({ length: lines }, (_, i) => <i key={i} aria-hidden="true" />)}
  </div>
);
