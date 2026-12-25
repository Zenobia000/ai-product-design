import { useId, type ReactNode } from "react";
import { Button } from "./Button";
import { ComingSoon } from "./Tag";
import { Choice, TextArea, type ChoiceProps } from "./Field";
import s from "./DecisionCard.module.css";

export type Action = { label: string; onClick(): void; blockedReason?: string | undefined };
export type DecisionCardProps = {
  kind: "decide" | "answer" | "fill" | "fix";
  title: string;
  /** 和「等你決定」同一行、靠右（例如「已選 2／5 個」）。 */
  count?: string;
  children?: ReactNode;
  choice?: ChoiceProps;
  note?: { label: string; value: string; onChange(value: string): void };
  primary: Action;
  secondary?: Action;
  soon?: { label: string }[];
  error?: string | undefined;
  /** 緊接在錯誤文字下面的下一步（例如連到正在跑的那一輪）。 */
  errorAction?: ReactNode;
  busy?: boolean;
};

const KIND = { decide: "等你決定", answer: "等你回答", fill: "等你填寫", fix: "等你修正" } as const;

/** 右欄的決定卡，一頁最多一張。剛出現時用 status 念出，不搶焦點。 */
export function DecisionCard({ kind, title, count, children, choice, note, primary, secondary, soon, error, errorAction, busy = false }: DecisionCardProps) {
  const id = useId();
  return (
    <section data-card="decision" className={s.card} aria-labelledby={`${id}-kind ${id}-title`}>
      <div className={s.head}>
        <p className={s.kind} id={`${id}-kind`}>{KIND[kind]}</p>
        {count && <p className={s.count}>{count}</p>}
      </div>
      <h2 id={`${id}-title`}>{title}</h2>
      <p className="sr-only" role="status">{KIND[kind]}：{title}</p>
      {children}
      {choice && <Choice {...choice} />}
      {soon?.map((item) => <ComingSoon key={item.label} label={item.label} />)}
      {note && <TextArea label={note.label} value={note.value} onChange={(e) => note.onChange(e.target.value)} />}
      {/* 右欄捲動時按鈕留在底部，不用捲到卡片結尾才按得到 */}
      <div className={s.footer}>
        {error && <p className={s.error} role="alert">{error}</p>}
        {errorAction}
        <div className={s.actions}>
          {secondary && <Button busy={busy} blockedReason={secondary.blockedReason} onClick={secondary.onClick}>{secondary.label}</Button>}
          <Button variant="primary" busy={busy} blockedReason={primary.blockedReason} onClick={primary.onClick}>{busy ? "送出中" : primary.label}</Button>
        </div>
      </div>
    </section>
  );
}
