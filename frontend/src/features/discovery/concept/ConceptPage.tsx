/** P09 產品概念書與功能範圍。移植自 next/ConceptView.tsx。採用前再次確認（mvp-screens.md §3.4）。 */
import { RegenInReport, usePicks } from "../Regenerate";
import { useState } from "react";
import { useParams } from "react-router";
import { useQuery } from "@tanstack/react-query";
import { ApiFailure, api } from "../../../shared/api/client";
import { projectKey } from "../../../shared/api/queries";
import { ConfirmDecision } from "../../../shared/ui/ConfirmDecision";
import { DecisionCard } from "../../../shared/ui/DecisionCard";
import { ReportDialog } from "../../../shared/ui/Dialog";
import { Choice, TextArea } from "../../../shared/ui/Field";
import { Notice } from "../../../shared/ui/Notice";
import { EntryCard } from "../../../shared/ui/Prototype";
import { EmptyState, Skeleton } from "../../../shared/ui/States";
import { Tag } from "../../../shared/ui/Tag";
import { DiscoveryShell } from "../DiscoveryShell";
import { writeError, decidedOf, decisionText, pendingOf, useDecide } from "../data";
import { useReportView } from "../report";
import type { Checkpoint, Concept, ConceptSource } from "../types";
import { CompetitorWarnings } from "../warnings";
import { heardFacts, humanGap, saidLabel, STANCE, stances } from "./hypotheses";
import s from "./ConceptPage.module.css";

function Source({ source, count }: { source: ConceptSource; count?: number | undefined }) {
  if (!source) return null;
  if (source === "human_verified") return <Tag tone="human">{count ? `${count} 位受訪者支持` : "有受訪者支持"}</Tag>;
  if (source === "research") return <Tag tone="plain">{count ? `研究 ${count} 則引用` : "研究"}</Tag>;
  if (source === "user") return <Tag tone="plain">你提供</Tag>;
  return <Tag tone="ai">{source === "ai_simulated" ? "AI 模擬" : "AI 推測"}</Tag>;
}

const filled = (c: Concept) => `v${c.version}・${c.sections.filter((x) => x.status !== "not_generated").length}／${c.sections.length} 段有內容`;
const summary = (c: Concept) => `${filled(c)}・${c.unverified.length} 處還沒驗證`;
/** 決定前要知道的三個數字；0 也要寫。 */
const facts = (c: Concept) => [
  `有研究依據 ${c.stats?.research ?? 0}／${c.stats?.items ?? 0} 項`,
  heardFacts(c),
  `還沒驗證 ${c.unverified.length} 處`,
];

function Book({ concept }: { concept: Concept }) {
  return (
    <div className={s.book}>
      {concept.sections.map((section, i) => (
        <section key={section.id} aria-label={section.title}>
          <h3>{i + 1}. {section.title}{section.status === "unverified" && <Tag tone="warn">還沒驗證</Tag>}</h3>
          {section.status === "not_generated" ? <p>這一段這次沒有產生。</p> : (
            <ul>{section.items.map((item, j) => (
              <li key={j}><b>{item.label}</b> {item.text} {item.testimonies?.length ? <Tag tone="human">{saidLabel(item)}</Tag> : <Source source={item.source} count={item.evidence_count} />}
                {item.testimonies?.map((t) => (
                  <blockquote key={t.id}>{stances(item).length > 1 && <b>{STANCE[t.stance ?? "none"]}</b>}「{t.quote}」<small>{t.respondent_label.startsWith("受訪者") ? t.respondent_label : `受訪者 ${t.respondent_label}`}・證言 {t.id}</small></blockquote>
                ))}
              </li>
            ))}</ul>
          )}
        </section>
      ))}
      <section aria-label="還沒驗證的地方">
        <h3>還沒驗證的地方</h3>
        {concept.unverified.length ? <ul>{concept.unverified.map((u) => <li key={u.text}>{u.text}</li>)}</ul> : <p>目前沒有標出還沒驗證的地方。</p>}
      </section>
    </div>
  );
}

/** 勾選與備註由頁面持有：入口卡與報告彈窗共用同一份。 */
type Draft = { chosenFor: ReturnType<typeof usePicks>; note: string; setNote(v: string): void };

function Scope({ pid, checkpoint, concept, draft, onDone }: { pid: string; checkpoint: Checkpoint; concept: Concept; draft: Draft; onDone(): void }) {
  const decide = useDecide(pid);
  const { note, setNote } = draft;
  // 使用者在原型頁要求、被判成新功能的項目：標出來並先勾好（取消後不會再勾回來）
  const asked = checkpoint.options.filter((o) => o.id.startsWith("mvp-new-")).map((o) => o.id);
  const [chosen, setChosen] = draft.chosenFor(checkpoint, asked);
  const [confirming, setConfirming] = useState(false);
  const labels = checkpoint.options.filter((o) => chosen.includes(o.id)).map((o) => o.label);
  return (
    <>
      <DecisionCard kind="decide" title="要用這個方案開始設計產品嗎？"
        primary={{ label: "開始設計介面", onClick: () => setConfirming(true), blockedReason: chosen.length ? undefined : "至少勾 1 個功能" }}
        busy={decide.isPending} error={decide.isError ? writeError(decide.error) : undefined}
      >
        {humanGap(concept) && <p><Tag tone="warn">{humanGap(concept)}</Tag></p>}
        {asked.length > 0 && <p>要保留的功能也要勾</p>}
        <Choice legend="第一版要做哪些功能？" multi value={chosen} onChange={setChosen}
          options={checkpoint.options.map((o) => ({ value: o.id, label: asked.includes(o.id) ? `${o.label}（你剛要求的）` : o.recommended ? `${o.label}（AI 建議）` : o.label, ...(o.description && { description: o.description }) }))} />
        <TextArea label="給下一步的補充（選填）" hint="AI 做下一步時會參考，這一頁的結果不會變" rows={2} value={note} onChange={(e) => setNote(e.target.value)} />
      </DecisionCard>
      {confirming && (
        <ConfirmDecision title="採用這份概念書？" confirm="開始設計介面" busy={decide.isPending}
          basis={[`概念書 v${concept.version}`, `功能範圍：${labels.join("、")}`]}
          unverified={[...(humanGap(concept) ? [humanGap(concept)!] : []), ...concept.unverified.map((u) => u.text)]}
          next="設計大師（AI）會提出 3 個視覺提案。" onClose={() => setConfirming(false)}
          onConfirm={() => decide.mutate(
            { checkpointId: checkpoint.id, optionIds: chosen, ...(note.trim() && { text: note.trim() }) },
            { onSuccess: onDone, onSettled: () => setConfirming(false) },
          )} />
      )}
    </>
  );
}

export function ConceptPage() {
  const { pid = "" } = useParams();
  const view = useReportView();
  const concept = useQuery({
    queryKey: [...projectKey(pid), "concept"],
    queryFn: () => api<Concept>(`/projects/${pid}/concept`).catch((e: unknown) => (e instanceof ApiFailure && e.status === 404 ? null : Promise.reject(e))),
  });
  const c = concept.data;
  const chosenFor = usePicks();
  const [note, setNote] = useState("");
  const draft = { chosenFor, note, setNote };

  return (
    <DiscoveryShell title="產品概念書" checkpointKind="select_mvp" artifacts={["idea_brief", "research_report", "persona_debate"]}
      card={(p) => {
        const gate = pendingOf(p, "select_mvp");
        return gate && c && !view.open ? <Scope key={gate.id} pid={p.id} checkpoint={gate} concept={c} draft={draft} onDone={view.close} /> : null;
      }}
    >
      {(p) => {
        const gate = pendingOf(p, "select_mvp");
        if (concept.isPending) return <Skeleton label="正在整理概念書" />;
        if (concept.isError) return <Notice tone="warn" title="讀不到概念書" live="alert" />;
        if (!c) return <EmptyState title="還沒有概念書">研究完成後，研究大師（AI）會整理成概念書。</EmptyState>;
        // 這一輪在辯論頁選了略過：使用者沒看過競品頁（舊一輪的缺口分析可能還在，所以看決定，不看有沒有缺口分析）
        const skippedGap = decidedOf(p, "debate_decide")?.user_decision?.option_ids.includes("skip");
        return (
          <>
            {skippedGap && <CompetitorWarnings report={p.artifacts.research_report} />}
            <EntryCard title="產品概念書" summary={filled(c)} facts={facts(c)} conclusion={c.sections.find((x) => x.id === "one_liner")?.items[0]?.text} onOpen={view.show} />
            {humanGap(c) && <p><Tag tone="warn">{humanGap(c)}</Tag></p>}
            {view.open && (
              <ReportDialog title="產品概念書" sub={summary(c)} onClose={view.close}
                aside={gate ? <Scope key={gate.id} pid={p.id} checkpoint={gate} concept={c} draft={draft} onDone={view.close} /> : decidedOf(p, "select_mvp") && <p>當時的決定：{decisionText(decidedOf(p, "select_mvp")!)}</p>}>
                <Book concept={c} />
                <RegenInReport close={view.close} />
              </ReportDialog>
            )}
          </>
        );
      }}
    </DiscoveryShell>
  );
}
