/** P04 反問補齊需求。移植自 next/Requirements.tsx、next/AnswerCard.tsx。 */
import { useState } from "react";
import { Button } from "../../../shared/ui/Button";
import { DecisionCard } from "../../../shared/ui/DecisionCard";
import { Choice, TextArea, TextField } from "../../../shared/ui/Field";
import { Skeleton } from "../../../shared/ui/States";
import { Tag } from "../../../shared/ui/Tag";
import { DiscoveryShell } from "../DiscoveryShell";
import { writeError, pendingOf, useDecide, useSend } from "../data";
import type { Checkpoint, Draft, Project, Question } from "../types";
import s from "./IntakePage.module.css";

const SKIP = "__skip__";
type Row = Draft["rows"][number] & { items?: string[] };

/** 確認後放在 assumptions 裡的列，順序和草稿相同。 */
const ASSUMED = [["alternative", "現有替代方案"], ["demand", "需求假設"], ["business", "商業假設"], ["research_method", "研究方法"], ["decision_rule", "判定條件"]] as const;

/** 需求草稿列：確認時照把關點，問答中照最新訊息，確認後照需求書。沒有資料來源的列不畫。 */
function rowsOf(p: Project): Row[] {
  const context = pendingOf(p, "confirm_brief")?.context as { draft?: Draft; rows?: Row[] } | undefined;
  const fromGate = context?.draft?.rows ?? context?.rows;
  if (fromGate?.length) return fromGate;
  const brief = p.artifacts.idea_brief;
  const draft = [...p.messages].reverse().find((m) => m.draft)?.draft;
  if (!brief) return draft?.rows ?? [{ field: "idea", label: "想解決的問題", value: p.idea, source: "user" }];
  const row = (field: string, label: string, list: string[]): Row => ({ field, label, value: list.length ? list.join("、") : null, source: brief.field_sources?.[field] ?? null });
  return [
    row("pain_points", "想解決的問題", brief.pain_points.length ? brief.pain_points : [brief.one_liner]),
    row("target_users", "目標客群", brief.target_users),
    ...ASSUMED.map(([kind, label]): Row => {
      const said = brief.assumptions?.filter((a) => a.kind === kind) ?? [];
      return { ...row(kind, label, said.map((a) => a.text)), source: said.length ? (said.every((a) => a.source === "user") ? "user" : "ai_guess") : null };
    }),
    row("must_have", "必要功能", brief.must_have),
    row("constraints", "限制與假設", brief.constraints),
    { ...row("acceptance_criteria", "驗收條件", brief.acceptance_criteria.map((a) => a.description)), items: brief.acceptance_criteria.map((a) => a.description) },
  ];
}

/** 條目多的欄位用條列，超過 3 條的先收合。 */
function Items({ items }: { items: string[] }) {
  const list = (part: string[]) => <ul>{part.map((x) => <li key={x}>{x}</li>)}</ul>;
  return (
    <>
      {list(items.slice(0, 3))}
      {items.length > 3 && <details><summary>還有 {items.length - 3} 條</summary>{list(items.slice(3))}</details>}
    </>
  );
}

const openQuestions = (p: Project): Question[] =>
  p.awaiting_message ? ([...p.messages].reverse().find((m) => m.questions?.length)?.questions ?? []) : [];

function Questions({ pid, questions }: { pid: string; questions: Question[] }) {
  const [index, setIndex] = useState(0);
  const [picked, setPicked] = useState<Record<string, string[]>>({});
  const [other, setOther] = useState<Record<string, string>>({});
  const send = useSend(pid);
  const q = questions[index]!;
  const last = index === questions.length - 1;
  const answerOf = (id: string) => [...(picked[id] ?? []), ...(other[id]?.trim() ? [other[id]!.trim()] : [])];
  const value = answerOf(q.id);

  function next(skip: boolean) {
    const chosen = { ...picked, ...(skip && { [q.id]: [] }) };
    const typed = { ...other, ...(skip && { [q.id]: "" }) };
    if (skip) { setPicked(chosen); setOther(typed); }
    if (!last) return setIndex(index + 1);
    const answers: Record<string, string | string[]> = {};
    const lines: string[] = [];
    for (const x of questions) {
      const parts = [...(chosen[x.id] ?? []), ...(typed[x.id]?.trim() ? [typed[x.id]!.trim()] : [])];
      answers[x.id] = x.multi ? parts : (parts[0] ?? SKIP);
      if (parts.length) lines.push(`${x.text}：${parts.join("、")}`);
    }
    send.mutate({ content: lines.join("\n"), answers });
  }

  return (
    <DecisionCard kind="answer" title={q.text}
      primary={{ label: last ? "送出" : "下一題", onClick: () => next(false), blockedReason: value.length ? undefined : "選一個、自己寫，或略過" }}
      secondary={{ label: "略過", onClick: () => next(true) }}
      busy={send.isPending}
      error={send.isError ? "沒有收到結果，請先重新讀取" : undefined}
    >
      <Choice legend={`第 ${index + 1} 題，共 ${questions.length} 題${q.multi ? "（可複選）" : ""}`} multi={Boolean(q.multi)}
        options={q.options.map((o) => ({ value: o, label: o, ...(q.descs?.[o] && { description: q.descs[o] }) }))}
        value={picked[q.id] ?? []}
        onChange={(v) => { setPicked({ ...picked, [q.id]: v }); if (!q.multi) setOther({ ...other, [q.id]: "" }); }} />
      <TextField label="其他答案" value={other[q.id] ?? ""}
        onChange={(e) => { setOther({ ...other, [q.id]: e.target.value }); if (!q.multi) setPicked({ ...picked, [q.id]: [] }); }} />
      <p>略過的題目我會先假設，並標成 AI 推測。</p>
      {index > 0 && <div><Button variant="quiet" small onClick={() => setIndex(index - 1)}>上一題</Button></div>}
    </DecisionCard>
  );
}

function Confirm({ pid, checkpoint, missing }: { pid: string; checkpoint: Checkpoint; missing: string[] }) {
  const decide = useDecide(pid);
  const [editing, setEditing] = useState(false);
  const [text, setText] = useState("");
  const revise = checkpoint.options.find((o) => o.id === "revise");
  const option = checkpoint.options.find((o) => o.id === "approve") ?? checkpoint.options.find((o) => o.recommended) ?? checkpoint.options[0]!;
  return (
    <DecisionCard kind="decide" title="需求整理好了"
      primary={editing && revise
        ? { label: "送出修改", onClick: () => decide.mutate({ checkpointId: checkpoint.id, optionIds: [revise.id], text: text.trim() }), blockedReason: text.trim() ? undefined : "寫下要改什麼" }
        : { label: "就照這樣開始", onClick: () => decide.mutate({ checkpointId: checkpoint.id, optionIds: [option.id] }) }}
      {...(revise && { secondary: { label: editing ? "先不改" : "需要修改", onClick: () => setEditing(!editing) } })}
      busy={decide.isPending} error={decide.isError ? writeError(decide.error) : undefined}
    >
      {editing
        ? <TextArea label="要改什麼？" rows={3} value={text} onChange={(e) => setText(e.target.value)} />
        : <p>看過需求草稿沒問題就開始研究。</p>}
      {missing.length > 0 && <p>還沒說：{missing.join("、")}。可以先開始；想補的話按「需要修改」。</p>}
    </DecisionCard>
  );
}

export function IntakePage() {
  return (
    <DiscoveryShell title="反問補齊需求" checkpointKind="confirm_brief" artifacts={["idea_brief"]}
      card={(p) => {
        const gate = pendingOf(p, "confirm_brief");
        if (gate) return <Confirm pid={p.id} checkpoint={gate} missing={rowsOf(p).filter((r) => !r.value).map((r) => r.label)} />;
        const questions = openQuestions(p);
        return questions.length ? <Questions key={questions.map((q) => q.id).join()} pid={p.id} questions={questions} /> : null;
      }}
    >
      {(p) => {
        const waitingFirst = !p.awaiting_message && !p.artifacts.idea_brief && !p.messages.some((m) => m.draft) && !pendingOf(p, "confirm_brief");
        const confirmed = Boolean(p.artifacts.idea_brief) && !pendingOf(p, "confirm_brief");
        const files = p.messages.flatMap((m) => [...(m.files ?? []).map((f) => f.name), ...(m.urls ?? []).map((u) => (u.ok ? u.url : `${u.url}（讀不到：${u.reason ?? "原因不明"}）`))]);
        return (
          <>
            <section className={s.table} aria-label="需求草稿">
              <h2>需求草稿</h2>
              {waitingFirst && <Skeleton label="正在整理第一題" />}
              <dl>
                {rowsOf(p).map((r) => (
                  <div key={r.field} className={s.row}>
                    <dt>{r.label}</dt>
                    <dd>
                      {r.items?.length ? <Items items={r.items} /> : (r.value ?? (confirmed ? <span className={s.unset}>確認時沒有填</span> : <span className={s.todo}>還沒說</span>))}
                      {r.value && r.source === "ai_guess" && <Tag tone="ai">AI 推測</Tag>}
                      {r.value && r.source === "user" && <Tag tone="plain">你說的</Tag>}
                    </dd>
                  </div>
                ))}
              </dl>
            </section>
            {files.length > 0 && (
              <section className={s.table} aria-label="已分析的資料">
                <h2>已分析的資料</h2>
                <ul>{files.map((f) => <li key={f}>{f}</li>)}</ul>
              </section>
            )}
          </>
        );
      }}
    </DiscoveryShell>
  );
}
