/** P05 痛點收集。移植自 next/PainStep.tsx、PainCard.tsx、pain.ts。選項預設不勾（mvp-screens.md §3.3）。 */
import { useState } from "react";
import { Button } from "../../../shared/ui/Button";
import { DecisionCard } from "../../../shared/ui/DecisionCard";
import { Choice, TextArea } from "../../../shared/ui/Field";
import { Notice } from "../../../shared/ui/Notice";
import { EmptyState, Skeleton } from "../../../shared/ui/States";
import { Tag } from "../../../shared/ui/Tag";
import { DiscoveryShell } from "../DiscoveryShell";
import { writeError, pendingOf, useDecide } from "../data";
import { usePicks, useRegen } from "../Regenerate";
import type { Checkpoint, PainCluster, Project } from "../types";
import s from "./PainsPage.module.css";

const SOURCES = ["爬蟲", "搜尋", "AI推測"] as const;

/** 優先用把關點排好序的結果；沒有就從研究報告轉成同格式。 */
function clustersOf(p: Project): PainCluster[] {
  const gate = [...p.checkpoints].reverse().find((c) => (c.kind as string) === "select_pain" && !c.superseded);
  const fromGate = (gate?.context as { pain_points?: PainCluster[] } | undefined)?.pain_points;
  const report = p.artifacts.research_report?.pain_points ?? [];
  if (fromGate?.length) return fromGate.map((c, i) => ({ ...c, unsupported: c.unsupported ?? Boolean(report[i]?.unsupported) }));
  return report.map((x, i) => {
    const by_source: PainCluster["by_source"] = {};
    for (const e of x.evidence) {
      const key = SOURCES.includes(e.source_type) ? e.source_type : "AI推測";
      by_source[key] = (by_source[key] ?? 0) + 1;
    }
    return { id: `pain-${i + 1}`, summary: x.summary, evidence_count: x.evidence.length, by_source, quotes: x.evidence, unsupported: Boolean(x.unsupported) };
  });
}

const onlyAi = (c: PainCluster) => (c.by_source["爬蟲"] ?? 0) + (c.by_source["搜尋"] ?? 0) === 0;
const host = (url: string) => { try { return new URL(url).hostname.replace(/^www\./, ""); } catch { return url.slice(0, 30); } };

function CountTag({ c }: { c: PainCluster }) {
  if (c.unsupported) return <Tag tone="warn">沒有找到佐證</Tag>;
  if (onlyAi(c)) return <Tag tone="ai">AI 推測</Tag>;
  return <Tag tone="plain">{c.evidence_count} 則引用</Tag>;
}

function Clusters({ clusters }: { clusters: PainCluster[] }) {
  const [index, setIndex] = useState(0);
  const current = clusters[Math.min(index, clusters.length - 1)]!;
  return (
    <>
      <p className={s.note}>依引用則數排列，則數不代表聲量。分群是 AI 整理的。</p>
      <div className={s.split}>
        <ul className={s.list} aria-label="痛點群">
          {clusters.map((c) => (
            <li key={c.id}>
              <button type="button" aria-current={c === current} onClick={() => setIndex(clusters.indexOf(c))}>
                <b>{c.summary}</b>
                <CountTag c={c} />
              </button>
            </li>
          ))}
        </ul>
        <section className={s.detail} aria-label="原文引用">
          <h2>{current.summary}</h2>
          {current.unsupported && <p>研究沒有找到支持這一群的外部資料，只是 AI 的推測。</p>}
          {!current.unsupported && current.quotes.length === 0 && <p>這一群沒有引用。</p>}
          {!current.unsupported && current.quotes.map((q, i) => (
            <blockquote key={i}>
              <p>「{q.quote}」</p>
              <footer>
                {q.url ? <><span>{host(q.url)}・{q.source_type === "爬蟲" ? "公開貼文" : q.source_type}</span><a href={q.url} target="_blank" rel="noopener noreferrer">看原文</a></> : <Tag tone="ai">AI 推測・沒有外部來源</Tag>}
              </footer>
            </blockquote>
          ))}
        </section>
      </div>
    </>
  );
}

/** 勾選與補充由頁面持有：重新產生期間決定卡不在畫面上，回來時還要在。 */
type Draft = { pickedFor: ReturnType<typeof usePicks>; note: string; setNote(v: string): void };

function Select({ pid, checkpoint, clusters, draft }: { pid: string; checkpoint: Checkpoint; clusters: PainCluster[]; draft: Draft }) {
  const [picked, setPicked] = draft.pickedFor(checkpoint);
  const { note, setNote } = draft;
  const decide = useDecide(pid);
  // 選項說明用分群資料組，不用後端的「2 則引用：爬蟲2」（內部用語）
  const describe = (id: string, fallback: string | null | undefined) => {
    const c = clusters.find((x) => x.id === id);
    if (!c) return fallback;
    return c.unsupported ? "沒有找到佐證" : onlyAi(c) ? "AI 推測" : `${c.evidence_count} 則引用`;
  };
  return (
    <DecisionCard kind="decide" title={checkpoint.question || "用哪些痛點往下做產品？"}
      primary={{
        label: picked.length ? `採納 ${picked.length} 個痛點` : "採納痛點",
        onClick: () => decide.mutate({ checkpointId: checkpoint.id, optionIds: picked, ...(note.trim() && { text: note.trim() }) }),
        blockedReason: picked.length ? undefined : "至少選 1 個",
      }}
      busy={decide.isPending} error={decide.isError ? writeError(decide.error) : undefined}
    >
      <p><Tag tone="ai">AI 推測</Tag> 分群還沒驗證，需要用問卷和訪談確認。</p>
      <Choice legend={`已選 ${picked.length}／${checkpoint.options.length} 個`} multi value={picked} onChange={setPicked}
        options={checkpoint.options.map((o) => { const description = describe(o.id, o.description); return { value: o.id, label: o.label, ...(description && { description }) }; })} />
      <TextArea label="給下一步的補充（選填）" hint="AI 做下一步時會參考，這一頁的結果不會變" rows={2} value={note} onChange={(e) => setNote(e.target.value)} />
    </DecisionCard>
  );
}

/** 能重新產生時，空狀態直接給同一顆按鈕。 */
function NothingFound() {
  const regen = useRegen();
  return (
    <EmptyState title="找不到相關的公開貼文" {...(regen && { action: <Button onClick={regen.open}>{regen.label}</Button> })}>
      {regen ? "換個說法或補關鍵字，再找一次。" : "可以到產品需求按「重做這一步」，換個說法再找一次。"}
    </EmptyState>
  );
}

export function PainsPage() {
  const pickedFor = usePicks();
  const [note, setNote] = useState("");
  return (
    <DiscoveryShell title="痛點收集" checkpointKind="select_pain" artifacts={["research_report"]}
      card={(p) => {
        const gate = pendingOf(p, "select_pain");
        return gate && <Select key={gate.id} pid={p.id} checkpoint={gate} clusters={clustersOf(p)} draft={{ pickedFor, note, setNote }} />;
      }}
    >
      {(p) => {
        const clusters = clustersOf(p);
        const warnings = (p.artifacts.research_report?.warnings ?? []).filter((x) => x.trim());
        const searching = p.stages.some((x) => x.id === "research" && x.status === "running");
        return (
          <>
            {warnings.length > 0 && <Notice tone="warn" title="有些資料沒有讀到"><ul>{warnings.map((w) => <li key={w}>{w}</li>)}</ul></Notice>}
            {clusters.length ? <Clusters clusters={clusters} />
              : searching ? <Skeleton label="正在收集公開貼文" />
              : p.stages.find((x) => x.id === "research")?.status === "pending" ? <EmptyState title="先完成需求">需求確認後，研究大師（AI）才會開始收集公開貼文。</EmptyState>
              : <NothingFound />}
          </>
        );
      }}
    </DiscoveryShell>
  );
}
