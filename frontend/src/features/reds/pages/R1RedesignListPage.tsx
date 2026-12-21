/** R1 改版方案入口（dirc-reds-screens-spec §5 R1；FR-REDS-01、03）。 */
import { Link, useParams } from "react-router-dom";
import { LoadingRows, NoAccess, QueryError } from "../../../shared/components/Feedback";
import { ProjectNav } from "../../../shared/components/ProjectNav";
import { COPY } from "../../../shared/copy";
import { useProjectName } from "../../../shared/useProjectName";
import { REDS_COPY as C } from "../copy";
import { useIssueList, useProposals } from "../queries";

export function R1RedesignListPage() {
  const { pid = "" } = useParams();
  const { name, missing } = useProjectName(pid);
  const issues = useIssueList(pid);
  const proposals = useProposals(pid);

  if (missing) {
    return (
      <>
        <h1>{C.listTitle("")}</h1>
        <NoAccess />
      </>
    );
  }

  return (
    <>
      <ProjectNav projectId={pid} />
      <h1>{C.listTitle(name)}</h1>
      <p className="muted">{C.listSub}</p>
      {(issues.isLoading || proposals.isLoading) && <LoadingRows label={C.colIssue} />}
      {issues.error && <QueryError error={issues.error} onRetry={() => issues.refetch()} />}
      {proposals.error && <QueryError error={proposals.error} onRetry={() => proposals.refetch()} />}
      {issues.data?.length === 0 && <p>{C.noIssues}</p>}
      {issues.data && issues.data.length > 0 && (
        <table className="data">
          <thead>
            <tr>
              <th scope="col">{C.colIssue}</th>
              <th scope="col">{C.colVerdict}</th>
              <th scope="col">{C.colReason}</th>
              <th scope="col">{C.colHuman}</th>
              <th scope="col">{C.colProposal}</th>
            </tr>
          </thead>
          <tbody>
            {issues.data.map((i) => {
              // 同一問題可能有多份方案：取最新建立的一份顯示狀態
              const p = proposals.data?.filter((x) => x.issue_ref.id === i.id).at(-1);
              let cell;
              if (i.verdict === "refuted") cell = <span className="muted">{C.refuted}</span>;
              else if (i.verdict === "insufficient") cell = <span className="muted">{C.insufficient}</span>;
              else if (i.verdict === "none") cell = <span className="muted">{C.none}</span>;
              else if (p)
                cell = (
                  <>
                    <span className={`tag ${p.status === "approved" ? "ok" : "warn"}`}>{COPY.approval[p.status]}</span>{" "}
                    <Link to={`/projects/${pid}/redesign/${p.id}`} aria-label={`${C.viewLink}：${i.title}`}>
                      {C.viewLink}
                    </Link>
                  </>
                );
              else
                cell = (
                  <Link to={`/projects/${pid}/redesign/new?issue=${i.id}`} aria-label={`${C.submitLink}：${i.title}`}>
                    {C.submitLink}
                  </Link>
                );
              return (
                <tr key={i.id}>
                  <td>{i.title}</td>
                  <td>
                    <span className={`tag ${i.verdict === "supported" ? "ok" : i.verdict === "none" ? "" : "warn"}`}>
                      {COPY.verdict[i.verdict]}
                    </span>
                  </td>
                  <td>{i.latest_judgment?.reason ?? "—"}</td>
                  <td>{i.human_evidence_count}</td>
                  <td>{cell}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      )}
    </>
  );
}
