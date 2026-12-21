/** T2 登錄真人證據（tria-prec-screens-spec §4 T2；FR-TRIA-01~04、10）。
 *  必填缺漏：欄位旁文字＋頂部摘要（role=alert）、焦點移到第一個錯誤欄位、內容保留。
 *  後端回 422 時以 param 對回欄位。 */
import { useState, type FormEvent } from "react";
import { ApiError } from "../../../api/errors";
import type { IssueOut, Ref } from "../../../api/manual";
import { Dialog } from "../../../shared/components/Dialog";
import { useIdempotencyKey } from "../../../shared/useIdempotencyKey";
import { CONSENT_OPTIONS, TRIA_COPY as C } from "../copy";
import { usePlanOptions, useRegisterEvidence, useReviewers, useRounds } from "../queries";

type Field = "content" | "question_or_task_ref" | "round_ref" | "consent_scope" | "reviewer_id";
const LABEL: Record<Field, string> = {
  content: C.content,
  question_or_task_ref: C.plan,
  round_ref: C.round,
  consent_scope: C.consent,
  reviewer_id: C.reviewer,
};
const FIELD_ID: Record<Field, string> = {
  content: "ev-content",
  question_or_task_ref: "ev-plan",
  round_ref: "ev-round",
  consent_scope: "ev-consent",
  reviewer_id: "ev-reviewer",
};
const ORDER: Field[] = ["content", "question_or_task_ref", "round_ref", "consent_scope", "reviewer_id"];

const refKey = (r: Ref) => `${r.id}@${r.version}`;
const parseRef = (k: string): Ref | null => {
  if (!k) return null;
  const [id, v] = k.split("@");
  return { id, version: Number(v) };
};

export function RegisterEvidenceDialog({
  projectId,
  issues,
  onClose,
  onSaved,
}: {
  projectId: string;
  issues: IssueOut[];
  onClose: () => void;
  onSaved: () => void;
}) {
  const plans = usePlanOptions(projectId);
  const rounds = useRounds(projectId);
  const reviewers = useReviewers();
  const register = useRegisterEvidence(projectId);
  const [key] = useIdempotencyKey();
  const [v, setV] = useState({ content: "", plan: "", round: "", consent: "", reviewer: "", version: "" });
  const [links, setLinks] = useState<Set<string>>(new Set());
  const [errors, setErrors] = useState<Field[]>([]);

  const round = rounds.data?.find((r) => refKey(r) === v.round);
  const versionOptions = round?.prototype_version_ref ? [round.prototype_version_ref] : [];

  function set<K extends keyof typeof v>(k: K, value: string) {
    setV((s) => ({ ...s, [k]: value }));
    if (k === "round") {
      // 產品版本預設跟著輪次所測的原型版本（FR-TRIA-04：有版本時記錄對應版本）
      const r = rounds.data?.find((x) => refKey(x) === value);
      // 研究問題或任務預設帶入該輪次的測試計畫（1→100 輪次必有 test_plan_ref；使用者仍可改）
      setV((s) => ({
        ...s,
        round: value,
        version: r?.prototype_version_ref ? refKey(r.prototype_version_ref) : "",
        plan: s.plan || (r?.test_plan_ref ? refKey(r.test_plan_ref) : ""),
      }));
    }
  }

  function localMissing(): Field[] {
    const m: Field[] = [];
    if (!v.content.trim()) m.push("content");
    if (!v.plan) m.push("question_or_task_ref");
    if (!v.round) m.push("round_ref");
    if (!v.consent) m.push("consent_scope");
    if (!v.reviewer) m.push("reviewer_id");
    return m;
  }

  function focusFirst(fs: Field[]) {
    const first = ORDER.find((f) => fs.includes(f));
    if (first) window.setTimeout(() => document.getElementById(FIELD_ID[first])?.focus(), 0);
  }

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (register.isPending) return;
    const missing = localMissing();
    setErrors(missing);
    if (missing.length) {
      focusFirst(missing);
      return;
    }
    try {
      await register.mutateAsync({
        evidence: {
          content: v.content.trim(),
          question_or_task_ref: parseRef(v.plan),
          round_ref: parseRef(v.round),
          consent_scope: v.consent,
          reviewer_id: v.reviewer,
          prototype_version_ref: parseRef(v.version),
          privacy_status: "sanitized",
        },
        linkIssues: issues.filter((i) => links.has(i.id)),
        idempotencyKey: key,
      });
      onSaved();
    } catch (err) {
      if (err instanceof ApiError && err.code === "validation_failed") {
        const fs = err.param.filter((p): p is Field => p in LABEL);
        setErrors(fs);
        focusFirst(fs);
      }
    }
  }

  const apiErr = register.error instanceof ApiError && register.error.code !== "validation_failed" ? register.error : null;
  const errId = (f: Field) => `${FIELD_ID[f]}-err`;
  const invalid = (f: Field) => errors.includes(f);
  const describe = (f: Field, extra?: string) => [extra, invalid(f) ? errId(f) : null].filter(Boolean).join(" ") || undefined;
  const fieldError = (f: Field) =>
    invalid(f) ? (
      <span className="errtxt" id={errId(f)}>
        {C.required(LABEL[f])}
      </span>
    ) : null;

  return (
    <Dialog title={C.dialogTitle} onClose={onClose} initialFocusId="ev-content">
      <form onSubmit={submit} noValidate>
        {errors.length > 0 && (
          <div className="banner err" role="alert">
            {C.missing(ORDER.filter((f) => errors.includes(f)).map((f) => LABEL[f]).join("、"))}
          </div>
        )}
        {apiErr && (
          <div className="banner err" role="alert">
            {C.saveFailed(apiErr.message)}
          </div>
        )}
        <div className="field">
          <label htmlFor="ev-content">{LABEL.content}</label>
          <textarea
            id="ev-content"
            value={v.content}
            aria-invalid={invalid("content") || undefined}
            aria-describedby={describe("content")}
            onChange={(e) => set("content", e.target.value)}
          />
          {fieldError("content")}
        </div>
        <div className="field">
          <label htmlFor="ev-plan">{LABEL.question_or_task_ref}</label>
          <select
            id="ev-plan"
            value={v.plan}
            aria-invalid={invalid("question_or_task_ref") || undefined}
            aria-describedby={describe("question_or_task_ref")}
            onChange={(e) => set("plan", e.target.value)}
          >
            <option value="">{C.choose}</option>
            {plans.data?.map((p) => (
              <option key={p.id} value={refKey(p)}>
                測試計畫 v{p.version}（{p.created_by}，{p.completeness === "complete" ? "完整" : "草稿"}）
              </option>
            ))}
          </select>
          {fieldError("question_or_task_ref")}
        </div>
        <div className="field">
          <label htmlFor="ev-round">{LABEL.round_ref}</label>
          <select
            id="ev-round"
            value={v.round}
            aria-invalid={invalid("round_ref") || undefined}
            aria-describedby={describe("round_ref", rounds.data?.length === 0 ? "ev-round-none" : undefined)}
            onChange={(e) => set("round", e.target.value)}
          >
            <option value="">{C.choose}</option>
            {rounds.data?.map((r) => (
              <option key={r.id} value={refKey(r)}>
                第 {r.round_no} 輪
              </option>
            ))}
          </select>
          {rounds.data?.length === 0 && (
            <span className="hint" id="ev-round-none">
              {C.noRounds}
            </span>
          )}
          {fieldError("round_ref")}
        </div>
        <div className="field">
          <label htmlFor="ev-consent">{LABEL.consent_scope}</label>
          <span className="hint" id="ev-consent-hint">
            {C.consentHint}
          </span>
          <select
            id="ev-consent"
            value={v.consent}
            aria-invalid={invalid("consent_scope") || undefined}
            aria-describedby={describe("consent_scope", "ev-consent-hint")}
            onChange={(e) => set("consent", e.target.value)}
          >
            <option value="">{C.choose}</option>
            {CONSENT_OPTIONS.map((o) => (
              <option key={o}>{o}</option>
            ))}
          </select>
          {fieldError("consent_scope")}
        </div>
        <div className="field">
          <label htmlFor="ev-reviewer">{LABEL.reviewer_id}</label>
          <select
            id="ev-reviewer"
            value={v.reviewer}
            aria-invalid={invalid("reviewer_id") || undefined}
            aria-describedby={describe("reviewer_id")}
            onChange={(e) => set("reviewer", e.target.value)}
          >
            <option value="">{C.choose}</option>
            {reviewers.data?.map((a) => (
              <option key={a.user_id}>{a.user_id}</option>
            ))}
          </select>
          {fieldError("reviewer_id")}
        </div>
        <div className="field">
          <label htmlFor="ev-version">{C.version}</label>
          <select id="ev-version" value={v.version} onChange={(e) => set("version", e.target.value)}>
            <option value="">{C.versionNone}</option>
            {versionOptions.map((r) => (
              <option key={refKey(r)} value={refKey(r)}>
                {r.id} v{r.version}
              </option>
            ))}
          </select>
        </div>
        <fieldset>
          <legend style={{ fontWeight: 600 }}>{C.links}</legend>
          {issues.map((i) => (
            <label key={i.id} style={{ display: "block" }}>
              <input
                type="checkbox"
                checked={links.has(i.id)}
                onChange={(e) =>
                  setLinks((s) => {
                    const n = new Set(s);
                    if (e.target.checked) n.add(i.id);
                    else n.delete(i.id);
                    return n;
                  })
                }
              />{" "}
              {i.title}
            </label>
          ))}
        </fieldset>
        <p className="hint">{C.privacy}</p>
        <div className="actions">
          <button type="submit" className="primary" disabled={register.isPending}>
            {register.isPending ? C.saving : C.save}
          </button>
          <button type="button" onClick={onClose}>
            {C.cancel}
          </button>
        </div>
      </form>
    </Dialog>
  );
}
