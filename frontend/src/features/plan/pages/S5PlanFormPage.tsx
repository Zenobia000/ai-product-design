/** S5 1→100 測試計畫表單（entry-screens-spec §3 S5；PLAN 草案 §3.1；FR-PLAN-01、03）。
 *  - 七欄；核心任務是清單（core_tasks: list<text>）。
 *  - 右側完成度清單即時顯示已填／缺漏；缺項仍可儲存（草稿）。
 *  - 送出中停用按鈕；冪等鍵在表單開啟時產生，重試沿用（連點兩下只產生一份）。
 *  - 失敗保留輸入，錯誤以 role="alert" 播報。 */
import { useState, type FormEvent } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { ApiError } from "../../../api/errors";
import { PLAN_FIELDS, type PlanField } from "../../../api/manual";
import { useAnnounce } from "../../../shared/announce";
import { NoAccess } from "../../../shared/components/Feedback";
import { useIdempotencyKey } from "../../../shared/useIdempotencyKey";
import { useProject } from "../../project/queries";
import { FIELD_HINT, FIELD_LABEL, PLAN_COPY as C } from "../copy";
import { usePrototypeOptions, useSavePlan } from "../queries";
import styles from "./plan.module.css";

type TextField = "target_segment" | "research_question" | "sample_criteria" | "success_criteria" | "retest_threshold";
const TEXT_FIELDS: TextField[] = ["target_segment", "research_question", "sample_criteria", "success_criteria", "retest_threshold"];

interface FormState {
  text: Record<TextField, string>;
  /** "" 未選／"new" 登錄新的原型版本／"id@version" 既有版本 */
  protoChoice: string;
  protoLabel: string;
  protoUrl: string;
  tasks: string[];
}

const NEW_PROTO = "new";

const blank = (s: string) => s.trim() === "";

export function filledMap(f: FormState): Record<PlanField, boolean> {
  return {
    target_segment: !blank(f.text.target_segment),
    research_question: !blank(f.text.research_question),
    prototype_version_ref:
      f.protoChoice === NEW_PROTO ? !blank(f.protoLabel) && !blank(f.protoUrl) : f.protoChoice !== "",
    core_tasks: f.tasks.some((t) => !blank(t)),
    sample_criteria: !blank(f.text.sample_criteria),
    success_criteria: !blank(f.text.success_criteria),
    retest_threshold: !blank(f.text.retest_threshold),
  };
}

export function S5PlanFormPage() {
  const { pid = "" } = useParams();
  const { project, isLoading } = useProject(pid);
  const navigate = useNavigate();
  const { announce } = useAnnounce();
  const save = useSavePlan(pid);
  const [planKey] = useIdempotencyKey();
  const [prototypeKey] = useIdempotencyKey();
  const [form, setForm] = useState<FormState>({
    text: { target_segment: "", research_question: "", sample_criteria: "", success_criteria: "", retest_threshold: "" },
    protoChoice: "",
    protoLabel: "",
    protoUrl: "",
    tasks: [""],
  });
  const protoOptions = usePrototypeOptions(pid);
  const [protoError, setProtoError] = useState(false);
  const filled = filledMap(form);
  const title = project ? C.formTitle(project.name) : C.formTitle("…");

  if (!isLoading && !project) {
    return (
      <>
        <h1>{C.formTitle("")}</h1>
        <NoAccess />
      </>
    );
  }

  function setText(k: TextField, v: string) {
    setForm((f) => ({ ...f, text: { ...f.text, [k]: v } }));
  }
  function setTask(i: number, v: string) {
    setForm((f) => ({ ...f, tasks: f.tasks.map((t, j) => (j === i ? v : t)) }));
  }
  function addTask() {
    setForm((f) => ({ ...f, tasks: [...f.tasks, ""] }));
    // 新增後焦點移到新的一筆（a11y-report §6）
    window.setTimeout(() => document.getElementById(`task-${form.tasks.length}`)?.focus(), 0);
  }
  function removeTask(i: number) {
    setForm((f) => ({ ...f, tasks: f.tasks.length > 1 ? f.tasks.filter((_, j) => j !== i) : [""] }));
    window.setTimeout(() => document.getElementById(`task-${Math.max(0, i - 1)}`)?.focus(), 0);
  }

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (save.isPending) return;
    const half = form.protoChoice === NEW_PROTO && (blank(form.protoLabel) || blank(form.protoUrl));
    setProtoError(half);
    if (half) {
      document.getElementById(blank(form.protoLabel) ? "proto-label" : "proto-url")?.focus();
      return;
    }
    try {
      const { plan } = await save.mutateAsync({
        plan: {
          target_segment: form.text.target_segment,
          research_question: form.text.research_question,
          core_tasks: form.tasks.map((t) => t.trim()).filter(Boolean),
          sample_criteria: form.text.sample_criteria,
          success_criteria: form.text.success_criteria,
          retest_threshold: form.text.retest_threshold,
        },
        prototype: form.protoChoice === NEW_PROTO ? { label: form.protoLabel.trim(), url: form.protoUrl.trim() } : null,
        prototypeRef:
          form.protoChoice && form.protoChoice !== NEW_PROTO
            ? { id: form.protoChoice.split("@")[0], version: Number(form.protoChoice.split("@")[1]) }
            : null,
        planKey,
        prototypeKey,
      });
      const msg = plan.completeness === "complete" ? C.savedComplete : C.savedDraft(plan.missing_fields.length);
      announce(msg);
      navigate(`/projects/${pid}/plan/view?plan=${plan.id}`, { state: { flash: msg } });
    } catch {
      document.getElementById("save-error")?.focus();
    }
  }

  const err = save.error instanceof ApiError ? save.error : save.error ? new ApiError(0, "unknown", "發生錯誤") : null;
  const errParam = new Set(err?.param ?? []);

  return (
    <>
      <p>
        <Link to="/projects">{C.back}</Link>
      </p>
      <h1>{title}</h1>
      {err && (
        <div className="banner err" role="alert" id="save-error" tabIndex={-1}>
          {C.saveFailed(err.message)}
        </div>
      )}
      <div className={styles.layout}>
        <form onSubmit={submit} noValidate aria-describedby={err ? "save-error" : undefined}>
          {(["target_segment", "research_question"] as const).map((k) => (
            <TextArea key={k} name={k} value={form.text[k]} onChange={setText} invalid={errParam.has(k)} />
          ))}

          <div className="field">
            <label htmlFor="proto-select">{FIELD_LABEL.prototype_version_ref}</label>
            <span className="hint" id="hint-proto">
              {FIELD_HINT.prototype_version_ref}
            </span>
            <select
              id="proto-select"
              value={form.protoChoice}
              aria-describedby="hint-proto"
              onChange={(e) => setForm((f) => ({ ...f, protoChoice: e.target.value }))}
            >
              <option value="">{C.protoChoose}</option>
              {protoOptions.data?.map((o) => (
                <option key={`${o.ref.id}@${o.ref.version}`} value={`${o.ref.id}@${o.ref.version}`}>
                  {o.label}
                </option>
              ))}
              <option value={NEW_PROTO}>{C.protoNew}</option>
            </select>
            {protoOptions.data?.length === 0 && <span className="hint">{C.protoNone}</span>}
            {form.protoChoice === NEW_PROTO && (
              <fieldset className={styles.protoRow} style={{ marginTop: 8 }}>
                <legend className="sr-only">{C.protoNew}</legend>
                <div>
                  <label htmlFor="proto-label">{C.protoLabel}</label>
                  <input
                    id="proto-label"
                    type="text"
                    value={form.protoLabel}
                    aria-describedby={protoError ? "proto-err" : undefined}
                    aria-invalid={protoError && blank(form.protoLabel) ? true : undefined}
                    onChange={(e) => setForm((f) => ({ ...f, protoLabel: e.target.value }))}
                  />
                </div>
                <div>
                  <label htmlFor="proto-url">{C.protoUrl}</label>
                  <input
                    id="proto-url"
                    type="url"
                    value={form.protoUrl}
                    aria-describedby={protoError ? "proto-err" : undefined}
                    aria-invalid={protoError && blank(form.protoUrl) ? true : undefined}
                    onChange={(e) => setForm((f) => ({ ...f, protoUrl: e.target.value }))}
                  />
                </div>
              </fieldset>
            )}
            {protoError && (
              <span className="errtxt" id="proto-err" role="alert">
                {C.protoHalf}
              </span>
            )}
          </div>

          <fieldset className="field">
            <legend>{FIELD_LABEL.core_tasks}</legend>
            <span className="hint" id="hint-tasks">
              {FIELD_HINT.core_tasks}
            </span>
            <ul className={styles.taskList}>
              {form.tasks.map((t, i) => (
                <li key={i}>
                  <input
                    id={`task-${i}`}
                    type="text"
                    value={t}
                    aria-label={C.taskLabel(i + 1)}
                    aria-describedby="hint-tasks"
                    onChange={(e) => setTask(i, e.target.value)}
                  />
                  <button type="button" onClick={() => removeTask(i)} aria-label={C.removeTask(i + 1)}>
                    刪除
                  </button>
                </li>
              ))}
            </ul>
            <button type="button" onClick={addTask}>
              {C.addTask}
            </button>
          </fieldset>

          {(["sample_criteria", "success_criteria", "retest_threshold"] as const).map((k) => (
            <TextArea key={k} name={k} value={form.text[k]} onChange={setText} invalid={errParam.has(k)} />
          ))}

          <div className="actions">
            <button type="submit" className="primary" disabled={save.isPending}>
              {save.isPending ? C.saving : C.save}
            </button>
          </div>
        </form>

        <aside className="card" aria-labelledby="progress-title">
          <h2 id="progress-title" className={styles.asideTitle}>
            {C.progressTitle}
          </h2>
          <ul className={styles.progress}>
            {PLAN_FIELDS.map((k) => (
              <li key={k}>
                <span>{FIELD_LABEL[k]}</span>
                <span className={`tag ${filled[k] ? "ok" : "warn"}`}>{filled[k] ? C.filled : C.missing}</span>
              </li>
            ))}
          </ul>
          <p className="hint">{C.draftOk}</p>
        </aside>
      </div>
    </>
  );
}

function TextArea({
  name,
  value,
  onChange,
  invalid,
}: {
  name: TextField;
  value: string;
  onChange: (k: TextField, v: string) => void;
  invalid: boolean;
}) {
  const id = `f-${name}`;
  return (
    <div className="field">
      <label htmlFor={id}>{FIELD_LABEL[name]}</label>
      <span className="hint" id={`hint-${name}`}>
        {FIELD_HINT[name]}
      </span>
      <textarea
        id={id}
        value={value}
        aria-describedby={`hint-${name}`}
        aria-invalid={invalid || undefined}
        onChange={(e) => onChange(name, e.target.value)}
      />
    </div>
  );
}

export { TEXT_FIELDS };
