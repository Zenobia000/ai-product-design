import type { ReactNode } from "react";
import s from "./Notice.module.css";

export type NoticeProps = { tone: "info" | "ok" | "warn" | "bad"; title: string; live?: "status" | "alert"; actions?: ReactNode; children?: ReactNode };

/** 操作後才出現的提示要給 live；提示不自動消失。 */
export const Notice = ({ tone, title, live, actions, children }: NoticeProps) => (
  <div className={`${s.notice} ${s[tone]}`} role={live}>
    <h3>{title}</h3>
    {children}
    {actions && <div className={s.actions}>{actions}</div>}
  </div>
);
