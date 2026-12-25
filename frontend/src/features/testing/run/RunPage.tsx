/** P14 內測執行中（mvp-screens.md §1.4）。狀態以 GET 為準；收到事件由 ProjectShell 觸發重讀。 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router";
import { ProjectShell } from "../../../app/ProjectShell";
import { NotFoundPage } from "../../../app/StatusPages";
import { ApiFailure, api, post } from "../../../shared/api/client";
import { projectKey } from "../../../shared/api/queries";
import type { Schemas } from "../../../shared/api/types";
import { BudgetPausedCard, Button, LinkButton, Notice, ProgressCard, Skeleton, reasonText, type ProgressStep, ClosedNotice, useClosed } from "../../../shared/ui";
import { usd } from "../../../shared/time";
import { DEVICE, STAGE } from "../logic/labels";

type Run = Schemas["Run"];
type PersonaStatus = Run["progress"]["personas"][number]["status"];

const STEP: Record<PersonaStatus, ProgressStep["state"]> = {
  pending: "waiting", running: "running", finished: "done", interrupted: "stopped", not_run: "stopped",
};
const TITLE: Record<Run["status"], string> = {
  pending: "準備中", running: "內測執行中", stopping: "停止中", paused_budget: "已暫停", stopped: "已停止", completed: "內測完成", failed: "內測失敗",
};
const active = (run: Run) => run.status === "pending" || run.status === "running" || run.status === "stopping";
const analyzing = (run: Run) => run.analysis.status === "running";
const REREAD_MS = 5000;

export function RunPage() {
  const { pid = "", rid = "" } = useParams();
  const navigate = useNavigate();
  const client = useQueryClient();
  const base = `/projects/${pid}/testing/runs/${rid}`;
  const key = [...projectKey(pid), "run", rid];
  const query = useQuery({ queryKey: key, queryFn: () => api<Run>(base) });
  const run = query.data;
  const keep = (next: Run) => client.setQueryData(key, next);

  const stop = useMutation({ mutationFn: () => post<Run>(`${base}/stop`), onSuccess: keep });
  const analyze = useMutation({ mutationFn: (budget_usd?: number) => post<Run>(`${base}/analysis`, budget_usd ? { budget_usd } : undefined), onSuccess: keep });
  const resume = useMutation({ mutationFn: (budget_usd: number) => post<Run>(`${base}/resume`, { budget_usd }), onSuccess: keep });
  const [stayed, setStayed] = useState(false);
  const closed = useClosed(pid);

  // 事件不是唯一的依據：後端重啟後連線可能看起來正常卻收不到任何東西，還在跑的時候定時重讀整個專案。
  const busy = Boolean(run && (active(run) || analyzing(run)));
  useEffect(() => {
    if (!busy) return;
    const timer = setInterval(() => void client.invalidateQueries({ queryKey: projectKey(pid) }), REREAD_MS);
    return () => clearInterval(timer);
  }, [busy, client, pid]);

  // 只有「停在這頁看著它跑完」才自動前往報告；之後再開這頁不跳走。
  const watched = useRef(false);
  const ready = run?.status === "completed" && run.analysis.status === "completed";
  useEffect(() => {
    if (!run) return;
    if (active(run) || analyzing(run)) watched.current = true;
    else if (ready && watched.current) void navigate(`${base}/report`);
  }, [run, ready, navigate, base]);

  if (query.error instanceof ApiFailure && query.error.status === 404) return <NotFoundPage />;

  const runPaused = run?.status === "paused_budget";
  const analysisPaused = run?.analysis.status === "paused_budget";
  const paused = runPaused || analysisPaused;
  const raise = (limit: number) => (runPaused ? resume.mutateAsync(limit) : analyze.mutateAsync(limit)).then(() => setStayed(false));

  return (
    <ProjectShell
      title={run && analyzing(run) ? "整理報告中" : run ? TITLE[run.status] : "內測執行中"}
      aside={
        <>
          {closed && <ClosedNotice />}
          {!closed && run && paused && !stayed && <BudgetPausedCard scope="run" {...(runPaused && { note: "停下時正在跑的那位人設會從頭重跑，會再花一次錢。" })} spentUsd={run.cost_usd} limitUsd={run.budget_usd} onRaise={raise} onStay={() => setStayed(true)} />}
          {run && (active(run) || analyzing(run)) && <Notice tone="info" title="離開這頁也會繼續跑，結果會留在這裡" />}
        </>
      }
    >
      {({ connection }) => (
        <>
          {query.isPending && <Skeleton />}
          {query.isError && <Notice tone="warn" title="讀不到這一輪" live="alert" actions={<Button small onClick={() => void query.refetch()}>再試一次</Button>} />}
          {run && (
            <>
              {!closed && paused && stayed && (
                <Notice tone="warn" title="已暫停：花費到上限了" actions={<Button small onClick={() => setStayed(false)}>調高上限並繼續</Button>} />
              )}
              {run.stale && (
                <Notice tone="warn" title="這一輪用的是舊版內容">{run.stale_reasons.map((r) => <p key={r.code}>{r.message}</p>)}</Notice>
              )}
              {run.status === "failed" && <Notice tone="bad" title={run.message ?? reasonText(run.reason_code)} live="alert"><p>已完成的紀錄會保留。</p></Notice>}
              <p>{DEVICE[run.device]}{run.device === "mobile" && "（手機寬度的瀏覽器，不是真手機）"}</p>
              <Progress run={run} connection={connection} onStop={closed ? undefined : async () => { await stop.mutateAsync(); }} />
              {stop.isError && <Notice tone="bad" title="沒有收到結果，請先重新讀取" live="alert" />}
              {run.analysis.status === "failed" && (
                <Notice tone="bad" title={run.analysis.message ?? "問題整理沒有完成"} live="alert"
                  actions={!closed && <Button small busy={analyze.isPending} onClick={() => analyze.mutate(undefined)}>重新整理問題</Button>} />
              )}
              {!active(run) && !analyzing(run) && (
                <p><LinkButton to={`/projects/${pid}/testing/runs/${rid}/report`} variant={ready ? "primary" : "secondary"}>{ready ? "看內測報告" : "看目前結果"}</LinkButton></p>
              )}
              {(run.status === "stopped" || run.status === "failed") && (
                <p><LinkButton to={`/projects/${pid}/testing/personas`}>回人設與計畫</LinkButton></p>
              )}
            </>
          )}
        </>
      )}
    </ProjectShell>
  );
}

function Progress({ run, connection, onStop }: { run: Run; connection: "live" | "reconnecting"; onStop: (() => Promise<void>) | undefined }) {
  const { personas, current_persona_id, last_reason, stage } = run.progress;
  if (analyzing(run)) return <ProgressCard title="正在整理問題與建議" connection={connection} spentUsd={run.cost_usd} />;
  const current = personas.find((p) => p.persona_id === current_persona_id);
  const running = run.status === "running" || run.status === "pending";
  return (
    <>
      <ProgressCard
        title={running ? (STAGE[stage as keyof typeof STAGE] ?? TITLE[run.status]) : TITLE[run.status]}
        startedAt={active(run) ? (run.started_at ?? undefined) : undefined}
        connection={connection}
        spentUsd={run.cost_usd}
        steps={personas.map((p) => ({
          id: p.persona_id, label: p.name, state: STEP[p.status],
          ...(p.tasks_total > 1 && { detail: `任務 ${p.tasks_done}／${p.tasks_total}` }),
        }))}
        {...(current && { current: { title: `${current.name} 正在操作`, ...(last_reason && { detail: `AI 自述：${last_reason}` }) } })}
        {...(running && onStop && { stop: { label: "停止內測", onConfirm: onStop } })}
      />
      <p>本輪花費上限 {usd(run.budget_usd)}</p>
    </>
  );
}
