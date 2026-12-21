/** R2 提交改版方案（dirc-reds-screens-spec §5 R2；FR-REDS-01、02、03）。不含 AI 草擬（REDS-2）。
 *  缺必填只擋提交、不存草稿（PM 暫定 2026-12-21）。新版原型送出後走 CORE 原型版本登錄。 */
import { useState, type FormEvent } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";
import { ApiError } from "../../../api/errors";
import { useAccount } from "../../../app/AccountProvider";
import { useAnnounce } from "../../../app/AppShell";
import { HumanEvidenceCard } from "../../../shared/components/Evidence";
import { LoadingRows, NoAccess } from "../../../shared/components/Feedback";
import { ProjectNav } from "../../../shared/components/ProjectNav";
import { COPY } from "../../../shared/copy";
import { useIdempotencyKey } from "../../../shared/useIdempotencyKey";
import { REDS_COPY as C } from "../copy";
import { useEvidenceList, useIssueList, useSubmitProposal } from "../queries";

type Field = "change_summary" | "expected_improvement" | "new_prototype.label" | "new_prototype.url";
const FIELDS: { f: Field; id: string; label: string }[] = [
  { f: "change_summary", id: "p-change", label: C.change },
  { f: "expected_improvement", id: "p-expect", label: C.expect },
  { f: "new_prototype.label", id: "p-proto-label", label: C.protoLabel },
  { f: "new_prototype.url", id: "p-proto-url", label: C.protoUrl },
];

export function R2NewProposalPage() {
  const { pid = "" } = useParams();
  const [search] = useSearchParams();
  const issueId = search.get("issue") ?? "";
  const issues = useIssueList(pid);
  const evidence = useEvidenceList(pid);
  const submit = useSubmitProposal(pid);
  const { account } = useAccount();
  const { announce } = useAnnounce();
  const navigate = useNavigate();
  const [key] = useIdempotencyKey();
  const [v, setV] = useState<Record<Field, string>>({
    change_summary: "",
    expected_improvement: "",
    "new_prototype.label": "",
    "new_prototype.url": "",
  });
  const [errors, setErrors] = useState<Field[]>([]);

  const issue = issues.data?.find((i) => i.id === issueId);
  if (issues.error instanceof ApiError && issues.error.isNoAccess) {
    return (
      <>
        <h1>{C.formTitle("")}</h1>
        <NoAccess />
      </>
    );
  }

  const linked = (evidence.data ?? []).filter((e) => issue?.evidence_ids?.some((r) => r.id === e.id));

  function focusFirst(fs: Field[]) {
    const first = FIELDS.find((x) => fs.includes(x.f));
    if (first) window.setTimeout(() => document.getElementById(first.id)?.focus(), 0);
  }

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    if (submit.isPending || !issue) return;
    const missing = FIELDS.filter((x) => !v[x.f].trim()).map((x) => x.f);
    setErrors(missing);
    if (missing.length) {
      focusFirst(missing);
      return;
    }
    try {
      const p = await submit.mutateAsync({
        issueId,
        idempotencyKey: key,
        body: {
          change_summary: v.change_summary.trim(),
          expected_improvement: v.expected_improvement.trim(),
          new_prototype: { label: v["new_prototype.label"].trim(), url: v["new_prototype.url"].trim() },
        },
      });
      const msg = C.submitted(p.version);
      announce(msg);
      navigate(`/projects/${pid}/redesign/${p.id}`, { state: { flash: msg } });
    } catch (err) {
      if (err instanceof ApiError && err.code === "validation_failed") {
        const fs = err.param.filter((x): x is Field => FIELDS.some((y) => y.f === x));
        setErrors(fs);
        focusFirst(fs);
      }
    }
  }

  const apiErr = submit.error instanceof ApiError && submit.error.code !== "validation_failed" ? submit.error : null;
  const title = issue ? C.formTitle(issue.title) : C.formTitle("…");

  return (
    <>
      <ProjectNav projectId={pid} />
      <p>
        <Link to={`/projects/${pid}/redesign`}>{C.back}</Link>
      </p>
      <h1>{title}</h1>
      {issues.isLoading && <LoadingRows label={title} rows={2} />}
      {issues.data && !issue && <NoAccess />}
      {issue && (
        <form onSubmit={onSubmit} noValidate>
          {errors.length > 0 && (
            <div className="banner err" role="alert">
              {C.missing(FIELDS.filter((x) => errors.includes(x.f)).map((x) => x.label).join("、"))}
            </div>
          )}
          {apiErr && (
            <div className="banner err" role="alert">
              {C.submitFailed(apiErr.message)}
            </div>
          )}
          <dl className="meta">
            <dt>{C.issue}</dt>
            <dd>
              {issue.title}（判定：{COPY.verdict[issue.verdict]}）
            </dd>
          </dl>
          <h2>{C.evidence}</h2>
          {linked.map((e) => (
            <HumanEvidenceCard key={e.id} evidence={e} />
          ))}
          {FIELDS.slice(0, 2).map((x) => (
            <div className="field" key={x.f}>
              <label htmlFor={x.id}>{x.label}</label>
              <textarea
                id={x.id}
                value={v[x.f]}
                aria-invalid={errors.includes(x.f) || undefined}
                aria-describedby={errors.includes(x.f) ? `${x.id}-err` : undefined}
                onChange={(e) => setV((s) => ({ ...s, [x.f]: e.target.value }))}
              />
              {errors.includes(x.f) && (
                <span className="errtxt" id={`${x.id}-err`}>
                  {C.required(x.label)}
                </span>
              )}
            </div>
          ))}
          <fieldset className="field">
            <legend>{C.newProto}</legend>
            <span className="hint" id="p-proto-hint">
              {C.protoHint}
            </span>
            {FIELDS.slice(2).map((x) => (
              <div key={x.f} style={{ marginTop: 8 }}>
                <label htmlFor={x.id}>{x.label}</label>
                <input
                  id={x.id}
                  type={x.f === "new_prototype.url" ? "url" : "text"}
                  value={v[x.f]}
                  aria-invalid={errors.includes(x.f) || undefined}
                  aria-describedby={["p-proto-hint", errors.includes(x.f) ? `${x.id}-err` : ""].filter(Boolean).join(" ")}
                  onChange={(e) => setV((s) => ({ ...s, [x.f]: e.target.value }))}
                />
                {errors.includes(x.f) && (
                  <span className="errtxt" id={`${x.id}-err`}>
                    {C.required(x.label)}
                  </span>
                )}
              </div>
            ))}
          </fieldset>
          <p className="muted">{C.submitter(account)}</p>
          <div className="actions">
            <button type="submit" className="primary" disabled={submit.isPending}>
              {submit.isPending ? C.submitting : C.submit}
            </button>
          </div>
        </form>
      )}
    </>
  );
}
