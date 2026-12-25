import { useId, type ComponentProps, type ReactNode } from "react";
import { Link } from "react-router";
import s from "./Button.module.css";

type Look = { variant?: "primary" | "secondary" | "quiet"; small?: boolean };
const look = ({ variant = "secondary", small }: Look) => [s.btn, s[variant], small && s.small].filter(Boolean).join(" ");

export type ButtonProps = Omit<ComponentProps<"button">, "disabled" | "className"> & Look & {
  /** 送出中：保留鍵盤焦點，按了沒有作用。 */
  busy?: boolean;
  /** 停用原因，顯示在按鈕上方。原因已寫在旁邊時給 true。 */
  blockedReason?: string | boolean | null | undefined;
};

export function Button({ variant, small, busy, blockedReason, onClick, children, type = "button", ...rest }: ButtonProps) {
  const reasonId = useId();
  const reason = typeof blockedReason === "string" ? blockedReason : "";
  return (
    <>
      {reason && <span className={s.reason} id={reasonId}>{reason}</span>}
      <button {...rest} type={type} className={look({ variant, small })} disabled={Boolean(blockedReason)} aria-disabled={busy || undefined}
        aria-describedby={reason ? reasonId : rest["aria-describedby"]}
        onClick={(event) => (busy ? event.preventDefault() : onClick?.(event))}>
        {children}
      </button>
    </>
  );
}

export const LinkButton = ({ to, state, variant, small, children }: Look & { to: string; state?: unknown; children: ReactNode }) => (
  <Link to={to} state={state} className={look({ variant, small })}>{children}</Link>
);
