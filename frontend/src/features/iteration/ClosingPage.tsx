/** P19 結案 PRD 與上線成效。成效由人填，內測結果不當成上線數字。 */
import { useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router";
import { ProjectShell } from "../../app/ProjectShell";
import { ApiFailure, api, post, put } from "../../shared/api/client";
import type { Schemas } from "../../shared/api/types";
import { Button, ConfirmDialog, EmptyState, LinkButton, Notice, Skeleton, Tag, TextArea, TextField, useClosed } from "../../shared/ui";
import { useDoc, useRefresh } from "./common";
import { failureText } from "./ProposalsPage";
import s from "./iteration.module.css";

type Prd = Schemas["ClosingPrd"];
type Outcome = Schemas["ClosingOutcome"];
const SOURCE = { ai_test: ["ai", "AI 觀察"], human_evidence: ["human", "真人"], ai_inference: ["ai", "AI 推測"] } as const;
const FIELDS = [["metric", "指標"], ["period", "觀察期間"], ["before", "上線前"], ["after", "上線後"], ["notes", "備註"]] as const;
const EMPTY: Outcome = { metric: "", period: "", before: "", after: "", notes: "", released_on: null };

export function toMarkdown(prd: Prd): string {
  const outcome = prd.outcome;
  return [
    `# ${prd.title}`,
    ...(prd.sections ?? []).map((x) => `## ${x.title}\n\n${x.body}`),
    "## 需求清單",
    ...(prd.requirements ?? []).map((r) => [`### ${r.text}（${SOURCE[r.source][1]}）`, ...(r.acceptance ?? []).map((a) => `- ${a}`)].join("\n")),
    "## 上線後成效",
    FIELDS.map(([key, label]) => `- ${label}：${outcome?.[key] || "還沒填"}`).join("\n"),
  ].join("\n\n") + "\n";
}

// 後端的結案 PRD 目前是固定範例；真的做好後拿掉這個旗標、提示與兩句停用原因
const SAMPLE_ONLY: string | boolean = true;
const REOPEN_UNAVAILABLE = "這個專案是匯入的，沒有當時的流程紀錄，不能重新打開。你仍然可以查看和下載內容。";

function download(prd: Prd) {
  const url = URL.createObjectURL(new Blob([toMarkdown(prd)], { type: "text/markdown" }));
  const a = Object.assign(document.createElement("a"), { href: url, download: `${prd.title}.md` });
  a.click();
  URL.revokeObjectURL(url);
}

/** 依後端回的 phase 決定；沒有改版可看時回最近一輪報告。 */
async function afterReopen(pid: string, phase: Schemas["NextResult"]["phase"], target: number | null | undefined) {
  const base = `/projects/${pid}`;
  if (phase === "iteration") {
    const done = (await api<Schemas["Revision"][]>(`${base}/iteration/revisions`)).filter((r) => r.status === "completed" && r.to_version != null);
    const revision = done.find((r) => r.to_version === target) ?? done.at(-1);
    if (revision) return `${base}/iteration/revisions/${revision.to_version}`;
  }
  const run = (await api<Schemas["Run"][]>(`${base}/testing/runs`)).filter((r) => r.status === "completed" || r.status === "stopped").at(-1);
  return run ? `${base}/testing/runs/${run.id}/report` : base;
}

export function ClosingPage() {
  const { pid = "" } = useParams();
  const navigate = useNavigate();
  const refresh = useRefresh(pid);
  const closed = useClosed(pid);
  const query = useDoc<Prd>(pid, ["closing-prd"], "/iteration/closing-prd");
  const prd = query.data;
  const [reopening, setReopening] = useState(false);
  const [reason, setReason] = useState("");
  const retry = useMutation({ mutationFn: () => post(`/projects/${pid}/iteration/next`, { action: "finish" }), onSettled: () => void refresh() });
  const reopen = useMutation({
    mutationFn: () => post<Schemas["NextResult"]>(`/projects/${pid}/iteration/reopen`, { reason: reason.trim() }),
    onSuccess: (result) => void refresh().then(async () => navigate(await afterReopen(pid, result.phase, prd!.target_version))),
    // 連按兩次會回 project_not_closed：重新讀取即可
    onError: () => { setReopening(false); void refresh(); },
  });
  const reopenCode = reopen.error instanceof ApiFailure ? reopen.error.code : undefined;

  const aside = prd?.status === "ready" ? (
    <>
      <OutcomeForm key={prd.version} pid={pid} prd={prd} />
      <Button blockedReason={SAMPLE_ONLY ? "範例不能匯出" : null} onClick={() => download(prd)}>匯出 Markdown</Button>
      {closed && reopenCode !== "reopen_unavailable" && <Button onClick={() => setReopening(true)}>重新打開專案</Button>}
      {reopenCode === "reopen_unavailable"
        ? <Notice tone="warn" title={REOPEN_UNAVAILABLE} live="alert" />
        : reopen.error && reopenCode !== "project_not_closed" && <Notice tone="bad" title={failureText(reopen.error)!} live="alert" />}
    </>
  ) : null;

  return (
    <ProjectShell title="結案 PRD 與上線成效" aside={aside}>
      {query.isPending && <Skeleton />}
      {query.isError && <Notice tone="warn" title="讀不到結案 PRD" live="alert" actions={<Button small onClick={() => void query.refetch()}>再試一次</Button>} />}
      {prd?.job?.status === "running" && <><p role="status">正在產生結案 PRD</p><Skeleton lines={8} /></>}
      {prd?.job?.status === "failed" && (
        <Notice tone="bad" title="結案 PRD 沒有產生完成，專案還沒結案" live="alert" actions={<Button small busy={retry.isPending} onClick={() => retry.mutate()}>再試一次</Button>}>
          <p>{prd.job.error?.message}</p>
        </Notice>
      )}
      {prd?.status === "none" && prd.job?.status !== "running" && prd.job?.status !== "failed" && (
        <EmptyState title="還沒有結案 PRD" action={<LinkButton to={`/projects/${pid}/iteration/revising`}>回改版</LinkButton>} />
      )}
      {prd?.status === "ready" && (
        <>
          {SAMPLE_ONLY && <Notice tone="warn" title="這是固定範例，不是你的專案內容"><p>結案 PRD 還沒做好，請先不要拿去用。</p></Notice>}
          {prd.stale && <Notice tone="warn" title="依舊版產生">{prd.stale_reasons?.map((r) => <p key={r.code}>{r.message}</p>)}</Notice>}
          <h2>{prd.title}</h2>
          {prd.sections?.map((x) => <section key={x.title}><h3>{x.title}</h3><p>{x.body}</p></section>)}
          <h2>需求清單</h2>
          {prd.requirements?.map((r) => (
            <article key={r.id} className={s.card}>
              <div className={s.row}><Tag tone={SOURCE[r.source][0]}>{SOURCE[r.source][1]}</Tag></div>
              <h3>{r.text}</h3>
              <ul>{r.acceptance?.map((a) => <li key={a}>{a}</li>)}</ul>
              <p className={s.meta}>
                {r.version != null && `版本 v${r.version}`}
                {r.run_id && <>　<Link to={`/projects/${pid}/testing/runs/${r.run_id}/report`}>看依據的內測</Link></>}
              </p>
            </article>
          ))}
        </>
      )}
      {reopening && (
        <ConfirmDialog title="重新打開專案？" confirm="重新打開" cancel="先不要" busy={reopen.isPending} onClose={() => setReopening(false)} onConfirm={() => reopen.mutate()}>
          <p>這份 PRD 會保留並標成「依舊版產生」，已填的上線成效帶到下一版。</p>
          <TextArea label="原因（選填）" value={reason} onChange={(e) => setReason(e.target.value)} />
        </ConfirmDialog>
      )}
    </ProjectShell>
  );
}

function OutcomeForm({ pid, prd }: { pid: string; prd: Prd }) {
  const refresh = useRefresh(pid);
  const [value, setValue] = useState<Outcome>(prd.outcome ?? EMPTY);
  const save = useMutation({
    mutationFn: () => put<Prd>(`/projects/${pid}/iteration/closing-prd`, { base_version: prd.version, outcome: value }),
    onSuccess: () => void refresh(),
  });
  const conflict = save.error instanceof ApiFailure && save.error.code === "version_conflict";
  return (
    <section className={s.card} aria-labelledby="outcome-title">
      <h2 id="outcome-title">上線後成效</h2>
      <p className={s.meta}>由人填寫；內測結果不當成上線數字。</p>
      {FIELDS.map(([key, label]) => (
        <TextField key={key} label={label} placeholder="還沒填" value={value[key] ?? ""} onChange={(e) => { save.reset(); setValue({ ...value, [key]: e.target.value }); }} />
      ))}
      <Button variant="primary" busy={save.isPending} blockedReason={SAMPLE_ONLY ? "範例不能儲存" : null} onClick={() => save.mutate()}>{save.isPending ? "儲存中" : "儲存"}</Button>
      {save.isSuccess && <p role="status">已儲存</p>}
      {save.error && (
        <Notice tone="bad" title={failureText(save.error)!} live="alert" level={3}
          actions={conflict && <Button small onClick={() => void refresh().then(() => save.reset())}>載入最新內容</Button>}>
          {conflict && <p>載入後，目前輸入的內容會被取代。</p>}
        </Notice>
      )}
    </section>
  );
}
