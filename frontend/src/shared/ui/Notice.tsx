import type { ReactNode } from "react";
import s from "./Notice.module.css";

export type NoticeProps = { tone: "info" | "ok" | "warn" | "bad"; title: string; live?: "status" | "alert"; actions?: ReactNode; children?: ReactNode; /** 標題層級；直接放在 h1 下用 2（預設） */ level?: 2 | 3 };

/** 操作後才出現的提示要給 live；提示不自動消失。 */
export const Notice = ({ tone, title, live, actions, children, level = 2 }: NoticeProps) => {
  const Heading = `h${level}` as const;
  return (
  <div className={`${s.notice} ${s[tone]}`} role={live}>
    <Heading className={s.title}>{title}</Heading>
    {children}
    {actions && <div className={s.actions}>{actions}</div>}
  </div>
  );
};
