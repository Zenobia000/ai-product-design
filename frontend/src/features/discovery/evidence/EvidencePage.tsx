/** P08 真人證據。移植自 next/EvidenceStep.tsx。第二層：結論與證言逐則核可。 */
import { useEffect, useRef, useState } from "react";
import { useParams } from "react-router";
import { useClosed } from "../../../shared/ui/Closed";
import { Button } from "../../../shared/ui/Button";
import { DecisionCard } from "../../../shared/ui/DecisionCard";
import { ConfirmDialog, ReportDialog } from "../../../shared/ui/Dialog";
import { Notice } from "../../../shared/ui/Notice";
import { EntryCard } from "../../../shared/ui/Prototype";
import { EmptyState, Skeleton } from "../../../shared/ui/States";
import { Tag } from "../../../shared/ui/Tag";
import { DiscoveryShell } from "../DiscoveryShell";
import { writeError, decidedOf, decisionText, pendingOf, useDecide } from "../data";
import { useReportView } from "../report";
import type { Checkpoint, EvidenceFile, EvidenceReport, Testimony } from "../types";
import { InterviewDialog, UploadDialog } from "./EvidenceDialogs";
import { useEvidence, useEvidenceActions } from "./evidence";
import s from "./EvidencePage.module.css";

const STANCE = { support: "支持", refute: "反駁", mixed: "兩面" } as const;
const SAID = { support: "支持", refute: "反駁", reserved: "有保留" } as const;
const FINDING = { verified: "已驗證", pending_review: "待複核", unverified: "還沒驗證" } as const;

const summary = (e: EvidenceReport) => `${e.counts.files} 份資料・${e.testimonies.length} 則證言・${e.counts.pending} 則待複核`;

/** 入口卡的一句話：已驗證、受訪者最多的那條結論。 */
function conclusion(e: EvidenceReport) {
  const top = e.findings.filter((f) => f.status === "verified").sort((a, b) => b.respondent_count - a.respondent_count)[0];
  if (top) return `「${top.statement}」（${STANCE[top.stance]}・真人 ${top.respondent_count} 位）`;
  return e.findings.length ? `${e.findings.length} 條結論都還沒驗證` : undefined;
}

type Review = (t: Testimony, status: "verified" | "rejected") => void;

function Quote({ report, t, stance = false, busy, onReview }: { report: EvidenceReport; t: Testimony; stance?: boolean; busy: boolean; onReview?: Review | undefined }) {
  const file = report.files.find((x) => x.id === t.file_id);
  return (
    <blockquote>
      <p>「{t.quote}」</p>
      <small>{t.respondent_label}・{file?.name ?? "檔案已刪除"} 第 {t.locator.line_start}–{t.locator.line_end} 行・同意範圍：{file?.consent.scope ?? "—"}</small>
      <div className={s.review}>
        {stance && t.stance && <Tag tone="plain">{SAID[t.stance]}</Tag>}
        <Tag tone={t.review_status === "verified" ? "ok" : t.review_status === "rejected" ? "bad" : "warn"}>
          {t.review_status === "verified" ? "已核可" : t.review_status === "rejected" ? "已退回" : "待你複核"}
        </Tag>
        {onReview && t.review_status !== "verified" && <Button small busy={busy} onClick={() => onReview(t, "verified")}>核可</Button>}
        {onReview && t.review_status !== "rejected" && <Button small busy={busy} onClick={() => onReview(t, "rejected")}>退回</Button>}
      </div>
    </blockquote>
  );
}

/** 按下後那則證言會移到別段，原本的按鈕不見了：說明去了哪裡，並接住鍵盤焦點。 */
function Moved({ children }: { children: string }) {
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => box.current?.focus(), []);
  return <div ref={box} tabIndex={-1}><Notice tone="info" title={children} live="status" level={3} /></div>;
}

const LOOSE = "loose";
const REJECTED = "rejected";

function Findings({ pid, report }: { pid: string; report: EvidenceReport }) {
  const { review } = useEvidenceActions(pid);
  const closed = useClosed(pid);
  const [moved, setMoved] = useState<{ from: string; n: number; text: string } | null>(null);
  const rejected = report.testimonies.filter((t) => t.review_status === "rejected");
  const loose = report.testimonies.filter((t) => t.review_status !== "rejected" && !report.findings.some((f) => f.testimony_ids.includes(t.id)));
  const waiting = loose.filter((t) => t.review_status === "pending").length;
  const shown = [...report.findings.map((f) => f.id), ...(loose.length ? [LOOSE] : []), ...(rejected.length ? [REJECTED] : [])];

  const quotes = (from: string, rows: Testimony[]) => {
    const onReview: Review = (t, status) => {
      setMoved(null);
      review.mutate({ id: t.id, status }, {
        onSuccess: () => {
          if (status === "rejected") setMoved({ from, n: Date.now(), text: "已退回，移到最下面的「已退回的證言」。" });
          else if (from === REJECTED) setMoved({ from, n: Date.now(), text: "已核可，放到「沒有歸到結論的證言」。" });
        },
      });
    };
    return (
      <>
        {note(from)}
        {rows.map((t) => <Quote key={t.id} report={report} t={t} stance={from === LOOSE || from === REJECTED} busy={review.isPending} onReview={closed ? undefined : onReview} />)}
      </>
    );
  };
  const note = (from: string) => moved?.from === from && <Moved key={moved.n}>{moved.text}</Moved>;
  return (
    <div className={s.findings}>
      {report.one_sided_note && <Notice tone="warn" title={report.one_sided_note} level={3} />}
      {report.findings.length === 0 && loose.length === 0 && <p>還沒有整理出結論。</p>}
      {report.findings.map((f) => (
        <section key={f.id} className={s.finding} aria-label={f.statement}>
          <h3>{f.statement}</h3>
          <p>
            {f.respondent_count > 0 ? <Tag tone="human">真人 {f.respondent_count} 位</Tag> : <Tag tone="plain">{f.testimony_ids.length > 0 ? "還沒有核可的證言" : "沒有證言"}</Tag>}{" "}
            <Tag tone={f.status === "verified" ? "ok" : "warn"}>{FINDING[f.status]}</Tag> {STANCE[f.stance]}
          </p>
          {quotes(f.id, report.testimonies.filter((t) => f.testimony_ids.includes(t.id)))}
        </section>
      ))}
      {moved && !shown.includes(moved.from) && note(moved.from)}
      {loose.length > 0 && (
        <section className={s.finding} aria-label="沒有歸到結論的證言">
          <h3>沒有歸到結論的證言（{loose.length} 則）</h3>
          <p>
            {report.findings.length ? "AI 沒有把這些話歸到上面的結論" : "AI 沒有整理出結論"}
            {waiting > 0 ? `${report.findings.length ? "，" : "。"}請逐則核可或退回。還有 ${waiting} 則待你複核。` : "。"}
          </p>
          {quotes(LOOSE, loose)}
        </section>
      )}
      {rejected.length > 0 && (
        <section className={s.finding} aria-label="已退回的證言">
          <h3>已退回的證言（{rejected.length} 則）</h3>
          <p>這些話不會算進結論和概念書。退回錯了，可以再按「核可」，會放到「沒有歸到結論的證言」。</p>
          {quotes(REJECTED, rejected)}
        </section>
      )}
      {review.isError && <Notice tone="bad" title="沒有收到結果，請先重新讀取" live="alert" level={3} />}
    </div>
  );
}

function Files({ pid, files }: { pid: string; files: EvidenceFile[] }) {
  const { remove } = useEvidenceActions(pid);
  const closed = useClosed(pid);
  const [target, setTarget] = useState<EvidenceFile | null>(null);
  if (!files.length) return null;
  return (
    <section className={s.files} aria-label="已上傳檔案">
      <h2>已上傳檔案</h2>
      <ul>
        {files.map((f) => <li key={f.id}><span>{f.name}{f.extracted === false && <> <Tag tone="warn">還沒擷取</Tag></>}</span>{!closed && <Button variant="quiet" small aria-label={`刪除 ${f.name}`} onClick={() => setTarget(f)}>刪除</Button>}</li>)}
      </ul>
      {target && (
        <ConfirmDialog title={`刪除 ${target.name}？`} confirm="刪除" busy={remove.isPending} onClose={() => setTarget(null)}
          onConfirm={() => remove.mutate(target.id, { onSuccess: () => setTarget(null) })}>
          <p>這個檔案的證言也會一起刪掉。</p>
        </ConfirmDialog>
      )}
    </section>
  );
}

export function EvidencePage() {
  const { pid = "" } = useParams();
  const view = useReportView();
  const evidence = useEvidence(pid);
  const { extract } = useEvidenceActions(pid);
  const decide = useDecide(pid);
  const [dialog, setDialog] = useState<"upload" | "interview" | null>(null);
  const report = evidence.data;
  const closed = useClosed(pid);
  const [notStarted, setNotStarted] = useState(false);
  const saved = (started: boolean) => { extract.reset(); setNotStarted(!started); setDialog(null); };
  const start = () => extract.mutate(undefined, { onSuccess: () => setNotStarted(false) });
  // 存好了但沒開始擷取。讀得到資料就看檔案；讀不到時（例如剛斷線）記得剛才那一次，不讓人以為沒存到
  const waiting = report?.files.filter((f) => f.extracted === false).length ?? 0;
  const idle = report?.extract_status !== "running" && report?.extract_status !== "error";
  const unread = !closed && idle && (evidence.isError ? notStarted : waiting > 0);

  const card = (gate: Checkpoint) => {
    const verified = report?.counts.verified ?? 0;
    const title = evidence.isError ? "現在讀不到訪談資料，要先往下嗎？"
      : !report?.files.length ? "沒有訪談資料，要先往下嗎？"
      : report.testimonies.length ? "要用這份研究結論往下做嗎？"
      : report.extract_status === "running" ? "還在擷取證言，要先往下嗎？"
      : waiting ? "訪談資料還沒擷取完，要先往下嗎？"
      : "訪談資料裡沒有找到證言，要先往下嗎？";
    const choose = (option: string) => decide.mutate({ checkpointId: gate.id, optionIds: [option] }, { onSuccess: view.close });
    return (
      <DecisionCard kind="decide" title={title}
        primary={{ label: "採納結論", onClick: () => choose("adopt"), blockedReason: verified ? undefined : "還沒有已核可的證言，不能採納" }}
        secondary={{ label: "略過", onClick: () => choose("skip") }}
        busy={decide.isPending} error={decide.isError ? writeError(decide.error) : undefined}
      >
        {verified > 0 && waiting > 0 && <p>還有 {waiting} 份資料沒擷取，現在採納不會包含它們。</p>}
        <p>略過的話，概念書會標明尚未用真人驗證。</p>
      </DecisionCard>
    );
  };

  return (
    <DiscoveryShell title="真人證據" checkpointKind="evidence" artifacts={["evidence_report"]}
      card={(p) => {
        const gate = pendingOf(p, "evidence");
        return gate && !view.open ? card(gate) : null;
      }}
    >
      {(p) => {
        const gate = pendingOf(p, "evidence");
        return (
          <>
            <p>這裡放你已經做過的訪談資料，不是請真人來測原型。</p>
            {evidence.isPending && <Skeleton />}
            {evidence.isError && !unread && <Notice tone="warn" title="讀不到真人資料" live="alert" actions={<Button small onClick={() => void evidence.refetch()}>再試一次</Button>} />}
            {report?.extract_status === "running" && <Notice tone="info" title="AI 正在擷取證言" live="status" />}
            {report?.extract_status === "error" && (
              <Notice tone="bad" title={waiting ? `有 ${waiting} 份資料沒有擷取完` : "擷取失敗"} live="alert" actions={!closed && <Button small busy={extract.isPending} onClick={start}>再試一次</Button>}>
                <p>{extract.isError ? "沒有開始擷取，請再試一次。" : report.extract_error}</p>
                {report.testimonies.length > 0 && <p>其他資料的證言都還在。</p>}
              </Notice>
            )}
            {unread && (
              <Notice tone="warn" title={evidence.isError ? "資料已存好，還沒擷取證言，現在也讀不到最新內容" : `有 ${waiting} 份資料已存好，還沒擷取證言`} live="status" actions={<Button small busy={extract.isPending} onClick={start}>開始擷取</Button>}>
                <p>不用再上傳或填寫一次。</p>
                {extract.isError && <p>沒有開始擷取，請再試一次。</p>}
              </Notice>
            )}
            {evidence.isError ? null : evidence.isSuccess && (!report || report.empty)
              ? <EmptyState title="還沒有真人資料">你可以上傳逐字稿，或略過；概念書會標明尚未用真人驗證。</EmptyState>
              : report && <EntryCard title="需求驗證結果" summary={summary(report)} conclusion={conclusion(report)} onOpen={view.show} />}
            {!closed && (
              <div className={s.actions}>
                <Button onClick={() => setDialog("upload")}>上傳逐字稿</Button>
                <Button onClick={() => setDialog("interview")}>記錄一場訪談</Button>
              </div>
            )}
            <Files pid={p.id} files={report?.files ?? []} />
            {dialog === "upload" && <UploadDialog pid={p.id} onClose={() => setDialog(null)} onSaved={saved} />}
            {dialog === "interview" && <InterviewDialog pid={p.id} onClose={() => setDialog(null)} onSaved={saved} />}
            {view.open && report && (
              <ReportDialog title="需求驗證結果" sub={summary(report)} onClose={view.close} aside={gate ? card(gate) : decidedOf(p, "evidence") && <p>當時的決定：{decisionText(decidedOf(p, "evidence")!)}</p>}>
                <Findings pid={p.id} report={report} />
              </ReportDialog>
            )}
          </>
        );
      }}
    </DiscoveryShell>
  );
}
