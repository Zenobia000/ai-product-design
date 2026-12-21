/** T3 判定面板（tria-prec-screens-spec §4 T3；FR-TRIA-05、06、07、09）。
 *  判定依據只列真人證據；AI 觀察折疊在「參考」區。判定人＝目前帳號，紀錄讀 created_by／created_at。
 *  支持需先連結真人證據（反駁、證據不足不需要；使用者 2026-12-21 決定）。 */
import { useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router-dom";
import { ApiError } from "../../../api/errors";
import type { JudgedVerdict, Ref } from "../../../api/manual";
import { useAccount } from "../../../app/AccountProvider";
import { useAnnounce } from "../../../shared/announce";
import { AiObservationCard, HumanEvidenceCard } from "../../../shared/components/Evidence";
import { LoadingRows, NoAccess, QueryError } from "../../../shared/components/Feedback";
import { COPY } from "../../../shared/copy";
import { formatTime } from "../../../shared/time";
import { useIdempotencyKey } from "../../../shared/useIdempotencyKey";
import { TRIA_COPY as C } from "../copy";
import { useHumanEvidence, useIssue, useJudge } from "../queries";

const VERDICTS: JudgedVerdict[] = ["supported", "refuted", "insufficient"];

export function T3JudgmentPage() {
  const { pid = "", issueId = "" } = useParams();
  const issue = useIssue(pid, issueId);
  const evidence = useHumanEvidence(pid);
  const judge = useJudge(pid);
  const { account } = useAccount();
  const { announce } = useAnnounce();
  const navigate = useNavigate();
  const location = useLocation();
  const [key] = useIdempotencyKey();
  const [verdict, setVerdict] = useState<JudgedVerdict | null>(null);
  const [reason, setReason] = useState("");
  const [excluded, setExcluded] = useState<Set<string>>(new Set());
  const [error, setError] = useState<string | null>(null);
  const [reasonInvalid, setReasonInvalid] = useState(false);

  if (issue.error instanceof ApiError && issue.error.isNoAccess) {
    return (
      <>
        <h1>{C.judgeTitle("")}</h1>
        <NoAccess />
      </>
    );
  }

  const linked = (evidence.data ?? []).filter((e) => issue.data?.evidence_ids?.some((r) => r.id === e.id));
  const chosen: Ref[] = linked.filter((e) => !excluded.has(e.id)).map((e) => ({ id: e.id, version: e.version }));

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (!issue.data || judge.isPending) return;
    setReasonInvalid(false);
    if (!verdict) {
      setError(C.needVerdict);
      document.querySelector<HTMLInputElement>('input[name="verdict"]')?.focus();
      return;
    }
    if (verdict === "supported" && chosen.length === 0) {
      setError(C.needHuman);
      return;
    }
    if (!reason.trim()) {
      setError(C.needReason);
      setReasonInvalid(true);
      document.getElementById("j-reason")?.focus();
      return;
    }
    setError(null);
    try {
      await judge.mutateAsync({ issue: issue.data, verdict, reason: reason.trim(), evidenceIds: chosen, idempotencyKey: key });
      const msg = C.judged(issue.data.title, COPY.verdict[verdict]);
      announce(msg);
      navigate(`/projects/${pid}/evidence`, { state: { flash: msg } });
    } catch (err) {
      if (err instanceof ApiError && err.code === "human_evidence_required") setError(C.needHuman);
      else if (err instanceof ApiError && err.param.includes("reason")) {
        setError(C.needReason);
        setReasonInvalid(true);
      } else setError(err instanceof ApiError ? err.message : COPY.unknownError);
    }
  }

  const title = issue.data ? C.judgeTitle(issue.data.title) : C.judgeTitle("…");
  const latest = issue.data?.latest_judgment;

  return (
    <>
      <p>
        <Link to={`/projects/${pid}/evidence`}>{C.back}</Link>
      </p>
      <h1>{title}</h1>
      {(issue.isLoading || evidence.isLoading) && <LoadingRows label={title} rows={2} />}
      {issue.error && <QueryError error={issue.error} onRetry={() => issue.refetch()} />}
      {latest && (
        <div className="card">
          <strong>{C.latest}：</strong>
          {COPY.verdict[latest.verdict]}｜{C.reasonLine(latest.reason)}｜{C.judgedBy(latest.created_by, formatTime(latest.created_at))}
        </div>
      )}
      {issue.data && (
        <form onSubmit={submit} noValidate>
          {error && (
            <div className="banner err" role="alert">
              {error}
            </div>
          )}
          <h2>{C.basis(linked.length)}</h2>
          {linked.length === 0 ? (
            <p className="muted">{C.noHuman}</p>
          ) : (
            <>
              <p className="hint">{C.basisHint}</p>
              {linked.map((e) => (
                <HumanEvidenceCard key={e.id} evidence={e}>
                  <label>
                    <input
                      type="checkbox"
                      checked={!excluded.has(e.id)}
                      onChange={(ev) =>
                        setExcluded((s) => {
                          const n = new Set(s);
                          if (ev.target.checked) n.delete(e.id);
                          else n.add(e.id);
                          return n;
                        })
                      }
                    />{" "}
                    作為這次判定的依據<span className="sr-only">：{e.content}</span>
                  </label>
                </HumanEvidenceCard>
              ))}
            </>
          )}
          {issue.data.origin === "ai_observation" && (
            <details open={location.hash === `#ai-${issue.data.id}` || undefined}>
              <summary>{C.aiRef}</summary>
              <AiObservationCard issue={issue.data} />
            </details>
          )}
          <section className="decision" id="judge-area" tabIndex={-1} aria-labelledby="judge-label">
          <h2 id="judge-label" className="decision-label">
            {C.waiting}
          </h2>
          <fieldset>
            <legend style={{ fontWeight: 600 }}>{C.verdictLegend}</legend>
            {VERDICTS.map((vv) => (
              <label key={vv} style={{ marginRight: 16 }}>
                <input type="radio" name="verdict" value={vv} checked={verdict === vv} onChange={() => setVerdict(vv)} />{" "}
                {COPY.verdict[vv]}
              </label>
            ))}
          </fieldset>
          <div className="field">
            <label htmlFor="j-reason">{C.reason}</label>
            <textarea
              id="j-reason"
              value={reason}
              aria-invalid={reasonInvalid || undefined}
              onChange={(e) => setReason(e.target.value)}
            />
          </div>
          <p className="muted">{C.judgeBy(account)}</p>
          <div className="actions">
            <button type="submit" className="primary" disabled={judge.isPending}>
              {judge.isPending ? C.submitting : C.submit}
            </button>
          </div>
          </section>
        </form>
      )}
    </>
  );
}
