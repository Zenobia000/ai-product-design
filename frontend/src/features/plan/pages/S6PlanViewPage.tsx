/** S6 測試計畫查閱（entry-screens-spec §3 S6；PLAN 草案 §3.2、§3.3；FR-PLAN-02、03、05）。
 *  ?plan=<id> 指定計畫；沒指定時顯示專案內最新建立的一份。同專案成員都能查閱；他案顯示無權限。 */
import { Link, useLocation, useParams, useSearchParams } from "react-router-dom";
import { PLAN_FIELDS, type PlanField, type TestPlan } from "../../../api/manual";
import { isNoAccess, LoadingRows, NoAccess, QueryError } from "../../../shared/components/Feedback";
import { COPY } from "../../../shared/copy";
import { useGuideTarget } from "../../../shared/guideTarget";
import { useProject } from "../../project/queries";
import { FIELD_LABEL, PLAN_COPY as C } from "../copy";
import { usePlan, usePlanList, usePrototypeVersion } from "../queries";

export function S6PlanViewPage() {
  const { pid = "" } = useParams();
  const [search] = useSearchParams();
  const location = useLocation();
  const flash = (location.state as { flash?: string } | null)?.flash;
  const { project, isLoading: projectLoading, error: projectError } = useProject(pid);
  const list = usePlanList(pid);
  const latestId = list.data?.length
    ? [...list.data].sort((a, b) => b.created_at.localeCompare(a.created_at))[0].id
    : undefined;
  const planId = search.get("plan") ?? latestId;
  const plan = usePlan(pid, planId);
  const name = project?.name ?? "";
  // 測試計畫是可請 AI 修改的草稿（ADR-010 U2）：登記給 AI 面板，修改模式送出時帶這一版
  useGuideTarget(plan.data ? { ref: { id: plan.data.id, version: plan.data.version }, label: `測試計畫 v${plan.data.version}` } : null);

  if (projectError) return <QueryError error={projectError} />;
  if ((!projectLoading && !project) || isNoAccess(list.error, plan.error)) {
    return (
      <>
        <h1>{C.viewTitle("")}</h1>
        <NoAccess />
      </>
    );
  }

  return (
    <>
      <p>
        <Link to="/projects">{C.back}</Link>
      </p>
      <div className="row">
        <h1>{C.viewTitle(name)}</h1>
        {plan.data && <CompletenessTag plan={plan.data} />}
      </div>
      {flash && <div className={`banner ${plan.data?.completeness === "complete" ? "ok" : "warn"}`}>{flash}</div>}
      {(list.isLoading || plan.isLoading) && <LoadingRows label={C.loading} rows={2} />}
      {list.error && <QueryError error={list.error} onRetry={() => list.refetch()} />}
      {plan.error && <QueryError error={plan.error} onRetry={() => plan.refetch()} />}
      {list.data && list.data.length === 0 && !search.get("plan") && (
        <div className="card">
          <p>{C.noPlan}</p>
          <Link to={`/projects/${pid}/plan`}>{C.createPlan}</Link>
        </div>
      )}
      {plan.data && <PlanDetail projectId={pid} plan={plan.data} />}
      {list.data && list.data.length > 0 && (
        <p>
          <Link to={`/projects/${pid}/plan`}>{C.newPlan}</Link>
        </p>
      )}
    </>
  );
}

function CompletenessTag({ plan }: { plan: TestPlan }) {
  const ok = plan.completeness === "complete";
  return <span className={`tag ${ok ? "ok" : "warn"}`}>{ok ? C.complete : C.draft}</span>;
}

function PlanDetail({ projectId, plan }: { projectId: string; plan: TestPlan }) {
  const proto = usePrototypeVersion(projectId, plan.prototype_version_ref);
  const missing = new Set(plan.missing_fields as PlanField[]);
  const at = new Date(plan.created_at).toLocaleString("zh-TW", { hour12: false });

  function value(k: PlanField) {
    if (missing.has(k)) return <span className="tag warn">{C.missing}</span>;
    if (k === "prototype_version_ref") {
      const ref = plan.prototype_version_ref!;
      if (proto.data)
        return (
          <>
            {proto.data.label} v{ref.version}（<a href={proto.data.url}>{proto.data.url}</a>）
          </>
        );
      return `${ref.id} v${ref.version}`;
    }
    if (k === "core_tasks")
      return (
        <ul style={{ margin: 0, paddingLeft: 20 }}>
          {plan.core_tasks?.map((t, i) => <li key={i}>{t}</li>)}
        </ul>
      );
    return plan[k] as string;
  }

  return (
    <>
      <p className="muted">
        {C.versionLine(plan.version, plan.created_by, at)}{" "}
        {/* TODO(gen)：source_proposal_ref 是 ADR-004 A.10 新增的系統欄位，PlanOut 尚未帶出 */}
        {(plan as { source_proposal_ref?: unknown }).source_proposal_ref ? (
          <span className="tag ai-edited">{COPY.aiEdited(plan.created_by)}</span>
        ) : null}
      </p>
      <div className="card" id="plan-detail" tabIndex={-1}>
        <dl className="meta">
          {PLAN_FIELDS.map((k) => (
            <div key={k} style={{ display: "contents" }}>
              <dt>{FIELD_LABEL[k]}</dt>
              <dd>{value(k)}</dd>
            </div>
          ))}
        </dl>
      </div>
      <p className="hint">{C.editHint}</p>
      <div className="actions">
        <button type="button" disabled aria-describedby="round-hint">
          {C.startRound}
        </button>
      </div>
      <p className="hint" id="round-hint">
        {C.startRoundHint}
      </p>
    </>
  );
}
