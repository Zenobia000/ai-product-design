/** 重新產生的對話框（mvp-screens.md §2.5）。說明要不要必填、影響與花費由呼叫端給。 */
import { useState, type ReactNode } from "react";
import { Button } from "./Button";
import { Dialog } from "./Dialog";
import { TextArea } from "./Field";
import { Notice } from "./Notice";

export type RegenerateDialogProps = {
  title: string;
  label?: string;
  hint?: string;
  initialNote?: string;
  noteRequired?: boolean;
  maxLength?: number;
  /** 「重新產生後」會發生什麼、花多少。 */
  children?: ReactNode;
  /** 影響讀不到時給原因，就不能送出。 */
  blockedReason?: string | undefined;
  cancelLabel?: string;
  busy: boolean;
  error?: string | undefined;
  onConfirm(note: string): void;
  onClose(): void;
};

export function RegenerateDialog({ title, label = "要怎麼改？", hint, initialNote = "", noteRequired, maxLength, children, blockedReason, cancelLabel = "先不要", busy, error, onConfirm, onClose }: RegenerateDialogProps) {
  const [note, setNote] = useState(initialNote);
  const blocked = blockedReason ?? (noteRequired && !note.trim() ? "寫下要怎麼改"
    : maxLength && note.trim().length > maxLength ? `最多 ${maxLength} 字，目前 ${note.trim().length} 字` : undefined);
  return (
    <Dialog title={title} size="sm" busy={busy} dirty={note !== initialNote} onClose={onClose} onSubmit={() => { if (!blocked) onConfirm(note.trim()); }}
      footer={<><Button busy={busy} onClick={onClose}>{cancelLabel}</Button><Button type="submit" variant="primary" busy={busy} blockedReason={blocked}>{busy ? "送出中" : "重新產生"}</Button></>}>
      <TextArea label={label} {...(hint && { hint })} value={note} onChange={(e) => setNote(e.target.value)} />
      {children}
      {error && <Notice tone="bad" title={error} live="alert" level={3} />}
    </Dialog>
  );
}
