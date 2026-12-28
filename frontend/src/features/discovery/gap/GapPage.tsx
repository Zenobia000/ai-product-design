/** P07 競品缺口與專家問卷。移植自 next/GapStep.tsx。平台不寄信，只提供下載。 */
import { useEffect, useRef, useState } from "react";
import { useParams } from "react-router";
import { Button } from "../../../shared/ui/Button";
import { DecisionCard } from "../../../shared/ui/DecisionCard";
import { Notice } from "../../../shared/ui/Notice";
import { EmptyState, Skeleton } from "../../../shared/ui/States";
import { Tag } from "../../../shared/ui/Tag";
import { DiscoveryShell } from "../DiscoveryShell";
import { writeError, pendingOf, useDecide } from "../data";
import { download, useArtifact } from "../report";
import type { Checkpoint, GapQuestionnaire, MatrixCell, ResearchReport } from "../types";
import { CompetitorWarnings } from "../warnings";
import s from "./GapPage.module.css";

const CELL: Record<MatrixCell, string> = { has: "✓ 有", partial: "◐ 部分", none: "— 沒有", unknown: "未知" };
const OURS = { yes: "✓ 有", to_verify: "待驗證", later: "後續" } as const;
const KIND = { info_gap: "資訊缺口，建議詢問", ai_only: "只有 AI 模擬", evidence_sufficient: "證據充足，不問" } as const;

function Expert({ pid, checkpoint, empty }: { pid: string; checkpoint: Checkpoint; empty: boolean }) {
  const decide = useDecide(pid);
  const [error, setError] = useState<string>();
  const [downloading, setDownloading] = useState(false);
  const choose = (option: string) => decide.mutate({ checkpointId: checkpoint.id, optionIds: [option] });

  async function exportThen(option: string, path: string, name: string) {
    setDownloading(true);
    setError(undefined);
    try {
      await download(`/projects/${pid}${path}`, name);
      choose(option);
    } catch (e) {
      setError(e instanceof Error ? e.message : "下載失敗");
    } finally {
      setDownloading(false);
    }
  }

  return (
    <DecisionCard kind="decide" title={checkpoint.question || "這些缺口要怎麼補？"}
      primary={empty
        ? { label: "往下", onClick: () => choose("export") }
        : { label: "下載問卷並往下", onClick: () => void exportThen("export", "/questionnaire.md", "questionnaire.md") }}
      secondary={{ label: "直接進行訪談", onClick: () => choose("interview") }}
      busy={decide.isPending || downloading} error={error ?? (decide.isError ? writeError(decide.error) : undefined)}
    >
      <p>平台不寄信。下載題目自己問專家，收回答案後在下一步上傳。</p>
      <div><Button variant="quiet" small onClick={() => choose("skip")}>先不問，直接往下</Button></div>
    </DecisionCard>
  );
}

/** 表格比外框寬時，提示可以左右滑。 */
function useOverflow() {
  const box = useRef<HTMLDivElement>(null);
  const [over, setOver] = useState(false);
  useEffect(() => {
    const measure = () => setOver(!!box.current && box.current.scrollWidth > box.current.clientWidth + 1);
    measure();
    void document.fonts?.ready.then(measure);
    window.addEventListener("resize", measure);
    return () => window.removeEventListener("resize", measure);
  }, []);
  return [box, over] as const;
}

function Gaps({ g }: { g: GapQuestionnaire }) {
  const [box, over] = useOverflow();
  // 依名稱對：表格的欄位順序以 competitors 為準
  const meta = g.matrix.competitors.map((name) => g.competitor_meta?.find((c) => c.name === name) ?? { name, url: null, ai_inferred: false });
  const { features, competitors } = g.matrix;
  // 2026-12-28 以前存的表是一列一個競品；功能數和競品數不同時看得出來，轉成一列一個功能
  const old = features.length !== competitors.length && g.matrix.cells.length === competitors.length;
  const cells = old ? features.map((_, i) => g.matrix.cells.map((row) => row[i] ?? "unknown")) : g.matrix.cells;
  return (
    <>
      {over && <p className={s.note}>左右滑動看其他競品</p>}
      <div ref={box} className={s.scroll} tabIndex={0} role="region" aria-label="競品比較表">
        <table className={s.matrix}>
          <thead>
            <tr>
              <th scope="col">功能</th>
              {meta.map((c) => <th key={c.name} scope="col">{c.url && /^https?:/i.test(c.url) ? <a href={c.url} target="_blank" rel="noopener noreferrer">{c.name}</a> : <span>{c.name}</span>}{c.ai_inferred && <Tag tone="ai">AI 推測</Tag>}</th>)}
              <th scope="col">本案概念</th>
            </tr>
          </thead>
          <tbody>
            {features.map((f, i) => (
              <tr key={f}>
                <th scope="row">{f}</th>
                {cells[i]?.map((cell, j) => <td key={j}>{CELL[cell]}</td>)}
                <td>{g.matrix.ours?.[i] ? OURS[g.matrix.ours[i]!] : "還沒決定"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className={s.note}>依研究報告整理；沒提到的標成未知。</p>

      <section className={s.block} aria-label="產品機會點">
        <h2>產品機會點</h2>
        {g.opportunities.length === 0 && <p>研究報告沒有整理出機會點。</p>}
        <ul>{g.opportunities.map((o) => <li key={o.id}>{o.text}<small>待驗證：{o.to_verify}（{o.evidence_count} 則引用）</small></li>)}</ul>
      </section>

      <section className={s.block} aria-label="缺口與問卷題目">
        <h2>缺口與問卷題目</h2>
        {g.questions.length === 0 ? <p>目前的資料已足夠，不需要問卷。</p> : <p><Tag tone="ai">題目由 AI 草擬</Tag></p>}
        <ul>
          {g.gaps.map((gap) => {
            const question = g.questions.find((q) => q.gap_id === gap.id);
            return (
              <li key={gap.id}>
                <b>{gap.question}</b>
                <small>{KIND[gap.kind]}</small>
                {question && <span>問卷題目：{question.text}（會補：{question.helps_with}）</span>}
              </li>
            );
          })}
        </ul>
      </section>

      {g.questions.length > 0 && (
        <section className={s.phone} aria-label="問卷手機預覽">
          <p><b>問卷手機預覽</b>（示意，平台不寄出）</p>
          <ol>{g.questions.map((q) => <li key={q.id}>{q.text}</li>)}</ol>
        </section>
      )}
    </>
  );
}

export function GapPage() {
  const { pid = "" } = useParams();
  const gap = useArtifact<GapQuestionnaire>(pid, "gap_questionnaire");
  const research = useArtifact<ResearchReport>(pid, "research_report");
  return (
    <DiscoveryShell title="競品缺口與專家問卷" checkpointKind="expert_decide" artifacts={["gap_questionnaire"]}
      card={(p) => {
        const gate = pendingOf(p, "expert_decide");
        return gate && <Expert key={gate.id} pid={p.id} checkpoint={gate} empty={gap.data?.questions.length === 0} />;
      }}
    >
      {() => {
        if (gap.isPending) return <Skeleton label="正在整理競品與缺口" />;
        if (gap.isError) return <Notice tone="warn" title="讀不到缺口分析" live="alert" />;
        if (!gap.data) return <EmptyState title="還沒有缺口分析">辯論後決定要驗證的假設，就會整理出來。</EmptyState>;
        return (
          <>
            <CompetitorWarnings report={research.data} />
            <Gaps g={gap.data} />
          </>
        );
      }}
    </DiscoveryShell>
  );
}
