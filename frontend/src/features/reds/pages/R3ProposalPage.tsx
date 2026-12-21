/** R3 方案詳情與核可（dirc-reds-screens-spec §5 R3；FR-REDS-03、04、05；舊版阻擋 FR-REDS-09 的外觀）。
 *  核可按鈕文字含版本號；送出時帶畫面上看到的版本。「不核可」列為後續切片（PM 暫定）。 */
import { useEffect, useState } from "react";
import { Link, useLocation, useParams } from "react-router-dom";
import { ApiError } from "../../../api/errors";
import { useAccount } from "../../../app/AccountProvider";
import { useAnnounce } from "../../../shared/announce";
import { HumanEvidenceCard } from "../../../shared/components/Evidence";
import { LoadingRows, NoAccess, QueryError } from "../../../shared/components/Feedback";
import { COPY } from "../../../shared/copy";
import { formatTime } from "../../../shared/time";
import { useIdempotencyKey } from "../../../shared/useIdempotencyKey";
import { REDS_COPY as C } from "../copy";
import { useApprove, useEvidenceList, useIssueList, useProposal, usePrototype } from "../queries";

export function R3ProposalPage() {
  const { pid = "", proposalId = "" } = useParams();
  const proposal = useProposal(pid, proposalId);
  const issues = useIssueList(pid);
  const evidence = useEvidenceList(pid);
  const proto = usePrototype(pid, proposal.data?.new_prototype_version_ref);
  const approve = useApprove(pid);
  const { account } = useAccount();
  const { announce } = useAnnounce();
  const [key, renewKey] = useIdempotencyKey();
  const initialFlash = (useLocation().state as { flash?: string } | null)?.flash ?? null;
  const [flash, setFlash] = useState<string | null>(initialFlash);
  const [stale, setStale] = useState(false);
  const [focusRecord, setFocusRecord] = useState(false);
  const hasApproval = !!proposal.data?.approval;

  // 核可後等重抓的資料畫出核可紀錄，再把焦點移過去（決策、核可後焦點到紀錄，a11y-report §6）
  useEffect(() => {
    if (focusRecord && hasApproval) {
      document.getElementById("approval-record")?.focus();
      setFocusRecord(false);
    }
  }, [focusRecord, hasApproval]);

  if (proposal.error instanceof ApiError && proposal.error.isNoAccess) {
    return (
      <>
        <h1>{C.detailTitle(0, "")}</h1>
        <NoAccess />
      </>
    );
  }

  const p = proposal.data;
  const issue = issues.data?.find((i) => i.id === p?.issue_ref.id);
  const linked = (evidence.data ?? []).filter((e) => p?.evidence_ids.some((r) => r.id === e.id));
  const title = p ? C.detailTitle(p.version, issue?.title ?? p.issue_ref.id) : C.detailTitle(0, "…");

  async function onApprove() {
    if (!p || approve.isPending) return;
    setStale(false);
    try {
      const out = await approve.mutateAsync({ proposal: p, idempotencyKey: key });
      const msg = C.approved(out.version);
      setFlash(msg);
      announce(msg);
      renewKey();
      setFocusRecord(true);
    } catch (err) {
      if (err instanceof ApiError && err.code === "stale_version") {
        setStale(true);
        window.setTimeout(() => document.getElementById("view-latest")?.focus(), 0);
      }
    }
  }

  const otherErr =
    approve.error instanceof ApiError && approve.error.code !== "stale_version" ? approve.error.message : null;

  return (
    <>
      <p>
        <Link to={`/projects/${pid}/redesign`}>{C.back}</Link>
      </p>
      <div className="row">
        <h1>{title}</h1>
        {p && <span className={`tag ${p.status === "approved" ? "ok" : "warn"}`}>{COPY.approval[p.status]}</span>}
      </div>
      {proposal.isLoading && <LoadingRows label={title} rows={2} />}
      {proposal.error && <QueryError error={proposal.error} onRetry={() => proposal.refetch()} />}
      {flash && <div className="banner ok">{flash}</div>}
      {stale && (
        <div className="banner err" role="alert">
          {C.staleGeneric}{" "}
          <button
            type="button"
            id="view-latest"
            onClick={() => {
              setStale(false);
              renewKey();
              proposal.refetch();
            }}
          >
            {C.viewLatest}
          </button>
        </div>
      )}
      {otherErr && (
        <div className="banner err" role="alert">
          {otherErr}
        </div>
      )}
      {p && (
        <>
          <dl className="meta card">
            <dt>{C.version}</dt>
            <dd>
              v{p.version}（{p.created_by}・{formatTime(p.created_at)}）
            </dd>
            <dt>{C.issue}</dt>
            <dd>{issue ? `${issue.title}（判定：${COPY.verdict[issue.verdict]}）` : p.issue_ref.id}</dd>
            <dt>{C.change}</dt>
            <dd>{p.change_summary}</dd>
            <dt>{C.expect}</dt>
            <dd>{p.expected_improvement}</dd>
            <dt>{C.newProto}</dt>
            <dd>
              {proto.data ? (
                <>
                  {proto.data.label}（{p.new_prototype_version_ref.id} v{p.new_prototype_version_ref.version}）{" "}
                  <a href={proto.data.url}>{proto.data.url}</a>
                </>
              ) : (
                `${p.new_prototype_version_ref.id} v${p.new_prototype_version_ref.version}`
              )}
            </dd>
            <dt>{C.retest}</dt>
            <dd>{p.retest_ready ? C.retestYes : C.retestNo}</dd>
          </dl>
          <h2>{C.evidence}</h2>
          {linked.map((e) => (
            <HumanEvidenceCard key={e.id} evidence={e} />
          ))}
          {p.approval ? (
            <div className="card" id="approval-record" tabIndex={-1} style={{ border: "2px solid var(--human-line)" }}>
              <h2 style={{ marginTop: 0 }}>{C.approvalRecord}</h2>
              <dl className="meta">
                <dt>{C.approvedBy}</dt>
                <dd>{p.approval.decided_by}</dd>
                <dt>{C.approvedAt}</dt>
                <dd>{formatTime(p.approval.decided_at)}</dd>
                <dt>{C.target}</dt>
                <dd>
                  方案 v{p.approval.target_ref.version}（{p.approval.target_ref.id}）
                </dd>
                <dt>{C.outcome}</dt>
                <dd>{C.outcomeWord[p.approval.outcome] ?? p.approval.outcome}</dd>
              </dl>
              {p.status === "approved" && <p style={{ marginBottom: 0 }}>{C.notImproved}</p>}
            </div>
          ) : (
            <section className="decision" id="approve-area" tabIndex={-1} aria-labelledby="decide-label">
              <h2 id="decide-label" className="decision-label">
                {C.waiting}
              </h2>
              <div className="actions">
                <button type="button" className="primary" onClick={onApprove} disabled={approve.isPending}>
                  {approve.isPending ? C.approving : C.approve(p.version)}
                </button>
              </div>
              <p className="hint">{C.approver(account)}</p>
            </section>
          )}
        </>
      )}
    </>
  );
}
