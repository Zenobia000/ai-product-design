import type { ReactNode } from "react";
import s from "./Tag.module.css";

export type TagProps = { tone: "ai" | "human" | "ok" | "warn" | "bad" | "plain" | "stale"; children: ReactNode };

/** ai 用虛線框、human 用實心底，不只靠顏色區分。 */
export const Tag = ({ tone, children }: TagProps) => <span className={`${s.tag} ${s[tone]}`}>{children}</span>;

export const ComingSoon = ({ label }: { label: string }) => <span className={s.soon}>{label}　尚未開放</span>;
