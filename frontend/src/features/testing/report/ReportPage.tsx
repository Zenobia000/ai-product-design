/** P15 內測報告（mvp-screens.md §1.4）。 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type ReactNode } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router";
import { ProjectShell } from "../../../app/ProjectShell";
import { ApiFailure, api, post } from "../../../shared/api/client";
import { projectKey } from "../../../shared/api/queries";
import type { Schemas } from "../../../shared/api/types";
import { Button, DecisionCard, EmptyState, LinkButton, Notice, Select, Skeleton, StaleBanner, Tag, ClosedNotice, useClosed } from "../../../shared/ui";
import { screenGroupNames } from "../logic/chart";
import { actionResult, actionText, DEVICE, RESULT, SEVERITY } from "../logic/labels";
import { BLOCKED_REASON, blockedConnections, completionSummary, doubtedCount, doubtedTitle, environmentNote, faultNote, finishedPersonas, numberIssues } from "../logic/report";
import type { Report } from "../logic/types";
import { Stage, type Spot } from "./Stage";
import s from "./ReportPage.module.css";
import { FinishDialog, finishBody } from "../../iteration/common";
import { DownloadReport } from "./DownloadReport";

const RUN_STATUS: Record<Schemas["Run"]["status"], string> = {
  pending: "準備中", running: "執行中", stopping: "停止中", paused_budget: "已暫停", stopped: "已停止", completed: "完成", failed: "失敗",
};
const TONE = { blocker: "bad", major: "warn", minor: "plain" } as const;

/** 沒有完成的任務次數（條件不足、執行出錯也算）；沒有問題時用來判斷能不能說「沒有發現明顯卡點」。 */
const unfinished = (report: Report) => report.results.filter((r) => r.outcome && r.outcome !== "completed").length;

export function ReportPage() {
  const { pid = "", rid = "" } = useParams();
  const navigate = useNavigate();
  const client = useQueryClient();
  const closed = useClosed(pid);
  const [finishing, setFinishing] = useState(false);
  const base = `/projects/${pid}/testing`;
  const runs = useQuery({ queryKey: [...projectKey(pid), "runs"], queryFn: () => api<Schemas["Run"][]>(`${base}/runs`) }).data;
  const query = useQuery({ queryKey: [...projectKey(pid), "report", rid], queryFn: () => api<Report>(`${base}/runs/${rid}/report`) });
  const index = runs?.findIndex((r) => r.id === rid) ?? -1;
  const run = runs?.[index];
  const plan = useQuery({
    queryKey: [...projectKey(pid), "plan", run?.plan_version],
    queryFn: () => api<Schemas["TestPlan"]>(`${base}/plan?version=${run!.plan_version}`),
    enabled: Boolean(run),
  }).data;
  const finish = useMutation({
    mutationFn: (note: string) => post<Schemas["NextResult"]>(`/projects/${pid}/iteration/next`, finishBody(note)),
    onSuccess: (_, note) => void client.invalidateQueries({ queryKey: projectKey(pid) }).then(() => navigate(`/projects/${pid}/iteration/closing-prd`, { state: { note } })),
  });
  const report = query.data;
  const notFinished = query.error instanceof ApiFailure && query.error.code === "run_not_finished";
  const analyzed = report?.analysis.status === "completed";
  const lost = report ? unfinished(report) : 0;
  const doubted = report ? doubtedCount(report.results) : 0;
  const noIssuesBasis = report && (report.analysis.message ? "這一輪沒有可列出的問題，有些 AI 觀察被拿掉"
    : lost > 0 ? `沒有整理出問題，但有 ${lost} 次任務沒有完成`
    : doubted > 0 ? `沒有整理出問題，但有 ${doubted} 次任務人設說沒有做完`
    : report.completeness === "partial" ? "已跑完的部分沒有發現明顯卡點" : "這一輪內測沒有發現明顯卡點");

  const toProposals = () => void navigate(`/projects/${pid}/iteration/proposals?run_id=${rid}`);
  const toPlan = () => void navigate(`${base}/personas`);
  const soon = [{ label: "拿去給真人測" }];
  const decision = report && (closed ? <ClosedNotice /> : analyzed && report.issues.length > 0
    ? <DecisionCard kind="decide" title="接下來要做什麼？" soon={soon}
        primary={{ label: "依這份報告改介面", onClick: toProposals }} secondary={{ label: "調整人設或計畫後再測", onClick: toPlan }} />
    : <DecisionCard kind="decide" title="接下來要做什麼？" soon={soon} error={finish.error ? "沒有收到結果，請先重新讀取" : undefined}
        primary={{ label: "調整後再測", onClick: toPlan }} {...(analyzed && { secondary: { label: "結案", onClick: () => setFinishing(true) } })} />);

  return (
    <ProjectShell title="內測報告" actions={<Tag tone="ai">AI 觀察・待真人確認</Tag>} aside={decision}>
      {query.isPending && <Skeleton />}
      {notFinished && <EmptyState title="這一輪還沒結束" action={<LinkButton to={`${base}/runs/${rid}`} variant="primary">查看進度</LinkButton>} />}
      {query.isError && !notFinished && <Notice tone="warn" title="讀不到報告" live="alert" actions={<Button small onClick={() => void query.refetch()}>再試一次</Button>} />}
      {report && (
        <Body pid={pid} report={report} plan={plan} runPath={`${base}/runs/${rid}`} round={index < 0 ? undefined : index + 1} onTestCurrent={closed ? undefined : toPlan}
          roundSelect={runs && runs.length > 1 && (
            <Select label="看哪一輪" value={rid} onChange={(e) => void navigate(`${base}/runs/${e.target.value}/report`)}>
              {runs.map((r, i) => <option key={r.id} value={r.id}>第 {i + 1} 輪・{DEVICE[r.device]}・{RUN_STATUS[r.status]}</option>)}
            </Select>
          )} />
      )}
      {finishing && (
        <FinishDialog busy={finish.isPending} error={finish.error ? (finish.error instanceof ApiFailure ? finish.error.message : "沒有收到結果，請先重新讀取") : undefined}
          basis={[noIssuesBasis!]} unverified={["真人使用時是否有內測沒發現的問題"]}
          onConfirm={(note) => finish.mutate(note)} onClose={() => { finish.reset(); setFinishing(false); }} />
      )}
    </ProjectShell>
  );
}

type BodyProps = { pid: string; report: Report; plan: Schemas["TestPlan"] | undefined; runPath: string; round: number | undefined; roundSelect: ReactNode; onTestCurrent: (() => void) | undefined };

const modelText = ({ decide, judge }: Report["results"][number]["models_used"]) =>
  [decide.length && `操作模型：${decide.join("、")}`, judge.length && `判定模型：${judge.join("、")}`].filter(Boolean).join("；");

function Body({ pid, report, plan, runPath, round, roundSelect, onTestCurrent }: BodyProps) {
  const [params, setParams] = useSearchParams();
  const view = params.get("view") === "clicks" ? "clicks" : "stuck";
  const [persona, setPersona] = useState<string>();
  const [page, setPage] = useState<string>();
  const [selected, setSelected] = useState<string>();

  const people = new Map(report.results.map((r) => [r.persona_id, r.persona_name]));
  const personaName = (id: string) => people.get(id) ?? "未知人設";
  const { finished, total } = finishedPersonas(report.results);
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
    const issue = all.find((i) => i.id === issueId);
    if (persona && !issue?.affected_persona_ids.includes(persona)) setPersona(undefined);
    const marker = issue?.markers[0];
    if (!marker) return;
    setPage(marker.screen_group_id);
    if (view !== "stuck") setParams({ view: "stuck" }, { replace: true });
    document.getElementById("stage-title")?.scrollIntoView?.({ behavior: "smooth" });
  };
  const phone = report.device === "mobile";
  // 整輪用的模型都一樣就只在清單下寫一次
  const models = new Set(report.results.map((r) => modelText(r.models_used)).filter(Boolean));
  const sameModels = models.size === 1 ? [...models][0] : undefined;
  const analyzed = report.analysis.status === "completed";
  const blocked = blockedConnections(report.results);
  // 任一次嘗試的清單放不下，整輪合併的清單就不完整；只看後端的標示
  const truncated = report.results.some((r) => r.blocked_connections_truncated);
  const counts = (["blocker", "major", "minor"] as const)
    .map((k) => [k, all.filter((i) => i.severity === k).length] as const)
    .filter(([, n]) => n > 0)
    .map(([k, n]) => `${n} 個${SEVERITY[k]}`);
  const steps = persona
    ? report.actions.filter((a) => a.persona_id === persona).sort((a, b) => a.started_at.localeCompare(b.started_at) || a.sequence - b.sequence)
    : [];

  const stage = (
        group && (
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
              actions={report.actions} persona={persona} personaName={personaName} selected={selected} onSelect={select}
              legend={all.some((i) => i.markers.length > 0) ? "圈越大，卡住的人設越多；圈內是問題編號。" : all.length > 0 ? "這一輪的問題沒有對應的畫面位置，請看問題清單" : null} />
          </section>
        )
  );
  const lost = unfinished(report);
  const doubted = doubtedCount(report.results);
  const lists = (
    <div className={s.lists}>
      {report.analysis.status === "completed" && (
        <section aria-labelledby="issues-title" className={s.section}>
          <h2 id="issues-title">問題清單（{issues.length}）</h2>
          {report.analysis.message && <Notice tone="warn" title="有些 AI 觀察沒有列為問題"><p>{report.analysis.message}</p></Notice>}
          {all.length === 0 && (report.analysis.message
            ? <EmptyState title="沒有可列出的問題">這不代表沒有卡點。可以看操作過程，或再測一輪</EmptyState>
            : lost > 0 ? <EmptyState title={`沒有整理出問題，但有 ${lost} 次任務沒有完成`}>這不代表沒有卡點。可以看操作過程，或調整後再測</EmptyState>
            : doubted > 0 ? <EmptyState title={`沒有整理出問題，但有 ${doubted} 次任務人設說沒有做完`}>這不代表沒有卡點。請看操作紀錄確認</EmptyState>
            : <EmptyState title={report.completeness === "partial" ? "已跑完的部分沒有發現明顯卡點" : "這一輪沒有發現明顯卡點"} />)}
          <ol className={s.list}>
            {issues.map((i) => (
              <li key={i.id} className={s.card} data-selected={selected === i.id}>
                <div className={s.head}>
                  <h3><button type="button" className={s.issue} aria-pressed={selected === i.id} onClick={() => select(i.id)}>{i.number}. {i.title}</button></h3>
                  <Tag tone={TONE[i.severity]}>{SEVERITY[i.severity]}</Tag>
                </div>
                <p className={s.meta}>
                  {[...new Set(i.markers.map((m) => names.get(m.screen_group_id)).filter(Boolean))].join("、") || "這個問題沒有對應的畫面位置"}
                  ・{i.affected_persona_ids.length}／{total} 位人設
                </p>
                <p>{i.observed_fact}</p>
                {environmentNote(i) && <p className={s.reason}>{environmentNote(i)}</p>}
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
              <ul>{report.observations.map((o) => <li key={o.id}><b>{o.title}</b>：{o.description}（{o.why_unverified.replace(/。$/, "")}；驗證方式：{o.how_to_verify}）</li>)}</ul>
            </>
          )}
        </section>
      )}

      {plan && !!plan.tasks?.length && (
        <section aria-labelledby="plan-title" className={s.section}>
          <h2 id="plan-title">這一輪的測試計畫</h2>
          <ul>{plan.tasks.map((t) => <li key={t.id}><b>{t.name}</b>：{t.goal}</li>)}</ul>
        </section>
      )}

    </div>
  );

  return (
    <>
      {analyzed && all.length > 0 && <p className={s.summary}>找到 {all.length} 個問題：{counts.join("、")}</p>}
      <p className={s.meta}>{[round && `第 ${round} 輪`, phone ? "手機尺寸（不是真手機）" : "網頁", `${finished}／${total} 位人設跑完`, completionSummary(report.results)].filter(Boolean).join("・")}</p>
      <DownloadReport pid={pid} runId={report.run_id} analysing={report.analysis.status === "running"} />
      {report.stale && (onTestCurrent
        ? <StaleBanner reasons={report.stale_reasons.map((r) => r.message)} rerunLabel="測目前版本" onRerun={onTestCurrent} />
        : <Notice tone="warn" title="這份結果依舊版產生">{report.stale_reasons.map((r) => <p key={r.code}>{r.message}</p>)}</Notice>)}
      {report.completeness === "partial" && <Notice tone="warn" title={`這是部分結果：${finished}／${total} 位跑完`} />}
      {!!report.evidence_missing && <Notice tone="warn" title={`有 ${report.evidence_missing} 張截圖沒有收進來`}><p>整理問題時也沒有看到這些畫面。</p></Notice>}
      {(blocked.length > 0 || truncated) && (
        <Notice tone="info" title="部分外部內容被我們擋下">
          <p>是測試工具擋的，不一定是受測網站的問題。AI 看到的畫面可能因此少了圖片、字型或部分功能。</p>
          {blocked.length === 0 ? <p className={s.reason}>被擋下的連線沒有列出</p> : (
            <details>
              <summary>擋下了哪些（{truncated ? `只列出 ${blocked.length} 個` : blocked.length}）</summary>
              <ul>{blocked.map((b) => <li key={JSON.stringify([b.host, b.port, b.reason])} className={s.reason}>{b.host}:{b.port}・{BLOCKED_REASON[b.reason]}・{b.count} 次</li>)}</ul>
              {truncated && <p className={s.reason}>還有其他連線被擋下，沒有列出</p>}
            </details>
          )}
        </Notice>
      )}
      {report.preview_ai_called && <Notice tone="info" title="這一輪內測沒有連 AI"><p>原型裡用到 AI 的地方，不會有 AI 真的回答，可能顯示示範回答、提示訊息或空白。和這些地方有關的問題，可能是測試環境造成的，請自己打開原型確認。</p></Notice>}
      {!analyzed && (
        <Notice tone="info" title={report.analysis.status === "running" ? "正在整理問題與建議" : (report.analysis.message ?? "問題還沒有整理")}
          actions={report.analysis.status !== "running" && <LinkButton to={runPath}>回這一輪處理</LinkButton>} />
      )}
      {!phone && all.length > 0 && (
        <section aria-labelledby="first-title" className={s.first}>
          <h2 id="first-title">建議先看</h2>
          <ol className={s.list}>
            {all.slice(0, 3).map((i) => (
              <li key={i.id}>
                <button type="button" className={s.pick} onClick={() => select(i.id)}>
                  <span>{i.number}. {i.title}</span>
                  <Tag tone={TONE[i.severity]}>{SEVERITY[i.severity]}</Tag>
                  <span className={s.meta}>{i.affected_persona_ids.length}／{total} 位人設</span>
                </button>
              </li>
            ))}
          </ol>
          <p className={s.meta}>依嚴重度與卡住的人設數排列</p>
          {all.length > 3 && <Button small variant="quiet" onClick={() => document.getElementById("issues-title")?.scrollIntoView?.({ behavior: "smooth" })}>看全部 {all.length} 個問題</Button>}
        </section>
      )}
      <div className={s.filters}>
        {roundSelect}
        <Select label="只看哪位人設" value={persona ?? ""} onChange={(e) => setPersona(e.target.value || undefined)}>
          <option value="">全部人設</option>
          {[...people].map(([id, name]) => <option key={id} value={id}>{name}</option>)}
        </Select>
      </div>
      <div className={s.wrap}>
        <div className={phone ? s.phone : s.web}>
          {stage}
          {lists}
        </div>
      </div>
      <section aria-labelledby="steps-title" className={s.section}>
        <h2 id="steps-title">{persona ? `${personaName(persona)} 的操作步驟` : "每位人設的結果"}</h2>
        <ul className={s.list}>
          {report.results.filter((r) => !persona || r.persona_id === persona).map((r) => (
            <li key={r.attempt_id}>
              {r.persona_name}・{r.task_name}：{doubtedTitle(r) ?? RESULT[r.outcome ?? (r.status === "interrupted" ? "interrupted" : "not_run")]}
              {!doubtedTitle(r) && r.message && `（${r.message}）`}
              {(blockedConnections([r]).length > 0 || r.blocked_connections_truncated) && <span className={s.reason}>　有外部內容被我們擋下</span>}
              {!sameModels && modelText(r.models_used) && <span className={s.reason}>　{modelText(r.models_used)}</span>}
              {doubtedTitle(r) && r.message && <p className={s.reason}>{r.message}</p>}
              {faultNote(r) && <p className={s.reason}>{faultNote(r)}</p>}
            </li>
          ))}
        </ul>
        {sameModels && <p className={s.meta}>{sameModels}</p>}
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
