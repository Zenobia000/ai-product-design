import { useId, useLayoutEffect, useRef, useState, type KeyboardEvent, type ReactNode } from "react";
import { Button } from "./Button";
import s from "./Dialog.module.css";

export type DialogProps = {
  title: string;
  size?: "sm" | "md" | "lg" | "report";
  /** 送出中不可關閉。 */
  busy?: boolean;
  /** 有未儲存內容：Esc 或點外面先問要不要放棄。 */
  dirty?: boolean;
  onClose(): void;
  /** 有給就以表單包住，Enter 等於送出；主要按鈕用 type="submit"。 */
  onSubmit?(): void;
  footer?: ReactNode;
  children: ReactNode;
};

const FOCUSABLE = 'button:not(:disabled), input:not(:disabled), select:not(:disabled), textarea:not(:disabled), a[href], summary, iframe, [tabindex]:not([tabindex="-1"])';

/** 需要時才放進畫面，關閉就移除。Tab 留在框內，Esc 等於取消，關閉後回到觸發的按鈕。 */
export function Dialog({ title, size = "md", busy = false, dirty = false, onClose, onSubmit, footer, children }: DialogProps) {
  const ref = useRef<HTMLDialogElement>(null);
  const id = useId();
  const [asking, setAsking] = useState(false);

  useLayoutEffect(() => {
    const dialog = ref.current!;
    const opener = document.activeElement;
    dialog.showModal();
    // 第一個欄位；沒有欄位就到頁尾第一個按鈕（「取消」）；報告彈窗到標題。
    const target = dialog.querySelector<HTMLElement>("[data-autofocus]") ?? (size === "report" ? dialog.querySelector<HTMLElement>("h2")
      : (dialog.querySelector<HTMLElement>("[data-dialog-body] :is(input, select, textarea)") ?? dialog.querySelector<HTMLElement>("footer button")));
    target?.focus();
    return () => { dialog.close(); if (opener instanceof HTMLElement) opener.focus(); };
  }, [size]);

  const tryClose = () => { if (busy) return; if (dirty) setAsking(true); else onClose(); };

  function onKeyDown(event: KeyboardEvent) {
    if (event.nativeEvent.isComposing) return; // 注音等輸入法選字時的按鍵
    if (event.key === "Escape") {
      event.preventDefault();
      event.stopPropagation();
      tryClose();
    } else if (event.key === "Tab") {
      const items = [...ref.current!.querySelectorAll<HTMLElement>(FOCUSABLE)];
      const edge = event.shiftKey ? items[0] : items.at(-1);
      if (document.activeElement !== edge) return;
      event.preventDefault();
      (event.shiftKey ? items.at(-1) : items[0])?.focus();
    }
  }

  const content = (
    <>
      <header>
        <h2 id={id} tabIndex={-1}>{title}</h2>
        <Button variant="quiet" small busy={busy} onClick={tryClose}>關閉</Button>
      </header>
      <div className={s.body} data-dialog-body>{children}</div>
      {asking
        ? <footer role="alert"><span className={s.ask}>要放棄修改嗎？</span><Button autoFocus onClick={() => setAsking(false)}>繼續編輯</Button><Button variant="primary" onClick={onClose}>放棄修改</Button></footer>
        : footer && <footer>{footer}</footer>}
    </>
  );

  return (
    <dialog ref={ref} className={`${s.dialog} ${s[size]}`} aria-labelledby={id} onKeyDown={onKeyDown}
      onCancel={(event) => event.preventDefault()} onMouseDown={(event) => { if (event.target === event.currentTarget) tryClose(); }}>
      {onSubmit
        ? <form className={s.frame} noValidate onSubmit={(event) => { event.preventDefault(); if (!busy) onSubmit(); }}>{content}</form>
        : <div className={s.frame}>{content}</div>}
    </dialog>
  );
}

type ConfirmProps = { title: string; confirm: string; cancel?: string; busy?: boolean; onConfirm(): void; onClose(): void; children: ReactNode };

export const ConfirmDialog = ({ title, confirm, cancel = "取消", busy = false, onConfirm, onClose, children }: ConfirmProps) => (
  <Dialog title={title} size="sm" busy={busy} onClose={onClose}
    footer={<><Button busy={busy} onClick={onClose}>{cancel}</Button><Button variant="primary" busy={busy} onClick={onConfirm}>{busy ? "送出中" : confirm}</Button></>}>
    {children}
  </Dialog>
);

/** 第二層報告彈窗：左側報告捲動，右側是同一份決定卡（狀態由呼叫端保存，關閉後不遺失）。 */
export const ReportDialog = ({ title, sub, onClose, aside, children }: { title: string; sub: string; onClose(): void; aside?: ReactNode; children: ReactNode }) => (
  <Dialog title={title} size="report" onClose={onClose}>
    <div className={aside ? s.report : `${s.report} ${s.single}`}>
      <div className={s.reportMain} tabIndex={0} aria-label="報告內容" role="region"><p className={s.sub}>{sub}</p>{children}</div>
      {aside && <div className={s.reportAside}>{aside}</div>}
    </div>
  </Dialog>
);
