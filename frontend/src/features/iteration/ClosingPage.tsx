/** P19 結案 PRD 與上線成效。成效由人填，內測結果不當成上線數字。 */
import { useMutation } from "@tanstack/react-query";
import { useRef, useState } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router";
import { ProjectShell } from "../../app/ProjectShell";
import { ApiFailure, api, post, put } from "../../shared/api/client";
import type { Schemas } from "../../shared/api/types";
import { Button, CLOSING_GIVEN_UP, ConfirmDialog, EmptyState, LinkButton, Notice, Select, Skeleton, Tag, TextArea, TextField, useClosed } from "../../shared/ui";
import { useFlow } from "../../shared/api/queries";
import { lostFixUnverified } from "../../shared/ui/LostFixes";
import { FinishDialog, NOTE_HINT, NOTE_LABEL, ProjectPaused, finishBody, useDoc, useRefresh } from "./common";
import { failureText } from "./ProposalsPage";
import s from "./iteration.module.css";

type Prd = Schemas["ClosingPrd"];
type Outcome = Schemas["ClosingOutcome"];
const SOURCE = { ai_test: ["ai", "AI 觀察"], human_evidence: ["human", "真人"], ai_inference: ["ai", "AI 推測"] } as const;
const FIELDS = [["metric", "指標"], ["period", "觀察期間"], ["before", "上線前"], ["after", "上線後"], ["notes", "備註"]] as const;
const EMPTY: Outcome = { metric: "", period: "", before: "", after: "", notes: "", released_on: null };

/** 成效是哪時候填的。帶到新版後，產品版本可能已經不同，要說清楚。 */
function filledText(prd: Prd): string {
  if (!prd.outcome_filled_at) return "";
  const other = prd.outcome_version != null && prd.outcome_version !== prd.target_version;
  return `${day(prd.outcome_filled_at)} 填寫${other ? `，當時是第 ${prd.outcome_version} 版` : ""}`;
}

const day = (iso: string) => new Date(iso).toLocaleDateString("zh-TW");
const at = (iso: string) => `${day(iso)} ${new Date(iso).toLocaleTimeString("zh-TW", { hour: "2-digit", minute: "2-digit", hourCycle: "h23" })}`;
/** 這是第幾份：每結案產生一次算一份，存成效不算。 */
const editionOf = (prd: Prd) => prd.editions?.find((e) => e.version >= prd.version);

export function toMarkdown(prd: Prd): string {
  const outcome = prd.outcome;
  const edition = editionOf(prd);
  const older = edition && edition.number < prd.editions!.length;
  return [
    `# ${prd.title}`,
    ...(edition ? [`第 ${edition.number} 份・${day(edition.generated_at)}${older ? "（不是最新的）" : ""}`] : []),
    ...(prd.stale && !older ? [`> 依舊版產生：${prd.stale_reasons?.map((r) => r.message).join("；")}`] : []),
    ...(prd.sections ?? []).map((x) => `## ${x.title}\n\n${x.body}`),
    "## 需求清單",
    ...(prd.requirements ?? []).map((r) => [`### ${r.text}（${SOURCE[r.source][1]}）`, ...(r.acceptance ?? []).map((a) => `- ${a}`), ...(r.basis ? [`\n依據：${r.basis}`] : [])].join("\n")),
    "## 上線後成效",
    FIELDS.map(([key, label]) => `- ${label}：${outcome?.[key] || "還沒填"}`).join("\n"),
    ...(filledText(prd) ? [filledText(prd)] : []),
  ].join("\n\n") + "\n";
}

const REOPEN_UNAVAILABLE = "這個專案是匯入的，沒有當時的流程紀錄，不能重新打開。你仍然可以查看和下載內容。";

function download(prd: Prd) {
  const url = URL.createObjectURL(new Blob([toMarkdown(prd)], { type: "text/markdown" }));
  const a = Object.assign(document.createElement("a"), { href: url, download: `${prd.title}${editionOf(prd) ? `-第${editionOf(prd)!.number}份` : ""}.md` });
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

/** 做出目前版本的那一次改版；失敗或另一案的不算。最後一次沒改到內容（版本號仍會加一）時，要看它是從哪一版出發的。 */
function madeBy(revisions: Schemas["Revision"][] | undefined, current: number | null | undefined) {
  let version = current;
  for (const r of [...(revisions ?? [])].reverse()) {
    if (r.status === "no_change" && r.error?.code === "not_applied") version = r.base_version;
    else if (r.status === "completed" && r.to_version === version) return r;
  }
  return undefined;
}

export function ClosingPage() {
  const { pid = "" } = useParams();
  const navigate = useNavigate();
  const refresh = useRefresh(pid);
  const closed = useClosed(pid);
  const [old, setOld] = useState<number>();
  const query = useDoc<Prd>(pid, ["closing-prd"], "/iteration/closing-prd");
  const older = useDoc<Prd>(pid, ["closing-prd", old ?? 0], `/iteration/closing-prd?version=${old}`, old !== undefined);
  const latest = query.data;
  const prd = old === undefined ? latest : older.data;
  const job = latest?.job?.status;
  const flow = useFlow(pid).data;
  const revisions = useDoc<Schemas["Revision"][]>(pid, ["revisions"], "/iteration/revisions", !closed).data;
  const lastRevision = revisions?.at(-1);
  const blocked = !flow || flow.actions?.includes("finish") ? null : flow.active_run_id ? "內測還在進行，結束後才能結案" : lastRevision?.status === "running" ? "改版還在進行，完成後才能結案" : "還有步驟沒完成，完成後才能結案";
  const made = madeBy(revisions, flow?.current_version);
  const unverified = made ? [...(made.not_done ?? []).map((n) => `沒做到：${n.text}`), ...(made.lost_fixes ?? []).map(lostFixUnverified), ...(made.unverified ?? [])] : [];
  const editions = [...(latest?.editions ?? [])].reverse();
  const viewing = old === undefined ? undefined : editions.find((e) => e.version === old);
  const [finishing, setFinishing] = useState(false);
  const [reloads, setReloads] = useState(0); // 「載入最新內容」要換掉輸入的值；一般存檔不重建表單，「已儲存」與焦點才會留著
  // 沒產生完成時再試一次，要用同一段意見；重新整理頁面後就要自己再填
  const sent = (useLocation().state as { note?: string } | null)?.note ?? "";
  const [note, setNote] = useState(sent);
  const [reopening, setReopening] = useState(false);
  const [reason, setReason] = useState("");
  const here = useLocation().pathname;
  const retry = useMutation({
    // 換掉換頁帶來的狀態：先前「已放棄這次結案」的提示要拿掉，意見留著
    onMutate: (text: string) => navigate(here, { replace: true, state: { note: text } }),
    mutationFn: (text: string) => post(`/projects/${pid}/iteration/next`, finishBody(text)),
    onSuccess: (_, text) => { setNote(text); setOld(undefined); setFinishing(false); },
    onSettled: () => void refresh(),
  });
  const reopen = useMutation({
    mutationFn: () => post<Schemas["NextResult"]>(`/projects/${pid}/iteration/reopen`, { reason: reason.trim() }),
    onSuccess: (result) => void refresh().then(async () => navigate(await afterReopen(pid, result.phase, latest?.target_version))),
    // 連按兩次會回 project_not_closed：重新讀取即可
    onError: () => { setReopening(false); void refresh(); },
  });
  const givenUp = async (left: Prd) => {
    void navigate(left.status === "ready" ? `/projects/${pid}/iteration/closing-prd` : await afterReopen(pid, "iteration", undefined), { state: CLOSING_GIVEN_UP });
  };
  const picking = useRef<HTMLDivElement>(null);
  const reopenCode = reopen.error instanceof ApiFailure ? reopen.error.code : undefined;

  const reopenButton = (
    <>
      {closed && reopenCode !== "reopen_unavailable" && <Button onClick={() => setReopening(true)}>重新打開專案</Button>}
      {reopenCode === "reopen_unavailable"
        ? <Notice tone="warn" title={REOPEN_UNAVAILABLE} live="alert" />
        : reopen.error && reopenCode !== "project_not_closed" && <Notice tone="bad" title={failureText(reopen.error)!} live="alert" />}
    </>
  );
  const aside = job === "running" ? null : job === "paused_budget" ? (
    <>
      <ProjectPaused pid={pid} onGivenUp={givenUp} />
      {prd?.status === "ready" && <><OutcomeView prd={prd} hint={null} /><Button onClick={() => download(prd)}>匯出 Markdown</Button></>}
    </>
  ) : prd?.status === "ready" ? (
    <>
      {old === undefined ? <OutcomeForm key={`${editionOf(prd)?.number}-${reloads}`} pid={pid} prd={prd} onReload={() => void refresh().then(() => setReloads((n) => n + 1))} /> : <OutcomeView prd={prd} />}
      <Button onClick={() => download(prd)}>匯出 Markdown</Button>
      {!closed && job !== "failed" && <Button blockedReason={blocked} onClick={() => setFinishing(true)}>再結案一次</Button>}
      {closed && reopenCode !== "reopen_unavailable" && <p className={s.meta}>想重新整理這份 PRD？先重新打開專案，再結案一次，結案時可以加註意見。這一份會保留。</p>}
      {reopenButton}
    </>
  ) : null;

  const picker = editions.length > 1 && (
    <div ref={picking}><Select label="看哪一份 PRD" value={String(old ?? editions[0]!.version)} onChange={(e) => { const v = Number(e.target.value); setOld(v === editions[0]!.version ? undefined : v); }}>
      {editions.map((e, i) => <option key={e.number} value={e.version}>第 {e.number} 份・{at(e.generated_at)}{i === 0 && "（最新）"}</option>)}
    </Select></div>
  );
  return (
    <ProjectShell title="結案 PRD 與上線成效" aside={aside}>
      {query.isPending && <Skeleton />}
      {query.isError && <Notice tone="warn" title="讀不到結案 PRD" live="alert" actions={<Button small onClick={() => void query.refetch()}>再試一次</Button>} />}
      {older.isError && <Notice tone="warn" title="讀不到這一份 PRD" live="alert" actions={<Button small onClick={() => void older.refetch()}>再試一次</Button>} />}
      {job === "running" && <><p role="status">正在產生結案 PRD</p><Skeleton lines={8} /></>}
      {job === "paused_budget" && <p>結案 PRD 還沒產生完，專案還沒結案</p>}
      {job === "failed" && (
        <Notice tone="bad" title="結案 PRD 沒有產生完成，專案還沒結案" live="alert" actions={!closed && <Button small busy={retry.isPending} onClick={() => retry.mutate(note)}>再試一次</Button>}>
          <p>{latest?.job?.error?.message}</p>
          {retry.error && !finishing && <p role="alert">{failureText(retry.error)}</p>}
          {!closed && <TextArea label={NOTE_LABEL} hint={NOTE_HINT} maxLength={4000} value={note} onChange={(e) => setNote(e.target.value)} />}
        </Notice>
      )}
      {latest?.status === "none" && (job === undefined || job === "idle") && (
        closed
          ? <Notice tone="info" title="這個專案結案時還沒有產生 PRD" actions={reopenButton}><p>先重新打開專案，再結案一次，就會產生。</p></Notice>
          : <EmptyState title="還沒有結案 PRD" action={<LinkButton to={`/projects/${pid}/iteration/revising`}>回改版</LinkButton>} />
      )}
      {prd?.status === "ready" && job !== "running" && (
        <>
          {picker}
          {viewing && <Notice tone="info" title={`你在看第 ${viewing.number} 份，不是最新的`} actions={<Button small onClick={() => { setOld(undefined); picking.current?.querySelector("select")?.focus(); }}>看最新的一份</Button>} />}
          {prd.stale && !viewing && <Notice tone="warn" title="依舊版產生">{prd.stale_reasons?.map((r) => <p key={r.code}>{r.message}</p>)}</Notice>}
          <h2>{prd.title}</h2>
          {prd.sections?.map((x) => <section key={x.title}><h3>{x.title}</h3><Body text={x.body} /></section>)}
          <h2>需求清單</h2>
          {prd.requirements?.map((r) => (
            <article key={r.id} className={s.card}>
              <div className={s.row}><Tag tone={SOURCE[r.source][0]}>{SOURCE[r.source][1]}</Tag></div>
              <h3>{r.text}</h3>
              <ul>{r.acceptance?.map((a, n) => <li key={n}>{a}</li>)}</ul>
              <p className={s.meta}>
                {r.basis && `依據：${r.basis}`}
                {r.run_id && <>　<Link to={`/projects/${pid}/testing/runs/${r.run_id}/report`}>看內測報告</Link></>}
              </p>
              {r.version != null && <p className={s.meta}>產品版本：第 {r.version} 版</p>}
            </article>
          ))}
        </>
      )}
      {finishing && (
        <FinishDialog busy={retry.isPending} error={failureText(retry.error)}
          basis={[`這次會依產品第 ${flow?.current_version} 版和到目前為止的內測紀錄產生`, "上一份 PRD 會保留"]}
          unverified={unverified.length ? unverified : ["真人使用時是否有內測沒發現的問題"]}
          onConfirm={(text) => retry.mutate(text)} onClose={() => { retry.reset(); setFinishing(false); }} />
      )}
      {reopening && (
        <ConfirmDialog title="重新打開專案？" confirm="重新打開" cancel="先不要" busy={reopen.isPending} onClose={() => setReopening(false)} onConfirm={() => reopen.mutate()}>
          <p>這份 PRD 會保留並標成「依舊版產生」，已填的上線成效帶到下一份。</p>
          <TextArea label="原因（選填）" value={reason} onChange={(e) => setReason(e.target.value)} />
        </ConfirmDialog>
      )}
    </ProjectShell>
  );
}

/** 最後一行「來源：」由後端程式寫，用次要文字。 */
function Body({ text }: { text: string }) {
  const at = text.lastIndexOf("\n來源：");
  return <><p className={s.lines}>{at < 0 ? text : text.slice(0, at)}</p>{at >= 0 && <p className={s.meta}>{text.slice(at + 1)}</p>}</>;
}

/** 舊的一份只能看。 */
function OutcomeView({ prd, hint = "成效只能在最新的一份填寫" }: { prd: Prd; hint?: string | null }) {
  return (
    <section className={s.card} aria-labelledby="outcome-title">
      <h2 id="outcome-title">上線後成效</h2>
      {hint && <p className={s.meta}>{hint}</p>}
      {FIELDS.map(([key, label]) => <p key={key}>{label}：{prd.outcome?.[key] || "還沒填"}</p>)}
      {filledText(prd) && <p className={s.meta}>{filledText(prd)}</p>}
    </section>
  );
}

function OutcomeForm({ pid, prd, onReload }: { pid: string; prd: Prd; onReload(): void }) {
  const refresh = useRefresh(pid);
  const [value, setValue] = useState<Outcome>(prd.outcome ?? EMPTY);
  const save = useMutation({
    mutationFn: () => put<Prd>(`/projects/${pid}/iteration/closing-prd`, { base_version: prd.version, outcome: value }),
    onSuccess: () => refresh(), // 等讀到新的版本號才算存完，接著再存才不會衝突
  });
  const conflict = save.error instanceof ApiFailure && save.error.code === "version_conflict";
  return (
    <section className={s.card} aria-labelledby="outcome-title">
      <h2 id="outcome-title">上線後成效</h2>
      <p className={s.meta}>由人填寫；內測結果不當成上線數字。</p>
      {FIELDS.map(([key, label]) => (
        <TextField key={key} label={label} placeholder="還沒填" value={value[key] ?? ""} onChange={(e) => { save.reset(); setValue({ ...value, [key]: e.target.value }); }} />
      ))}
      {filledText(prd) && <p className={s.meta}>{filledText(prd)}</p>}
      <Button variant="primary" busy={save.isPending} onClick={() => save.mutate()}>{save.isPending ? "儲存中" : "儲存"}</Button>
      {save.isSuccess && <p role="status">已儲存</p>}
      {save.error && (
        <Notice tone="bad" title={failureText(save.error)!} live="alert" level={3}
          actions={conflict && <Button small onClick={onReload}>載入最新內容</Button>}>
          {conflict && <p>載入後，目前輸入的內容會被取代。</p>}
        </Notice>
      )}
    </section>
  );
}
