/** P16 改版方案比較（mvp-screens.md §1.5）。 */
import { useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router";
import { ProjectShell } from "../../app/ProjectShell";
import { ApiFailure, post } from "../../shared/api/client";
import type { Schemas } from "../../shared/api/types";
import { Button, Choice, ConfirmDecision, DecisionCard, Dialog, EmptyState, LinkButton, Notice, Select, Skeleton, StaleBanner, Tag, knownReason, ClosedNotice, useClosed } from "../../shared/ui";
import { environmentNote, numberIssues } from "../testing/logic/report";
import { uploadMessage } from "../testing/upload/errors";
import { toBase64 } from "../testing/upload/UploadPage";
import { FinishDialog, NOTE_LABEL, ProjectPaused, finishBody, useDoc, useRefresh } from "./common";
import { RunActiveLink } from "../testing/RunActiveLink";
import s from "./iteration.module.css";

type Set_ = Schemas["ProposalSet"];
export const failureText = (error: unknown) => {
  if (!error) return undefined;
  if (!(error instanceof ApiFailure)) return "沒有收到結果，請先重新讀取";
  if (error.code === "project_closed") return "專案已結案，重新打開後才能修改";
  return knownReason(error.code) ?? error.message;
};

export function ProposalsPage() {
  const { pid = "" } = useParams();
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const refresh = useRefresh(pid);
  const closed = useClosed(pid);
  const [finishing, setFinishing] = useState(false);
  const [old, setOld] = useState<number>();
  const latest = useDoc<Set_>(pid, ["proposals"], "/iteration/proposals");
  const older = useDoc<Set_>(pid, ["proposals", old ?? 0], `/iteration/proposals?version=${old}`, old !== undefined);
  const set = old === undefined ? latest.data : older.data;
  const runs = useDoc<Schemas["Run"][]>(pid, ["runs"], "/testing/runs").data;
  const lastRun = runs?.filter((r) => r.status === "completed" || r.status === "stopped").at(-1);
  const wanted = params.get("run_id");
  const runId = wanted ?? set?.run_id ?? lastRun?.id;
  const report = useDoc<Schemas["Report"]>(pid, ["report", set?.run_id ?? ""], `/testing/runs/${set?.run_id}/report`, Boolean(set?.run_id)).data;

  const [chosen, setChosen] = useState<string>();
  const [note, setNote] = useState("");
  const [base, setBase] = useState<number>();
  const [asking, setAsking] = useState(false);
  const [uploading, setUploading] = useState(false);

  const generate = useMutation({
    mutationFn: () => post<Set_>(`/projects/${pid}/iteration/proposals`, { run_id: runId, ...(base && { base_version: base }), ...(note.trim() && { note: note.trim() }) }),
    onSuccess: () => { setOld(undefined); setChosen(undefined); setNote(""); void navigate(`/projects/${pid}/iteration/proposals`, { replace: true }); },
    onSettled: () => void refresh(),
  });
  const select = useMutation({
    mutationFn: (id: string) => post<Schemas["Revision"]>(`/projects/${pid}/iteration/proposals/${id}/select`, { ...(base && { base_version: base }), ...(note.trim() && { note: note.trim() }) }),
    onSuccess: () => void refresh().then(() => navigate(`/projects/${pid}/iteration/revising`)),
    onError: () => { setAsking(false); void refresh(); },
  });
  const finish = useMutation({
    mutationFn: (note: string) => post<Schemas["NextResult"]>(`/projects/${pid}/iteration/next`, finishBody(note)),
    onSuccess: (_, note) => void refresh().then(() => navigate(`/projects/${pid}/iteration/closing-prd`, { state: { note } })),
  });

  const job = set?.job?.status;
  const running = job === "running";
  // 網址指定了另一輪的報告：舊方案仍可看，但主要動作是為這一輪產生。
  const needsGenerate = set && (set.status === "none" || Boolean(wanted && wanted !== set.run_id));
  const picked = set?.proposals?.find((p) => p.id === chosen);
  const baseVersion = base ?? set?.base_version ?? undefined;
  const busy = generate.isPending || select.isPending || finish.isPending;
  const error = failureText(generate.error ?? select.error ?? finish.error);
  const noteField = { label: NOTE_LABEL, value: note, onChange: setNote };

  const aside = !set || running ? null
    : closed ? <ClosedNotice />
    : job === "paused_budget" ? <ProjectPaused pid={pid} />
    : needsGenerate ? (runId
      ? <DecisionCard kind="decide" title="依內測報告產生改版方案" note={noteField} busy={busy} error={error}
          primary={{ label: "產生方案", onClick: () => generate.mutate() }} />
      : null)
    : !set.editable ? <DecisionCard kind="decide" title="這個版本不能由 AI 直接改" busy={busy} error={error}
        primary={{ label: "上傳新版", onClick: () => setUploading(true) }} secondary={{ label: "結案", onClick: () => setFinishing(true) }} />
    : <DecisionCard kind="decide" title="要照哪個方案改？" busy={busy} error={error} errorAction={<RunActiveLink error={select.error} />} note={noteField}
        choice={{ legend: "改版方案", value: chosen ? [chosen] : [], onChange: (v) => setChosen(v[0]),
          options: (set.proposals ?? []).map((p) => ({ value: p.id, label: `方案 ${p.label}`, description: p.title })) }}
        primary={{ label: "照這個方案改", blockedReason: chosen ? undefined : "先選一個方案", onClick: () => setAsking(true) }}
        secondary={{ label: "重新產生方案", onClick: () => generate.mutate() }} />;

  const issues = numberIssues(report?.issues ?? []);
  return (
    <ProjectShell title="改版方案比較" aside={aside}>
      {latest.isPending && <Skeleton />}
      {latest.isError && <Notice tone="warn" title="讀不到方案" live="alert" actions={<Button small onClick={() => void latest.refetch()}>再試一次</Button>} />}
      {set?.stale && (closed
        ? <Notice tone="warn" title="這份結果依舊版產生">{set.stale_reasons?.map((r) => <p key={r.code}>{r.message}</p>)}</Notice>
        : <StaleBanner reasons={(set.stale_reasons ?? []).map((r) => r.message)} rerunLabel="重新產生方案" onRerun={() => generate.mutate()} />)}
      {running && (
        <>
          <p role="status">正在依內測問題整理方案</p>
          <div className={s.cards}><Skeleton lines={6} /><Skeleton lines={6} /></div>
        </>
      )}
      {job === "failed" && (
        <Notice tone="bad" title="方案沒有產生完成" live="alert" actions={!closed && <Button small onClick={() => generate.mutate()}>再試一次</Button>}>
          <p>{set?.job?.error?.message}</p>
        </Notice>
      )}
      {set?.status === "none" && !running && !runId && (
        <EmptyState title="先完成一輪內測，才有依據產生方案" action={<LinkButton to={`/projects/${pid}/testing/personas`} variant="primary">前往內測</LinkButton>} />
      )}
      {set && set.status === "ready" && !running && (
        <>
          {needsGenerate && <Notice tone="info" title="下面是依另一輪報告產生的舊方案" />}
          {!set.editable && <Notice tone="warn" title={set.reason ?? "AI 不能直接改這個版本"}><p>可以依方案自行修改後重新上傳。</p></Notice>}
          <div className={s.row}>
            {(latest.data?.version ?? 0) > 1 && (
              <Select label="看哪一組方案" value={String(old ?? latest.data!.version)}
                onChange={(e) => { const v = Number(e.target.value); setOld(v === latest.data!.version ? undefined : v); setChosen(undefined); }}>
                {Array.from({ length: latest.data!.version }, (_, i) => <option key={i} value={i + 1}>第 {i + 1} 組</option>)}
              </Select>
            )}
            {(set.selectable_base_versions?.length ?? 0) > 1 && (
              <Select label="從哪一版改起" value={String(baseVersion ?? "")} onChange={(e) => setBase(Number(e.target.value))}>
                {set.selectable_base_versions!.map((v) => <option key={v} value={v}>v{v}</option>)}
              </Select>
            )}
          </div>
          <div className={s.cards}>
            {set.proposals?.map((p) => (
              <article key={p.id} className={s.card} data-selected={chosen === p.id} aria-labelledby={`title-${p.id}`}>
                <h2 id={`title-${p.id}`}>方案 {p.label}：{p.title}</h2>
                <p>{p.summary}</p>
                <p>取捨：{p.tradeoff}</p>
                <h3>要改的地方</h3>
                <ul>
                  {p.changes.map((c) => (
                    <li key={c.text}>
                      {c.text}
                      <span className={s.meta}>
                        {(c.issue_ids ?? []).map((id) => {
                          const issue = issues.find((i) => i.id === id);
                          return issue && <span key={id}>　<Link to={`/projects/${pid}/testing/runs/${set.run_id}/report`}>問題 {issue.number}：{issue.title}</Link>{environmentNote(issue) && "（可能是測試環境造成）"}</span>;
                        })}
                      </span>
                    </li>
                  ))}
                </ul>
                {[...new Set(p.changes.flatMap((c) => c.issue_ids ?? []).map((id) => environmentNote(issues.find((i) => i.id === id) ?? {})))]
                  .map((note) => note && <p key={note} className={s.meta}>{note}</p>)}
                {!!p.unverified?.length && <><h3><Tag tone="warn">還沒驗證</Tag></h3><ul>{p.unverified.map((u) => <li key={u}>{u}</li>)}</ul></>}
                {set.editable && !closed && <Button small aria-pressed={chosen === p.id} onClick={() => setChosen(p.id)}>{chosen === p.id ? "已選" : "選這個"}<span className="sr-only">（方案 {p.label}）</span></Button>}
              </article>
            ))}
          </div>
        </>
      )}
      {asking && picked && (
        <ConfirmDecision title={`照方案 ${picked.label} 開始修改？`} confirm="開始修改" busy={select.isPending}
          basis={picked.changes.map((c) => c.text)} unverified={picked.unverified ?? []}
          next={`AI 從 v${baseVersion ?? "—"} 改起，改完可以比較前後畫面，原版本保留。`}
          onConfirm={() => select.mutate(picked.id)} onClose={() => setAsking(false)} />
      )}
      {finishing && (
        <FinishDialog busy={finish.isPending} error={failureText(finish.error)}
          basis={(set?.proposals ?? []).map((x) => `方案 ${x.label}：${x.title}（沒有套用）`)}
          unverified={(set?.proposals ?? []).flatMap((x) => x.unverified ?? [])}
          onConfirm={(text) => finish.mutate(text)} onClose={() => { finish.reset(); setFinishing(false); }} />
      )}
      {uploading && <UploadDialog pid={pid} onClose={() => setUploading(false)} />}
    </ProjectShell>
  );
}

function UploadDialog({ pid, onClose }: { pid: string; onClose(): void }) {
  const navigate = useNavigate();
  const refresh = useRefresh(pid);
  const [file, setFile] = useState<File>();
  const [ok, setOk] = useState<string>();
  const upload = useMutation({
    mutationFn: async (f: File) => post<Schemas["UploadedVersion"]>(`/projects/${pid}/uploads`, { external_ok: true, file: { name: f.name, data: await toBase64(f) } }),
    onSuccess: () => void refresh().then(() => navigate(`/projects/${pid}/testing/personas`)),
  });
  const blocked = ok === "no" ? "這一版沒有接地端模型，含機敏資料的介面還不能測" : !file ? "還缺：產品介面" : !ok ? "還缺：資料能否外送" : undefined;
  return (
    <Dialog title="上傳新版" size="sm" busy={upload.isPending} dirty={Boolean(file)} onClose={onClose}
      footer={<><Button busy={upload.isPending} onClick={onClose}>取消</Button><Button variant="primary" busy={upload.isPending} blockedReason={blocked} onClick={() => file && upload.mutate(file)}>{upload.isPending ? "上傳中" : "上傳"}</Button></>}>
      <p>上傳後用同一批人設再測一輪，舊版本保留。</p>
      <div>
        <input id="version-input" className={`sr-only ${s.file}`} type="file" accept=".html,.zip" onChange={(e) => { upload.reset(); setFile(e.target.files?.[0]); }} />
        <label className={s.pick} htmlFor="version-input">選擇檔案</label>
        <p role="status">{file ? `已選：${file.name}` : "尚未選擇檔案（.html 或 .zip）"}</p>
      </div>
      <Choice legend="這份資料能不能送到雲端 AI" value={ok ? [ok] : []} onChange={(v) => setOk(v[0])}
        options={[{ value: "yes", label: "可以送到雲端 AI" }, { value: "no", label: "含機敏資料，或不確定" }]} />
      {upload.error && <Notice tone="bad" title={upload.error instanceof ApiFailure ? uploadMessage(upload.error) : failureText(upload.error)!} live="alert" level={3} />}
      <RunActiveLink error={upload.error} />
    </Dialog>
  );
}
