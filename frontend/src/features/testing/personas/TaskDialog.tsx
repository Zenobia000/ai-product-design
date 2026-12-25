import { useState } from "react";
import { Button, Dialog, Notice, Select, TextArea, TextField } from "../../../shared/ui";
import { newId } from "./PersonaDialog";
import type { Task } from "./queries";
import s from "./PersonasPage.module.css";

type Criterion = Task["success_criteria"][number];
const CHECK: Record<Criterion["check"], string> = { visible_text: "畫面出現指定文字", url_contains: "網址包含指定文字", semantic: "由 AI 看畫面判斷" };
const MAX_CRITERIA = 5;

const newCriterion = (): Criterion => ({ id: newId("crt"), description: "", check: "semantic", expected: null });
export const blankTask = (): Task => ({
  id: newId("tsk"), name: "", goal: "", start_path: "/", available_data: [], success_criteria: [newCriterion()],
  stop_boundaries: [], acceptance_refs: [], max_actions: 30, no_progress_limit: 4,
});

const lines = (text: string) => text.split("\n").map((x) => x.trim()).filter(Boolean);

type Props = { title: string; initial: Task; busy: boolean; error?: string | undefined; onReload?: (() => void) | undefined; onSave(task: Task): void; onClose(): void };

export function TaskDialog({ title, initial, busy, error, onReload, onSave, onClose }: Props) {
  const [draft, setDraft] = useState(initial);
  const [data, setData] = useState((initial.available_data ?? []).join("\n"));
  const [tried, setTried] = useState(false);
  const set = (change: Partial<Task>) => setDraft((d) => ({ ...d, ...change }));
  const criterion = (id: string, change: Partial<Criterion>) =>
    set({ success_criteria: draft.success_criteria.map((c) => (c.id === id ? { ...c, ...change } : c)) });
  const need = (value: string | null | undefined) => (tried && !value?.trim() ? "必填" : undefined);
  const save = () => {
    setTried(true);
    const complete = draft.name.trim() && draft.goal.trim()
      && draft.success_criteria.every((c) => c.description.trim() && (c.check === "semantic" || c.expected?.trim()));
    if (complete) onSave({ ...draft, available_data: lines(data) });
  };

  return (
    <Dialog title={title} busy={busy} dirty={draft !== initial} onClose={onClose} onSubmit={save}
      footer={<><Button busy={busy} onClick={onClose}>取消</Button><Button type="submit" variant="primary" busy={busy}>{busy ? "送出中" : "儲存"}</Button></>}>
      <TextField label="任務名稱" value={draft.name} maxLength={200} error={need(draft.name)} onChange={(e) => set({ name: e.target.value })} />
      <TextArea label="要完成什麼" value={draft.goal} maxLength={4000} error={need(draft.goal)} onChange={(e) => set({ goal: e.target.value })} />
      <TextField label="起始頁路徑" hint="例如 /" value={draft.start_path ?? "/"} onChange={(e) => set({ start_path: e.target.value })} />
      <TextArea label="可以使用的資料" hint="一行一項" value={data} onChange={(e) => setData(e.target.value)} />
      {draft.success_criteria.map((c, i) => (
        <fieldset key={c.id} className={s.group}>
          <legend>成功條件 {i + 1}</legend>
          <TextArea label="從畫面看得到的結果" value={c.description} error={need(c.description)} onChange={(e) => criterion(c.id, { description: e.target.value })} />
          <Select label="怎麼確認" value={c.check}
            onChange={(e) => { const check = e.target.value as Criterion["check"]; criterion(c.id, { check, expected: check === "semantic" ? null : (c.expected ?? "") }); }}>
            {Object.entries(CHECK).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </Select>
          {c.check !== "semantic" && <TextField label="指定文字" value={c.expected ?? ""} error={need(c.expected)} onChange={(e) => criterion(c.id, { expected: e.target.value })} />}
          {draft.success_criteria.length > 1 && (
            <Button small variant="quiet" onClick={() => set({ success_criteria: draft.success_criteria.filter((x) => x.id !== c.id) })}>移除這個條件</Button>
          )}
        </fieldset>
      ))}
      <Button small blockedReason={draft.success_criteria.length >= MAX_CRITERIA && `最多 ${MAX_CRITERIA} 項`}
        onClick={() => set({ success_criteria: [...draft.success_criteria, newCriterion()] })}>新增成功條件</Button>
      <TextField label="最多操作次數" type="number" min={1} max={200} value={draft.max_actions ?? 30} onChange={(e) => set({ max_actions: Number(e.target.value) })} />
      <TextField label="連續沒有進展幾次就停" type="number" min={2} max={20} value={draft.no_progress_limit ?? 4} onChange={(e) => set({ no_progress_limit: Number(e.target.value) })} />
      {error && (
        <Notice tone="bad" title={error} live="alert" level={3} actions={onReload && <Button small onClick={onReload}>載入最新內容</Button>}>
          {onReload && <p>載入後，目前輸入的內容會被取代。</p>}
        </Notice>
      )}
    </Dialog>
  );
}
