/** P15 內測報告（mvp-screens.md §1.4）。 */
import { useQuery } from "@tanstack/react-query";
import { useState, type ReactNode } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router";
import { ProjectShell } from "../../../app/ProjectShell";
import { ApiFailure, api } from "../../../shared/api/client";
import { projectKey } from "../../../shared/api/queries";
import type { Schemas } from "../../../shared/api/types";
import { Button, DecisionCard, EmptyState, LinkButton, Notice, Select, Skeleton, Tag } from "../../../shared/ui";
import { screenGroupNames } from "../logic/chart";
import { actionResult, actionText, RESULT, SEVERITY } from "../logic/labels";
import { finishedPersonas, numberIssues } from "../logic/report";
import type { Report } from "../logic/types";
import { Stage, type Spot } from "./Stage";
import s from "./ReportPage.module.css";

const RUN_STATUS: Record<Schemas["Run"]["status"], string> = {
  pending: "準備中", running: "執行中", stopping: "停止中", paused_budget: "已暫停", stopped: "已停止", completed: "完成", failed: "失敗",
};
const TONE = { blocker: "bad", major: "warn", minor: "plain" } as const;

export function ReportPage() {
  const { pid = "", rid = "" } = useParams();
  const navigate = useNavigate();
  const base = `/projects/${pid}/testing`;
  const runs = useQuery({ queryKey: [...projectKey(pid), "runs"], queryFn: () => api<Schemas["Run"][]>(`${base}/runs`) }).data;
  const query = useQuery({ queryKey: [...projectKey(pid), "report", rid], queryFn: () => api<Report>(`${base}/runs/${rid}/report`) });
  const run = runs?.find((r) => r.id === rid);
  const plan = useQuery({
    queryKey: [...projectKey(pid), "plan", run?.plan_version],
    queryFn: () => api<Schemas["TestPlan"]>(`${base}/plan?version=${run!.plan_version}`),
    enabled: Boolean(run),
  }).data;
  const report = query.data;
  const notFinished = query.error instanceof ApiFailure && query.error.code === "run_not_finished";
  const analyzed = report?.analysis.status === "completed";

  const toProposals = () => void navigate(`/projects/${pid}/iteration/proposals?run_id=${rid}`);
  const toPlan = () => void navigate(`${base}/personas`);
  const decision = report && (analyzed && report.issues.length > 0
    ? <DecisionCard kind="decide" title="接下來要做什麼？" soon={[{ label: "拿去給真人測" }]}
        primary={{ label: "依這份報告改介面", onClick: toProposals }} secondary={{ label: "調整人設或計畫後再測", onClick: toPlan }} />
    : <DecisionCard kind="decide" title="接下來要做什麼？" soon={[{ label: "拿去給真人測" }]} primary={{ label: "調整後再測", onClick: toPlan }} />);

  return (
    <ProjectShell title="內測報告" aside={decision}>
      <div><Tag tone="ai">AI 觀察・待真人確認</Tag></div>
      {query.isPending && <Skeleton />}
      {notFinished && <EmptyState title="這一輪還沒結束" action={<LinkButton to={`${base}/runs/${rid}`} variant="primary">查看進度</LinkButton>} />}
      {query.isError && !notFinished && <Notice tone="warn" title="讀不到報告" live="alert" actions={<Button small onClick={() => void query.refetch()}>再試一次</Button>} />}
      {report && <Body report={report} plan={plan} runPath={`${base}/runs/${rid}`} roundSelect={runs && runs.length > 1 && (
        <Select label="看哪一輪" value={rid} onChange={(e) => void navigate(`${base}/runs/${e.target.value}/report`)}>
          {runs.map((r, i) => <option key={r.id} value={r.id}>第 {i + 1} 輪・{RUN_STATUS[r.status]}</option>)}
        </Select>
      )} />}
    </ProjectShell>
  );
}

function Body({ report, plan, runPath, roundSelect }: { report: Report; plan: Schemas["TestPlan"] | undefined; runPath: string; roundSelect: ReactNode }) {
  const [params, setParams] = useSearchParams();
  const view = params.get("view") === "clicks" ? "clicks" : "stuck";
  const [persona, setPersona] = useState<string>();
  const [page, setPage] = useState<string>();
  const [selected, setSelected] = useState<string>();

  const people = new Map(report.results.map((r) => [r.persona_id, r.persona_name]));
  const personaName = (id: string) => people.get(id) ?? "未知人設";
  const { finished, total } = finishedPersonas(report.results);
  const completed = [...people.keys()].filter((id) => report.results.every((r) => r.persona_id !== id || r.outcome === "completed")).length;
  const all = numberIssues(report.issues);
  const issues = persona ? all.filter((i) => i.affected_persona_ids.includes(persona)) : all;
  const groups = report.chart.groups;
  const names = screenGroupNames(groups);
  const group = groups.find((g) => g.screen_group_id === page) ?? groups[0];
  const image = report.evidence.find((e) => e.id === group?.representative_evidence_id)?.image_url;
  const spots: Spot[] = issues.flatMap((i) => i.markers
    .filter((m) => m.screen_group_id === group?.screen_group_id && (!persona || m.persona_ids.includes(persona)))
    .map((m) => ({ number: i.number, issueId: i.id, title: i.title, point: m.point, personas: persona ? 1 : m.persona_ids.length })));
  const select = (issueId: string) => {
    setSelected(issueId);
    const marker = all.find((i) => i.id === issueId)?.markers[0];
    if (!marker) return;
    setPage(marker.screen_group_id);
    document.getElementById("stage-title")?.scrollIntoView?.({ behavior: "smooth" });
  };
  const steps = persona
    ? report.actions.filter((a) => a.persona_id === persona).sort((a, b) => a.started_at.localeCompare(b.started_at) || a.sequence - b.sequence)
    : [];

  return (
    <>
      {report.stale && <Notice tone="warn" title="這一輪用的是舊版內容">{report.stale_reasons.map((r) => <p key={r.code}>{r.message}</p>)}</Notice>}
      {report.completeness === "partial" && <Notice tone="warn" title={`這是部分結果：${finished}／${total} 位跑完`} />}
      <p className={s.summary}>
        {report.analysis.status === "completed" && `${all.length} 個問題${all.length ? `（${(["blocker", "major", "minor"] as const).map((k) => `${SEVERITY[k]} ${all.filter((i) => i.severity === k).length}`).join("、")}）` : ""}・`}
        {completed}／{total} 位人設完成全部任務，{total - completed} 位沒有完成
      </p>
      <div className={s.filters}>
        {roundSelect}
        <Select label="只看哪位人設" value={persona ?? ""} onChange={(e) => setPersona(e.target.value || undefined)}>
          <option value="">全部人設</option>
          {[...people].map(([id, name]) => <option key={id} value={id}>{name}</option>)}
        </Select>
      </div>
      {report.analysis.status !== "completed" && (
        <Notice tone="info" title={report.analysis.status === "running" ? "正在整理問題與建議" : (report.analysis.message ?? "問題還沒有整理")}
          actions={report.analysis.status !== "running" && <LinkButton to={runPath}>回這一輪處理</LinkButton>} />
      )}


      {report.analysis.status === "completed" && (
        <section aria-labelledby="issues-title" className={s.section}>
          <h2 id="issues-title">問題清單（{issues.length}）</h2>
          {all.length === 0 && <EmptyState title="這一輪沒有發現明顯卡點" />}
          <ol className={s.list}>
            {issues.map((i) => (
              <li key={i.id} className={s.card} data-selected={selected === i.id}>
                <div className={s.head}>
                  <h3><button type="button" className={s.issue} aria-pressed={selected === i.id} onClick={() => select(i.id)}>{i.number}. {i.title}</button></h3>
                  <Tag tone={TONE[i.severity]}>{SEVERITY[i.severity]}</Tag>
                </div>
                <p className={s.meta}>
                  {[...new Set(i.markers.map((m) => names.get(m.screen_group_id)).filter(Boolean))].join("、") || "沒有對應到畫面位置"}
                  ・{i.affected_persona_ids.length}／{total} 位人設
                </p>
                <p>{i.observed_fact}</p>
                <details>
                  <summary>影響、可能原因與建議</summary>
                  <p>影響：{i.impact}</p>
                  {i.possible_cause && <p>可能原因（推測）：{i.possible_cause}</p>}
                  <p>建議：{i.recommendation}</p>
                </details>
              </li>
            ))}
          </ol>
          {report.observations.length > 0 && (
            <>
              <h3>待驗證觀察</h3>
              <ul>{report.observations.map((o) => <li key={o.id}><b>{o.title}</b>：{o.description}（{o.why_unverified}；驗證方式：{o.how_to_verify}）</li>)}</ul>
            </>
          )}
        </section>
      )}

      {group && (
        <section aria-labelledby="stage-title" className={s.section}>
          <h2 id="stage-title">畫面</h2>
          <nav className={s.tabs} aria-label="圖表">
            {([["stuck", "卡點圖"], ["clicks", "點擊圖"]] as const).map(([key, label]) => (
              <Link key={key} to={`?view=${key}`} aria-current={view === key ? "page" : undefined}
                onClick={(e) => { e.preventDefault(); setParams({ view: key }, { replace: true }); }}>{label}</Link>
            ))}
          </nav>
          <div className={s.tabs} role="group" aria-label="換頁">
            {groups.map((g) => (
              <button key={g.screen_group_id} type="button" aria-pressed={g === group} onClick={() => setPage(g.screen_group_id)}>{names.get(g.screen_group_id)}</button>
            ))}
          </div>
          <Stage group={group} name={names.get(group.screen_group_id)!} image={image} view={view} spots={spots}
            actions={report.actions} persona={persona} personaName={personaName} selected={selected} onSelect={select} />
        </section>
      )}

      {plan && !!plan.tasks?.length && (
        <section aria-labelledby="plan-title" className={s.section}>
          <h2 id="plan-title">這一輪的測試計畫</h2>
          <ul>{plan.tasks.map((t) => <li key={t.id}><b>{t.name}</b>：{t.goal}</li>)}</ul>
        </section>
      )}

      <section aria-labelledby="steps-title" className={s.section}>
        <h2 id="steps-title">{persona ? `${personaName(persona)} 的操作步驟` : "每位人設的結果"}</h2>
        <ul className={s.list}>
          {report.results.filter((r) => !persona || r.persona_id === persona).map((r) => (
            <li key={r.attempt_id}>
              {r.persona_name}・{r.task_name}：{RESULT[r.outcome ?? (r.status === "interrupted" ? "interrupted" : "not_run")]}
              {r.message && `（${r.message}）`}
            </li>
          ))}
        </ul>
        {!persona && <p className={s.meta}>選一位人設可以看操作步驟。</p>}
        {persona && (
          <ol>
            {steps.map((a) => (
              <li key={a.action_id}>
                {actionText(a)} — {actionResult(a)}
                {a.model_reason && <p className={s.reason}>AI 自述：{a.model_reason}</p>}
              </li>
            ))}
          </ol>
        )}
      </section>
    </>
  );
}
