/** 模態對話框（docs/12_frontend_architecture.md §5.2）：
 *  開啟時焦點移入第一個可聚焦元素、Tab 鎖在框內、Esc 關閉、關閉後焦點回到觸發元素、背景 inert。 */
import { useEffect, useRef, type ReactNode } from "react";
import { createPortal } from "react-dom";
import styles from "./Dialog.module.css";

const FOCUSABLE =
  'a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';

interface DialogProps {
  title: string;
  onClose: () => void;
  children: ReactNode;
  /** 開啟時要聚焦的元素 id；預設為第一個可聚焦元素 */
  initialFocusId?: string;
}

export function Dialog({ title, onClose, children, initialFocusId }: DialogProps) {
  const ref = useRef<HTMLDivElement>(null);
  const titleId = useRef(`dlg-${Math.random().toString(36).slice(2, 8)}`).current;

  useEffect(() => {
    const trigger = document.activeElement as HTMLElement | null;
    const shell = document.getElementById("app-shell");
    shell?.setAttribute("inert", "");
    const box = ref.current;
    const target =
      (initialFocusId && box?.querySelector<HTMLElement>(`#${initialFocusId}`)) ||
      box?.querySelector<HTMLElement>(FOCUSABLE);
    target?.focus();
    return () => {
      shell?.removeAttribute("inert");
      trigger?.focus?.();
    };
  }, [initialFocusId]);

  function onKeyDown(e: React.KeyboardEvent) {
    if (e.key === "Escape") {
      e.stopPropagation();
      onClose();
      return;
    }
    if (e.key !== "Tab" || !ref.current) return;
    const items = [...ref.current.querySelectorAll<HTMLElement>(FOCUSABLE)];
    if (!items.length) return;
    const first = items[0];
    const last = items[items.length - 1];
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  }

  return createPortal(
    <div className={styles.backdrop}>
      <div
        ref={ref}
        className={styles.dialog}
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        onKeyDown={onKeyDown}
      >
        <h2 id={titleId} className={styles.title}>
          {title}
        </h2>
        {children}
      </div>
    </div>,
    document.body,
  );
}
