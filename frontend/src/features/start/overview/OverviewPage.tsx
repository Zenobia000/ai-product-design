/** P03 專案總覽：接下來、各步驟狀態、內測與版本、花費。各區塊各自讀取、各自失敗。 */
import { useQuery, type UseQueryResult } from "@tanstack/react-query";
import type { ReactNode } from "react";
import { Link, useParams } from "react-router";
import { pendingPath } from "../../../app/nav";
import { ProjectShell } from "../../../app/ProjectShell";
import { api } from "../../../shared/api/client";
import { projectKey, useFlow } from "../../../shared/api/queries";
import type { Flow, ProjectSummary, Schemas } from "../../../shared/api/types";
import { ago, usd } from "../../../shared/time";
import { Button, LinkButton } from "../../../shared/ui/Button";
import { Notice } from "../../../shared/ui/Notice";
import { Skeleton } from "../../../shared/ui/States";
import { Tag } from "../../../shared/ui/Tag";
import s from "./OverviewPage.module.css";

type Usage = { budget: { limit_usd: number; spent_usd: number } };

const RUN_STATUS: Record<Schemas["Run"]["status"], string> = {
  pending: "準備中", running: "執行中", paused_budget: "已暫停", stopping: "停止中", stopped: "已停止", completed: "已完成", failed: "失敗",
};
const STEP_STATUS = { pending: "未開始", running: "進行中", waiting: "等你", done: "完成", failed: "失敗" } as const;
const STEP_PAGE = { clarify: "discovery/intake", research: "discovery/pains", design: "discovery/style", develop: "discovery/prototype" } as const;

function Block<T>({ title, query, children }: { title: string; query: UseQueryResult<T>; children(data: T): ReactNode }) {
  return (
    <section className={s.block} aria-label={title}>
      <h2>{title}</h2>
      {query.isPending && <Skeleton lines={1} />}
      {query.isError && <Notice tone="warn" title={`讀不到${title}`} live="alert" actions={<Button small onClick={() => void query.refetch()}>再試一次</Button>} />}
      {query.isSuccess && children(query.data)}
    </section>
  );
}

/** 「接下來」去哪：進行中或暫停的一輪最優先，再來是等你決定的頁，再來是最近做完的那件事（改版或內測，看哪個新），最後依 phase。 */
function nextStep(project: ProjectSummary, flow: Flow | undefined, runs: Schemas["Run"][] = [], revisions: Schemas["Revision"][] = []): { to: string; label: string } | undefined {
  const base = `/projects/${project.id}`;
  const run = flow?.paused_run_id ?? flow?.active_run_id;
  if (run) return { to: `${base}/testing/runs/${run}`, label: flow?.paused_run_id ? "查看暫停的內測" : "查看內測進度" };
  const pending = pendingPath(project);
  if (pending) return { to: pending, label: project.pending_action!.short };
  const latest = runs.at(-1); // 後端給舊到新
  const revision = revisions.at(-1);
  if (revision && project.phase === "iteration" && (!latest || Date.parse(revision.created_at) > Date.parse(latest.created_at))) {
    if (revision.status === "completed" && revision.to_version != null) return { to: `${base}/iteration/revisions/${revision.to_version}`, label: "看改版結果" };
    const over = revision.status === "failed" || revision.status === "no_change";
    return { to: `${base}/iteration/revising`, label: over ? "看改版結果" : "看改版進度" };
  }
  if (latest?.status === "completed" && (project.phase === "testing" || project.phase === "iteration")) return { to: `${base}/testing/runs/${latest.id}/report`, label: `看第 ${runs.length} 輪報告` };
  if (project.phase === "testing") return { to: `${base}/testing/personas`, label: "到人設與測試計畫" };
  if (project.phase === "iteration") return { to: `${base}/iteration/proposals`, label: "到改版方案" };
  if (project.phase === "closed") return { to: `${base}/iteration/closing-prd`, label: "看結案 PRD" };
  return undefined;
}

function Overview({ project }: { project: ProjectSummary }) {
  const { id } = project;
  const read = <T,>(path: string) => ({ queryKey: [...projectKey(id), path], queryFn: () => api<T>(`/projects/${id}${path}`) });
  const runs = useQuery(read<Schemas["Run"][]>("/testing/runs"));
  const versions = useQuery(read<Schemas["Version"][]>("/versions"));
  const usage = useQuery(read<Usage>("/usage"));
  const revisions = useQuery({ ...read<Schemas["Revision"][]>("/iteration/revisions"), enabled: project.phase === "iteration" });
  const flow = useFlow(id).data;
  const next = revisions.isLoading || runs.isLoading ? undefined : nextStep(project, flow, runs.data, revisions.data); // 還沒讀完就先不給按鈕，免得一閃而過指錯頁

  return (
    <>
      <section className={s.block} aria-label="接下來">
        <h2>接下來</h2>
        <p>{project.pending_action?.question ?? project.status_label ?? "沒有等你決定的事"}</p>
        {project.paused && <p><Tag tone="warn">已暫停</Tag> 花費到專案上限了</p>}
        {next && <div><LinkButton to={next.to} variant="primary">{next.label}</LinkButton></div>}
      </section>

      {project.stages.length > 0 && (
        <section className={s.block} aria-label="各步驟">
          <h2>各步驟</h2>
          <ul>
            {project.stages.filter((x) => x.key !== "verify").map((x) => (
              <li key={x.key}>
                {x.status === "pending" ? <span>{x.label}</span> : <Link to={`/projects/${id}/${STEP_PAGE[x.key as keyof typeof STEP_PAGE]}`}>{x.label}</Link>}
                <span>{STEP_STATUS[x.status]}</span>
              </li>
            ))}
          </ul>
          {(project.stale_artifacts?.length ?? 0) > 0 && <Tag tone="stale">有結果依舊版產生</Tag>}
        </section>
      )}

      <Block title="內測" query={runs}>
        {(rows) => rows.length === 0 ? <p>還沒有跑過內測。{project.mode === "1to100" ? "到「開發原型」確認受測人設與測試計畫後就能開始。" : "做出可互動原型、按「送去測試」後，確認受測人設與測試計畫就能開始。"}</p> : (
          <ul>
            {rows.map((r, i) => ({ r, n: i + 1 })).reverse().map(({ r, n }) => (
              <li key={r.id}>
                <Link to={`/projects/${id}/testing/runs/${r.id}${r.status === "completed" || r.status === "stopped" ? "/report" : ""}`}>第 {n} 輪</Link>
                <span>{RUN_STATUS[r.status]}・測 v{r.target_version}・{ago(r.created_at)}</span>
                {r.stale && <Tag tone="stale">舊版</Tag>}
              </li>
            ))}
          </ul>
        )}
      </Block>

      <Block title="版本" query={versions}>
        {(rows) => rows.length === 0 ? <p>還沒有任何版本。</p> : (
          <ul>
            {rows.map((v) => (
              <li key={v.version}>
                {v.preview_url ? <a href={v.preview_url}>v{v.version}</a> : <span>v{v.version}</span>}
                <span>{ago(v.created_at)}</span>
                {v.stale && <Tag tone="stale">舊版</Tag>}
              </li>
            ))}
          </ul>
        )}
      </Block>

      <Block title="花費" query={usage}>
        {(u) => <p>專案上限（不含內測）：已花 {usd(u.budget.spent_usd)}／{usd(u.budget.limit_usd)}</p>}
      </Block>
    </>
  );
}

export function OverviewPage() {
  const { pid } = useParams();
  return (
    <ProjectShell key={pid} title="專案總覽">
      {({ project }) => <Overview project={project} />}
    </ProjectShell>
  );
}
