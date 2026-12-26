/** P06 人設辯論。移植自 next/PersonaStep.tsx。第一層入口卡，第二層報告彈窗，兩層共用同一份決定狀態。 */
import { useState } from "react";
import { useParams } from "react-router";
import { ReportDialog } from "../../../shared/ui/Dialog";
import { DecisionCard } from "../../../shared/ui/DecisionCard";
import { Choice, TextArea } from "../../../shared/ui/Field";
import { EntryCard } from "../../../shared/ui/Prototype";
import { Notice } from "../../../shared/ui/Notice";
import { EmptyState, Skeleton } from "../../../shared/ui/States";
import { Tag } from "../../../shared/ui/Tag";
import { DiscoveryShell } from "../DiscoveryShell";
import { writeError, decidedOf, decisionText, pendingOf, useDecide } from "../data";
import { RegenInReport, usePicks } from "../Regenerate";
import { useArtifact, useReportView } from "../report";
import type { Checkpoint, PersonaDebate } from "../types";
import s from "./DebatePage.module.css";

type Question = PersonaDebate["questions"][number];
type Persona = PersonaDebate["personas"][number];
type Turn = Question["turns"][number];
type Stance = Turn["stance"];

const DISCLAIMER = "模擬辯論只能提出假設，不能當成真人證據。";
const summary = (d: PersonaDebate) =>
  `${d.personas.length} 個人設・${d.questions.length} 題・${d.questions.reduce((n, q) => n + q.turns.length, 0)} 則發言・全部是 AI 模擬`;
const group = (cp: Checkpoint, name: string) =>
  cp.options.filter((o) => (o.preview as { group?: string } | null | undefined)?.group === name)
    .map((o) => ({ value: o.id, label: o.label, ...(o.description && { description: o.description }) }));

/** 每位有發言的人設，加上他照輪次排好的發言。沒有發言的人設不列、不算人數。 */
function speakers(d: PersonaDebate, q: Question) {
  return d.personas.flatMap((persona) => {
    const turns = q.turns.filter((t) => t.persona_id === persona.id).sort((a, b) => a.round - b.round);
    return turns.length ? [{ persona, turns, first: turns[0]!, last: turns.at(-1)! }] : [];
  });
}
type Speaker = ReturnType<typeof speakers>[number];

/** 各立場幾人：一律看發言的 stance。at 決定看一開始還是最後。 */
function tally(all: Speaker[], at: "first" | "last") {
  const by = (stance: Stance) => all.filter((x) => x[at].stance === stance);
  return { pro: by("pro"), con: by("con"), neutral: by("neutral") };
}

/** 入口卡的一句話：只用第 1 題的發言數人頭，不推論原因。 */
function conclusion(d: PersonaDebate) {
  const q = d.questions[0];
  if (!q) return undefined;
  const { pro, con, neutral } = tally(speakers(d, q), "last");
  const total = pro.length + con.length + neutral.length;
  if (!total) return undefined;
  const parts = [pro.length && `${pro.length} 位選「${q.pro_label}」`, con.length && `${con.length} 位選「${q.con_label}」`, neutral.length && `${neutral.length} 位沒有選邊`].filter(Boolean);
  const more = d.questions.length > 1 ? `，另有 ${d.questions.length - 1} 題` : "";
  return `${q.text}${total} 位模擬人設中，${parts.join("、")}${more}`;
}

/** 小結最後一行，由程式算。 */
function outcome(q: Question, all: Speaker[]) {
  const { pro, con, neutral } = tally(all, "last");
  if (!all.length) return undefined;
  const sides = [[pro.length, `傾向「${q.pro_label}」`], [con.length, `傾向「${q.con_label}」`], [neutral.length, "沒有選邊"]] as const;
  const unanimous = sides.find(([n]) => n === all.length);
  if (unanimous) return `最後：${all.length} 人都${unanimous[1]}`;
  const parts = sides.flatMap(([n, what]) => (n ? [`${n} 人${what}`] : []));
  const tie = pro.length > 0 && pro.length === con.length ? "，兩邊一樣多" : "";
  return `最後：${all.length} 人中，${parts.join("、")}${tie}`;
}

/** 轉到最後立場的那一則：從最後一則往前，連續同一立場的第一則。 */
function turningPoint(turns: Turn[]) {
  let i = turns.length - 1;
  while (i > 0 && turns[i - 1]!.stance === turns[i]!.stance) i--;
  return turns[i]!;
}

function PersonaCard({ q, x }: { q: Question; x: Speaker }) {
  const { persona, turns, first, last } = x;
  const changed = first.stance !== last.stance ? turningPoint(turns) : undefined;
  const rest = turns.filter((t) => t !== first && t !== changed);
  const age = persona.age !== null ? `${persona.age} 歲` : "";
  const side = last.stance === "neutral" ? "改為沒有選邊" : `改為傾向「${last.stance === "pro" ? q.pro_label : q.con_label}」`;
  return (
    <article className={s.card} aria-label={persona.name}>
      <p>
        <b>{persona.role || persona.name}</b>
        <small>　{persona.role ? [persona.name, age].filter(Boolean).join("・") : age}</small>
      </p>
      <div>
        {first.round !== 1 && <small>第 {first.round} 輪才留下發言</small>}
        <blockquote>「{first.text}」</blockquote>
      </div>
      {changed ? (
        <div className={s.changed}>
          <p><b>後來改變想法</b>　{side}</p>
          <blockquote>「{changed.text}」</blockquote>
        </div>
      ) : turns.length > 1 && <small>立場沒變</small>}
      {rest.length > 0 && (
        <details className={s.more}>
          <summary>看{persona.name}的其他發言（{rest.length} 則）</summary>
          <ul>{rest.map((t) => <li key={t.round}><small>第 {t.round} 輪</small>「{t.text}」</li>)}</ul>
        </details>
      )}
      <small>{persona.grounded_in.length ? `依據公開貼文 ${persona.grounded_in.length} 則` : "沒有對應的公開貼文"}</small>
    </article>
  );
}

function WholeDebate({ q, personas }: { q: Question; personas: Persona[] }) {
  const rounds = [...new Set(q.turns.map((t) => t.round))].sort((a, b) => a - b);
  return (
    <details className={s.more}>
      <summary>依順序看整場辯論（{q.turns.length} 則）</summary>
      {rounds.map((round) => (
        <div key={round}>
          <h4>第 {round} 輪</h4>
          <ul>
            {q.turns.filter((t) => t.round === round).map((t) => {
              const who = personas.find((p) => p.id === t.persona_id);
              return <li key={t.persona_id}><b>{who?.name ?? t.persona_id}</b>{who?.role && <small>（{who.role}）</small>}：「{t.text}」</li>;
            })}
          </ul>
        </div>
      ))}
    </details>
  );
}

function QuestionReport({ d, q, index }: { d: PersonaDebate; q: Question; index: number }) {
  const all = speakers(d, q);
  const start = tally(all, "first");
  const concerns = [[q.pro_label, q.pro_concern], [q.con_label, q.con_concern]]   // AI 寫的；舊報告沒有這兩欄
    .flatMap(([label, text]) => (text ? [`主張「${label}」的人在意：${text}`] : []));
  const last = outcome(q, all);
  const cards = (list: Speaker[]) => list.map((x) => <PersonaCard key={x.persona.id} q={q} x={x} />);
  return (
    <section className={s.question} aria-label={`第 ${index + 1} 題`}>
      <h3>第 {index + 1} 題：{q.text}</h3>
      {(concerns.length > 0 || last) && (
        <div className={s.summary} role="group" aria-label="小結">
          <p><Tag tone="ai">AI 推測</Tag></p>
          {last && <p><b>{last}</b></p>}
          {concerns.map((line) => <p key={line}>{line}</p>)}
        </div>
      )}
      {q.one_sided && q.one_sided_note && <Notice tone="warn" title={q.one_sided_note} level={3} />}
      <div className={s.camps}>
        {(["pro", "con"] as const).map((side) => (
          <div key={side} className={s.camp}>
            <h4>一開始主張「{side === "pro" ? q.pro_label : q.con_label}」（{start[side].length} 人）</h4>
            {start[side].length ? cards(start[side]) : <p>一開始沒有人主張這邊</p>}
          </div>
        ))}
      </div>
      {start.neutral.length > 0 && (
        <div className={s.camp}>
          <h4>一開始沒有選邊（{start.neutral.length} 人）</h4>
          {cards(start.neutral)}
        </div>
      )}
      {q.common_ground.length > 0 && (
        <div className={s.camp}>
          <h4>AI 整理的共識</h4>
          <ul>{q.common_ground.map((line) => <li key={line}>{line}</li>)}</ul>
        </div>
      )}
      <WholeDebate q={q} personas={d.personas} />
    </section>
  );
}

export function Report({ d }: { d: PersonaDebate }) {
  return (
    <div className={s.report}>
      <Notice tone="info" title={DISCLAIMER} level={3} />
      {d.questions.map((q, i) => <QuestionReport key={q.id} d={d} q={q} index={i} />)}
      <section className={s.question} aria-label="還沒驗證的假設">
        <h3>還沒驗證的假設</h3>
        {d.hypotheses.length ? <ul>{d.hypotheses.map((h) => <li key={h.id}>{h.text}</li>)}</ul> : <p>這次沒有留下待驗證假設。</p>}
      </section>
    </div>
  );
}

export function DebatePage() {
  const { pid = "" } = useParams();
  const view = useReportView();
  const debate = useArtifact<PersonaDebate>(pid, "persona_debate");
  const decide = useDecide(pid);
  const focusFor = usePicks();
  const hypothesesFor = usePicks();
  const [note, setNote] = useState("");

  const card = (gate: Checkpoint) => {
    const [focus, setFocus] = focusFor(gate);
    const [hypotheses, setHypotheses] = hypothesesFor(gate);
    return (
    <DecisionCard kind="decide" title="先服務誰？哪些假設要驗證？"
      primary={{
        label: "用問卷驗證假設",
        onClick: () => decide.mutate({ checkpointId: gate.id, optionIds: [...focus, ...hypotheses], ...(note.trim() && { text: note.trim() }) }, { onSuccess: view.close }),
        blockedReason: hypotheses.length ? undefined : "至少勾 1 個假設",
      }}
      secondary={{ label: "直接產出產品計畫", onClick: () => decide.mutate({ checkpointId: gate.id, optionIds: ["skip"] }, { onSuccess: view.close }) }}
      busy={decide.isPending} error={decide.isError ? writeError(decide.error) : undefined}
    >
      <Choice legend="產品先服務哪一種人？（可複選）" multi options={group(gate, "focus")} value={focus} onChange={setFocus} />
      <Choice legend="哪些假設要排進驗證？" multi options={group(gate, "hypothesis")} value={hypotheses} onChange={setHypotheses} />
      <TextArea label="給下一步的補充（選填）" hint="選「用問卷驗證假設」時才會用到，這一頁的結果不會變" rows={2} value={note} onChange={(e) => setNote(e.target.value)} />
      <p>直接產出會略過問卷與真人資料，概念書會標明尚未用真人驗證。</p>
    </DecisionCard>
    );
  };

  return (
    <DiscoveryShell title="人設辯論" checkpointKind="debate_decide" artifacts={["persona_debate"]}
      card={(p) => {
        const gate = pendingOf(p, "debate_decide");
        return gate && !view.open ? card(gate) : null;
      }}
    >
      {(p) => {
        const gate = pendingOf(p, "debate_decide");
        const d = debate.data;
        if (debate.isPending) return <Skeleton label="正在讀取辯論結果" />;
        if (debate.isError) return <Notice tone="warn" title="讀不到辯論結果" live="alert" />;
        if (!d) return <EmptyState title="還沒有辯論結果">選好痛點後，人設會開始辯論。</EmptyState>;
        return (
          <>
            <EntryCard title="人設辯論結果" summary={summary(d)} conclusion={conclusion(d)} onOpen={view.show} />
            <p><Tag tone="ai">AI 推測</Tag> {DISCLAIMER}</p>
            {view.open && (
              <ReportDialog title="人設辯論結果" sub={summary(d)} onClose={view.close} aside={gate ? card(gate) : decidedOf(p, "debate_decide") && <p>當時的決定：{decisionText(decidedOf(p, "debate_decide")!)}</p>}>
                <Report d={d} />
                <RegenInReport close={view.close} />
              </ReportDialog>
            )}
          </>
        );
      }}
    </DiscoveryShell>
  );
}
