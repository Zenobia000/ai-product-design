/** T1 證據判定總覽（tria-prec-screens-spec §4 T1；FR-TRIA-05、10，整輪狀態為 TRIA-2 外觀）。 */
import { useState } from "react";
import { Link, useLocation, useParams } from "react-router-dom";
import { useAnnounce } from "../../../app/AppShell";
import { HumanEvidenceCard } from "../../../shared/components/Evidence";
import { LoadingRows, NoAccess, QueryError } from "../../../shared/components/Feedback";
import { ProjectNav } from "../../../shared/components/ProjectNav";
import { COPY } from "../../../shared/copy";
import { formatTime } from "../../../shared/time";
import { useProjectName } from "../../../shared/useProjectName";
import { RegisterEvidenceDialog } from "../components/RegisterEvidenceDialog";
import { TRIA_COPY as C } from "../copy";
import { useHumanEvidence, useIssues } from "../queries";

export function T1EvidencePage() {
  const { pid = "" } = useParams();
  const { name, missing } = useProjectName(pid);
  const issues = useIssues(pid);
  const evidence = useHumanEvidence(pid);
  const [open, setOpen] = useState(false);
  const [flash, setFlash] = useState<string | null>((useLocation().state as { flash?: string } | null)?.flash ?? null);
  const { announce } = useAnnounce();

  if (missing) {
    return (
      <>
        <h1>{C.title("")}</h1>
        <NoAccess />
      </>
    );
  }

  const list = issues.data ?? [];
  const judged = list.filter((i) => i.verdict !== "none");
  const insufficient = list.filter((i) => i.verdict === "insufficient");
  const allJudged = list.length > 0 && judged.length === list.length;

  return (
    <>
      <ProjectNav projectId={pid} />
      <div className="row">
        <h1>{C.title(name)}</h1>
        <button type="button" className="primary" onClick={() => setOpen(true)}>
          {C.register}
        </button>
      </div>
      {issues.data && <p className="muted">{C.counts(list.length - judged.length, judged.length)}</p>}
      {allJudged && (
        <div className={`banner ${insufficient.length ? "warn" : "ok"}`} role="status">
          {insufficient.length ? C.roundPartial(insufficient.map((i) => i.title).join("、")) : C.roundDone}
        </div>
      )}
      {flash && <div className="banner ok">{flash}</div>}

      <h2>{C.issues}</h2>
      {issues.isLoading && <LoadingRows label={C.issues} />}
      {issues.error && <QueryError error={issues.error} onRetry={() => issues.refetch()} />}
      {issues.data && list.length === 0 && (
        <div className="card">
          <p>{C.noIssues}</p>
        </div>
      )}
      {list.length > 0 && (
        <table className="data">
          <thead>
            <tr>
              <th scope="col">{C.colIssue}</th>
              <th scope="col">{C.colSource}</th>
              <th scope="col">{C.colHuman}</th>
              <th scope="col">{C.colAi}</th>
              <th scope="col">{C.colStatus}</th>
              <th scope="col">
                <span className="sr-only">{C.colAction}</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {list.map((i) => {
              const j = i.latest_judgment;
              return (
                <tr key={i.id}>
                  <td>{i.title}</td>
                  <td>{i.origin === "human" ? COPY.source.humanFound : COPY.source.aiPrecheck}</td>
                  <td>
                    {i.human_evidence_count}
                    {i.human_evidence_count === 0 && <span className="hint">{C.noHuman}</span>}
                  </td>
                  <td>{i.origin === "ai_observation" ? 1 : 0}</td>
                  <td>
                    <span className={`tag ${i.verdict === "none" ? "" : i.verdict === "insufficient" ? "warn" : "ok"}`}>
                      {COPY.verdict[i.verdict]}
                    </span>
                    {j && (
                      <span className="hint">
                        {C.reasonLine(j.reason)}
                        <br />
                        {C.judgedBy(j.created_by, formatTime(j.created_at))}
                      </span>
                    )}
                  </td>
                  <td>
                    <Link to={`/projects/${pid}/evidence/issues/${i.id}`} aria-label={`${C.judge}：${i.title}`}>
                      {C.judge}
                    </Link>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      )}

      <h2>{C.evidenceTitle(evidence.data?.length ?? 0)}</h2>
      {evidence.error && <QueryError error={evidence.error} onRetry={() => evidence.refetch()} />}
      {evidence.data?.length === 0 && <p className="muted">{C.noEvidence}</p>}
      {evidence.data?.map((e) => (
        <HumanEvidenceCard key={e.id} evidence={e}>
          <p className="hint" style={{ marginBottom: 0 }}>
            連結問題：
            {list
              .filter((i) => i.evidence_ids?.some((r) => r.id === e.id))
              .map((i) => i.title)
              .join("、") || "無"}
          </p>
        </HumanEvidenceCard>
      ))}

      {open && (
        <RegisterEvidenceDialog
          projectId={pid}
          issues={list}
          onClose={() => setOpen(false)}
          onSaved={() => {
            setOpen(false);
            setFlash(C.saved);
            announce(C.saved);
          }}
        />
      )}
    </>
  );
}
