/** P18 改版完成。路由的 :v 是改出來的版號。 */
import { useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { Link, Navigate, useNavigate, useParams } from "react-router";
import { ProjectShell } from "../../app/ProjectShell";
import { post } from "../../shared/api/client";
import { useFlow, useProject } from "../../shared/api/queries";
import type { Schemas } from "../../shared/api/types";
import { Button, DecisionCard, Notice, LinkButton, ReopenDialog, Select, Skeleton, TextArea, type ReopenPreview, ClosedNotice, useClosed } from "../../shared/ui";
import { LostFixes, lostFixUnverified } from "../../shared/ui/LostFixes";
import { FileBar, PrototypeFrame, VersionSelect } from "../../shared/ui/Prototype";
import { FinishDialog, finishBody, gatePath, useDoc, useRefresh, type Revision } from "./common";
import { failureText } from "./ProposalsPage";
import { DEVICE } from "../testing/logic/labels";
import { PrototypeLink } from "../testing/PrototypeLink";
import { RunActiveLink } from "../testing/RunActiveLink";
import s from "./iteration.module.css";

type Next = "retest" | "revise" | "back" | "finish";
type Revise = "note" | "other" | "base";
type Back = Schemas["BackTarget"];
const keyOf = (t: Back) => `${t.step}:${t.checkpoint_id ?? ""}`;

export function DonePage() {
  const { pid = "", v = "" } = useParams();
  const version = Number(v);
  const revisions = useDoc<Revision[]>(pid, ["revisions"], "/iteration/revisions");
  if (revisions.isPending) return <ProjectShell title="改版完成"><Skeleton /></ProjectShell>;
  if (revisions.isError) {
    return <ProjectShell title="改版完成"><Notice tone="warn" title="讀不到改版結果" live="alert" actions={<Button small onClick={() => void revisions.refetch()}>再試一次</Button>} /></ProjectShell>;
  }
  const done = revisions.data.filter((r) => r.status === "completed" && r.to_version != null);
  const revision = done.find((r) => r.to_version === version);
  if (!revision) return <Navigate to={`/projects/${pid}/iteration/revising`} replace />;
  return <Done key={version} pid={pid} revision={revision} versions={done.map((r) => r.to_version!)} />;
}

function Done({ pid, revision, versions }: { pid: string; revision: Revision; versions: number[] }) {
  const version = revision.to_version!;
  const navigate = useNavigate();
  const refresh = useRefresh(pid);
  const base = `/projects/${pid}`;
  const closed = useClosed(pid);
  const flow = useFlow(pid).data;
  const ours = useProject(pid).data?.mode === "0to1"; // 我們產生的原型才能下載檔案；上傳的網站、還沒讀到專案時都不給
  const all = useDoc<Schemas["Version"][]>(pid, ["versions"], "/versions").data;
  const file = all?.find((x) => x.version === version);
  const proposals = useDoc<Schemas["ProposalSet"]>(pid, ["proposals"], "/iteration/proposals").data;
  const personas = useDoc<Schemas["PersonaSet"]>(pid, ["personas"], "/testing/personas").data;
  const plan = useDoc<Schemas["TestPlan"]>(pid, ["plan"], "/testing/plan").data;
  const runs = useDoc<Schemas["Run"][]>(pid, ["runs"], "/testing/runs");
  const device = runs.data?.at(-1)?.device ?? "desktop";
  // 在原型頁直接寫說明的改版：沒有方案，changes 永遠是空的
  const direct = revision.source === "direct";
  const prototype = `${base}/discovery/prototype`;
  const untested = runs.data?.length === 0; // 還沒跑過內測：沒有上一輪可重跑，也沒有報告可依

  const [next, setNext] = useState<Next>("retest");
  const [how, setHow] = useState<Revise>("note");
  const [note, setNote] = useState("");
  const [from, setFrom] = useState<number>();
  const [target, setTarget] = useState<string>();
  const [redoing, setRedoing] = useState<Back>();
  const [finishing, setFinishing] = useState(false);
  const [sending, setSending] = useState(false); // 送出回前一步後不再查影響

  const targets = flow?.back_targets ?? [];
  const chosen = targets.find((t) => keyOf(t) === target);
  const other = proposals?.proposals?.find((p) => p.id !== revision.proposal_id);
  const bases = proposals?.selectable_base_versions ?? [];
  const oldInputs = personas?.stale || plan?.stale;
  const impact = useDoc<Schemas["Impact"]>(pid, ["impact", redoing ? keyOf(redoing) : ""],
    `/impact?step=${redoing?.step}${redoing?.checkpoint_id ? `&checkpoint_id=${redoing.checkpoint_id}` : ""}`, Boolean(redoing) && !sending);

  const send = useMutation({
    mutationFn: (body: object) => post<Schemas["NextResult"]>(`${base}/iteration/next`, body),
    onError: () => void refresh(),
  });
  const select = useMutation({
    mutationFn: () => post<Schemas["Revision"]>(`${base}/iteration/proposals/${other!.id}/select`, {}),
    onSuccess: () => void refresh().then(() => navigate(`${base}/iteration/revising`)),
  });
  const go = (body: object, to: (result: Schemas["NextResult"]) => string) =>
    send.mutate(body, { onSuccess: (result) => void refresh().then(() => navigate(to(result))) });
  const revise = () => go(
    { action: "revise", run_id: proposals?.run_id, ...(how === "base" && { base_version: from ?? bases[0] }), ...(note.trim() && { note: note.trim() }) },
    () => `${base}/iteration/proposals`);

  const confirm = () => {
    if (next === "retest" && untested) return void navigate(`${base}/testing/personas`);
    if (next === "revise" && untested && direct) return void navigate(prototype);
    if (next === "retest") return go({ action: "retest", budget_usd: flow!.default_run_budget_usd, target_version: version, device }, (r) => `${base}/testing/runs/${r.run!.id}`);
    if (next === "finish") return setFinishing(true);
    if (next === "back") return setRedoing(chosen);
    if (how === "other") return select.mutate();
    revise();
  };
  const blocked = !flow ? "讀取中"
    : next === "retest" && !runs.data ? (runs.isError ? "讀不到上一輪的裝置" : "讀取中")
    : next === "retest" && oldInputs && !untested ? "人設或計畫是舊版的，先到受測人設頁更新"
    : next === "back" && !chosen ? "先選要回到哪一步"
    : next === "revise" && untested && direct ? undefined
    : next === "revise" && how === "other" && !other ? "沒有另一個方案"
    : next === "revise" && how !== "other" && !proposals?.run_id ? "讀不到依據的內測報告"
    : next === "revise" && how === "note" && !note.trim() ? "先寫下意見"
    : undefined;

  const aside = closed ? <ClosedNotice /> : (
    <DecisionCard kind="decide" title="接下來要做什麼？" busy={send.isPending || select.isPending} error={failureText(send.error ?? select.error)} errorAction={<RunActiveLink error={send.error ?? select.error} />}
      soon={[{ label: "交給真人測試" }]}
      choice={{ legend: "下一步", value: [next], onChange: (x) => setNext(x[0] as Next), options: [
        { value: "retest", label: untested ? "開始內測" : "再測一輪", description: untested ? "還沒跑過內測，先到受測人設頁確認" : runs.data ? `用同一批人設、任務與裝置（${DEVICE[device]}）測 v${version}` : `用同一批人設與任務測 v${version}` },
        { value: "revise", label: "再改一次", ...(untested && direct && { description: "回原型頁寫下要改什麼" }) },
        { value: "back", label: "回到前面的步驟" },
        { value: "finish", label: "結案", description: "產生結案 PRD。之後仍可重新打開" },
      ] }}
      primary={{ label: "確認", blockedReason: blocked, onClick: confirm }}>
      {next === "retest" && runs.isError && <p><Button small onClick={() => void runs.refetch()}>重新讀取上一輪</Button></p>}
      {next === "retest" && <p><Link to={`${base}/testing/personas`}>先調整人設或計畫</Link></p>}
      {next === "revise" && !(untested && direct) && (
        <>
          <Select label="怎麼改" value={how} onChange={(e) => setHow(e.target.value as Revise)}>
            <option value="note">加註意見再改</option>
            <option value="other">換另一案</option>
            {bases.length > 0 && <option value="base">從舊版改起</option>}
          </Select>
          {how === "base" && (
            <Select label="從哪一版改起" value={String(from ?? bases[0])} onChange={(e) => setFrom(Number(e.target.value))}>
              {bases.map((b) => <option key={b} value={b}>v{b}</option>)}
            </Select>
          )}
          {how === "note" && <TextArea label="意見" value={note} onChange={(e) => setNote(e.target.value)} />}
        </>
      )}
      {next === "back" && (targets.length
        ? <Select label="回到哪一步" value={target ?? ""} onChange={(e) => setTarget(e.target.value || undefined)}>
            <option value="">請選擇</option>
            {targets.map((t) => <option key={keyOf(t)} value={keyOf(t)}>{t.label}</option>)}
          </Select>
        : <p>目前沒有可回去的步驟。</p>)}
    </DecisionCard>
  );

  const preview: ReopenPreview | "loading" | "error" = impact.isError ? "error" : !impact.data ? "loading" : {
    stale: (impact.data.will_stale ?? []).map((i) => ({ kind: i.item, version: i.version })),
    rerun: (impact.data.reruns ?? []).map((label) => ({ label })),
    estimatedUsd: impact.data.estimated_cost_usd ?? undefined,
    blockedReason: impact.data.blocked?.message,
  };
  const afterBack = async (step: Back["step"], checkpoint?: string | null) =>
    step === "proposals" ? `${base}/iteration/proposals`
    : step === "checkpoint" ? gatePath(pid, checkpoint)
    : `${base}/testing/personas`;

  const missing = revision.comparisons?.filter((c) => !c.before_url || !c.after_url).length ?? 0;
  // not_done 只收 AI 回報做不到的項目；沒回報不等於改好了，所以任何情況都不寫「改了」。
  const notDone = revision.not_done ?? [];
  const count = revision.changes?.length ?? 0;
  const lost = revision.lost_fixes ?? [];
  const noneDone = !direct && notDone.length > 0 && count === 0;
  const changesTitle = notDone.length ? `其餘 ${count} 項` : `這次要求改的 ${count} 項`;
  const title = noneDone ? `要求改的項目都沒做到：v${version}` : notDone.length ? `改版完成，部分沒做到：v${version}`
    : lost.length ? `改版完成，先前的修正沒有保留：v${version}` : `改版完成：v${version}`;
  const issuesPath = proposals?.run_id ? `${base}/testing/runs/${proposals.run_id}/report` : undefined;

  return (
    <ProjectShell title={title} actions={<PrototypeLink pid={pid} />} aside={aside}>
      <LostFixes version={version} lost={lost} notDone={notDone}
        advice={closed || !all ? undefined : file?.preview_url ? "先在預覽試一次，或再測一輪；問題還在，就再改一次。" : "可以再測一輪；問題還在，就再改一次。"}
        actions={!closed && (direct && !proposals?.run_id
          ? <LinkButton small to={prototype}>回原型頁再寫一次</LinkButton>
          : <Button small onClick={() => { setNext("revise"); setHow("note"); }}>加註意見再改</Button>)} />
      {revision.acceptance_verdict === "fail" && <Notice tone="warn" title="自動驗收沒有全部通過" />}
      {versions.length > 1 && <VersionSelect label="看哪一版" versions={versions} value={version} onChange={(x) => void navigate(`${base}/iteration/revisions/${x}`)} />}
      {file?.preview_url
        ? <FileBar key={file.preview_url} name={`改版 v${version}`} url={file.preview_url} downloadUrl={file.download_url ?? undefined} />
        : file?.download_url && <a href={file.download_url} download>下載 HTML</a>}
      {all && !file?.preview_url && (
        <Notice tone="info" title="這一版還不能預覽" level={2}>
          <p>{noneDone ? !closed && "可以直接再測一輪。" : `要求改的項目列在下面${closed ? "" : "，也可以直接再測一輪"}。`}{!file?.download_url && "檔案也還不能下載。"}</p>
        </Notice>
      )}
      {file?.preview_url && !file.download_url && <p>這一版還不能下載。</p>}
      {file?.preview_url && <PrototypeFrame src={file.preview_url} title={`v${version} 預覽`} device={device === "mobile" ? "phone" : "web"} height={420} downloads={ours} />}
      {!!revision.comparisons?.length && (
        <section>
          <h2>前後畫面</h2>
          {revision.comparisons.filter((c) => c.before_url && c.after_url).map((c) => (
            <figure key={c.page} className={s.compare}>
              <figcaption>{c.page}</figcaption>
              <div className={s.shots}>
                <img src={c.before_url!} alt={`${c.page} 修改前`} />
                <img src={c.after_url!} alt={`${c.page} 修改後`} />
              </div>
            </figure>
          ))}
          {missing > 0 && <p>{missing} 頁沒有拍到前後畫面{file?.preview_url ? "，請看預覽確認" : ""}。</p>}
        </section>
      )}
      {!noneDone && (
        <>
          <h2>{direct ? "你要求的修改" : changesTitle}</h2>
          {direct && <p>{revision.note}</p>}
          {all && <p>{!direct && notDone.length > 0 && "AI 沒有回報做不到。"}{file?.preview_url ? "有沒有改好，請看預覽確認" : closed ? "還沒有確認有沒有改好" : "有沒有改好，請再測一輪確認"}</p>}
          {!direct && <ul>
            {revision.changes?.map((c) => (
              <li key={c.text}>{c.text}{issuesPath && !!c.issue_ids?.length && <>　<Link to={issuesPath}>看對應的問題</Link></>}</li>
            ))}
          </ul>}
        </>
      )}
      {!!revision.unverified?.length && (
        <Notice tone="warn" title="還沒驗證"><ul>{revision.unverified.map((u) => <li key={u}>{u}</li>)}</ul></Notice>
      )}
      {redoing && (
        <ReopenDialog step={redoing.label} current="" preview={preview} onRetry={() => void impact.refetch()} onClose={() => { setRedoing(undefined); setSending(false); }}
          onConfirm={async (reason) => {
            const body = redoing.step === "checkpoint"
              ? { action: "back", step: "checkpoint", checkpoint_id: redoing.checkpoint_id, acknowledge_cost: true, reason: reason ?? "" }
              : { action: "back", step: redoing.step };
            setSending(true);
            await send.mutateAsync(body).catch((e: unknown) => { setSending(false); throw e; });
            await refresh();
            void navigate(await afterBack(redoing.step, redoing.checkpoint_id));
          }} />
      )}
      {finishing && (
        <FinishDialog busy={send.isPending} error={failureText(send.error)}
          basis={direct ? [`要求改：${revision.note}`] : (revision.changes ?? []).map((c) => `要求改：${c.text}`)} unverified={[...notDone.map((n) => `沒做到：${n.text}`), ...lost.map(lostFixUnverified), ...(revision.unverified ?? [])]}
          onConfirm={(text) => send.mutate(finishBody(text), { onSuccess: () => void refresh().then(() => navigate(`${base}/iteration/closing-prd`, { state: { note: text } })) })} onClose={() => { send.reset(); setFinishing(false); }} />
      )}
    </ProjectShell>
  );
}
