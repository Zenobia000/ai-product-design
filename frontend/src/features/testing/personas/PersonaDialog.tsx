import { useState } from "react";
import { Button, ComingSoon, Dialog, Notice, Select, TextArea, TextField } from "../../../shared/ui";
import catalog from "../logic/catalog/persona-strategy.v1.json";
import { LEVEL } from "../logic/labels";
import type { Persona } from "./queries";
import s from "./PersonasPage.module.css";

const snake = (name: string) => name.replace(/[A-Z]/g, (c) => `_${c.toLowerCase()}`);
const LEVELS = Object.entries(LEVEL);

export const newId = (prefix: string) => `${prefix}_${crypto.randomUUID().slice(0, 18)}`;

export const blankPersona = (): Persona => ({
  id: newId("per"), name: "", age: null, role: "", background: "", goal: "", source_persona_id: null, grounded_in: [], is_synthetic: true,
  product_familiarity: "medium", operation_experience: "medium", exploration_patience: "medium",
  strategy: { scan_scope: "viewport_first", entry_preference: "content_first", label_matching: "inferential", switch_after: 2, give_up_after: 4, review_before_submit: false },
  strategy_summary: "",
});

type Props = { title: string; initial: Persona; busy: boolean; error?: string | undefined; onReload?: (() => void) | undefined; onSave(persona: Persona): void; onClose(): void };

export function PersonaDialog({ title, initial, busy, error, onReload, onSave, onClose }: Props) {
  const [draft, setDraft] = useState(initial);
  const [tried, setTried] = useState(false);
  const set = (change: Partial<Persona>) => setDraft((d) => ({ ...d, ...change }));
  const need = (value: string) => (tried && !value.trim() ? "必填" : undefined);
  const level = (label: string, field: "product_familiarity" | "operation_experience" | "exploration_patience") => (
    <Select label={label} value={draft[field]} onChange={(e) => set({ [field]: e.target.value as Persona[typeof field] })}>
      {LEVELS.map(([value, text]) => <option key={value} value={value}>{text}</option>)}
    </Select>
  );
  const save = () => {
    setTried(true);
    if (draft.name.trim() && draft.goal.trim() && draft.strategy_summary.trim()) onSave(draft);
  };

  return (
    <Dialog title={title} busy={busy} dirty={draft !== initial} onClose={onClose} onSubmit={save}
      footer={<><Button busy={busy} onClick={onClose}>取消</Button><Button type="submit" variant="primary" busy={busy}>{busy ? "送出中" : "儲存"}</Button></>}>
      <Notice tone="info" title="不要寫按鈕位置或正確步驟，否則測不出真正的障礙" />
      <TextField label="稱呼" value={draft.name} maxLength={200} error={need(draft.name)} onChange={(e) => set({ name: e.target.value })} />
      <TextField label="年齡（選填）" type="number" min={1} value={draft.age ?? ""} onChange={(e) => set({ age: e.target.value ? Number(e.target.value) : null })} />
      <TextField label="角色" value={draft.role ?? ""} onChange={(e) => set({ role: e.target.value })} />
      <TextArea label="想完成什麼" value={draft.goal} maxLength={4000} error={need(draft.goal)} onChange={(e) => set({ goal: e.target.value })} />
      <TextArea label="生活情境、平常怎麼做" value={draft.background ?? ""} onChange={(e) => set({ background: e.target.value })} />
      {level("科技熟悉度", "operation_experience")}
      {level("對這個產品熟悉度", "product_familiarity")}
      {level("探索耐心", "exploration_patience")}
      <TextArea label="做事方式摘要" value={draft.strategy_summary} maxLength={4000} error={need(draft.strategy_summary)} onChange={(e) => set({ strategy_summary: e.target.value })} />
      <details className={s.details}>
        <summary>做事方式（細項）</summary>
        {catalog.fields.map((f) => {
          const field = snake(f.field) as keyof Persona["strategy"];
          return (
            <Select key={field} label={f.label} value={String(draft.strategy[field])}
              onChange={(e) => set({ strategy: { ...draft.strategy, [field]: f.options.find((o) => String(o.value) === e.target.value)!.value } })}>
              {f.options.map((o) => <option key={String(o.value)} value={String(o.value)}>{o.label}</option>)}
            </Select>
          );
        })}
      </details>
      <ComingSoon label="匯入自己的資料庫" />
      {error && (
        <Notice tone="bad" title={error} live="alert" level={3} actions={onReload && <Button small onClick={onReload}>載入最新內容</Button>}>
          {onReload && <p>載入後，目前輸入的內容會被取代。</p>}
        </Notice>
      )}
    </Dialog>
  );
}
