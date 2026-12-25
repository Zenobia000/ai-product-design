/** P13 受測人設與測試計畫（mvp-screens.md §1.4）。 */
import { useState } from "react";
import { useNavigate, useParams } from "react-router";
import { ProjectShell } from "../../../app/ProjectShell";
import { ApiFailure } from "../../../shared/api/client";
import { useProject } from "../../../shared/api/queries";
import { BudgetPausedCard, Button, ConfirmDialog, DecisionCard, Dialog, EmptyState, LinkButton, Notice, ProgressCard, Skeleton, Tag, TextArea, reasonText, ClosedNotice, useClosed } from "../../../shared/ui";
import { usd } from "../../../shared/time";
import { groundedLabel, LEVEL, strategyText } from "../logic/labels";
import { blankPersona, PersonaDialog } from "./PersonaDialog";
import { blankTask, TaskDialog } from "./TaskDialog";
import { useTesting, type Kind, type Persona, type PersonaSet, type Task, type TestPlan } from "./queries";
import { PrototypeLink } from "../PrototypeLink";
import { RunActiveLink } from "../RunActiveLink";
import s from "./PersonasPage.module.css";

const MAX_PERSONAS = 8;
const MAX_TASKS = 5;
const NAME: Record<Kind, string> = { personas: "人設", plan: "計畫" };

const failureText = (error: unknown, what: string) => {
  if (!error) return undefined;
  if (!(error instanceof ApiFailure)) return "沒有收到結果，請先重新讀取";
  if (error.code === "version_conflict") return `這份${what}在其他地方改過了`;
  if (error.code === "run_active") return "已有一輪內測在跑";
  if (error.code === "personas_stale") return "先確認人設";
  if (error.code === "plan_stale") return "先確認計畫";
  return error.message;
};
const isConflict = (error: unknown) => error instanceof ApiFailure && error.code === "version_conflict";
const upsert = <T extends { id: string }>(list: T[], item: T) =>
  list.some((x) => x.id === item.id) ? list.map((x) => (x.id === item.id ? item : x)) : [...list, item];

type Editing = { kind: "persona"; value: Persona; isNew: boolean } | { kind: "task"; value: Task; isNew: boolean };
type Removing = { kind: "persona" | "task"; id: string; name: string };

export function PersonasPage() {
  const { pid = "" } = useParams();
  const navigate = useNavigate();
  const t = useTesting(pid);
  const closed = useClosed(pid);
  const [editing, setEditing] = useState<Editing>();
  const [removing, setRemoving] = useState<Removing>();
  const [regenerating, setRegenerating] = useState<Kind>();
  const personas = t.personas.data;
  const plan = t.plan.data;
  const people = personas?.personas ?? [];
  const tasks = plan?.tasks ?? [];

  // 0→1 的原型還沒做好（不在等試用）時後端不讓產生，一開始就停用。
  const notReady = t.flow.data?.blockers.find((b) => b.code === "prototype_not_ready")?.message;
  const reloadFromDialog = () => { t.reload(); setEditing(undefined); setRemoving(undefined); };
  const regenerate = (kind: Kind) => { t.generate.reset(); setRegenerating(kind); };
  const save = (kind: "persona" | "task", done: () => void) => ({
    persona: (value: Persona) => t.savePersonas.mutate(upsert(people, value), { onSuccess: done }),
    task: (value: Task) => t.savePlan.mutate(upsert(tasks, value), { onSuccess: done }),
  })[kind];

  return (
    <ProjectShell
      title="受測人設與測試計畫"
      actions={<PrototypeLink pid={pid} />}
      aside={closed ? <ClosedNotice />
        : notReady ? null
        : <Decision t={t} onStarted={(rid) => void navigate(`/projects/${pid}/testing/runs/${rid}`)} />}
    >
      {({ connection }) => (
        <>
          {/* 放在內容區：手機寬度時右欄排在最下面，看不到原因 */}
          {!closed && notReady && <Notice tone="warn" title={notReady} actions={<LinkButton to={`/projects/${pid}/discovery/prototype`} variant="primary">回原型頁</LinkButton>} />}
          <Document kind="personas" doc={personas} query={t.personas} t={t} connection={connection} empty="還沒有受測人設" closed={closed} notReady={Boolean(notReady)} onRegenerate={() => regenerate("personas")}>
            <ul className={s.cards}>
              {people.map((p) => (
                <li key={p.id} className={s.card}>
                  <div className={s.head}><h3>{p.name}</h3><Tag tone="ai">AI 推測</Tag></div>
                  <p className={s.meta}>{[p.age && `${p.age} 歲`, p.role].filter(Boolean).join("・")}</p>
                  <p>{p.goal}</p>
                  <p className={s.meta}>科技熟悉度{LEVEL[p.operation_experience]}・產品熟悉度{LEVEL[p.product_familiarity]}・耐心{LEVEL[p.exploration_patience]}</p>
                  <p>{p.strategy_summary}</p>
                  <details className={s.details}><summary>做事方式</summary><p>{strategyText(p.strategy)}</p></details>
                  <p className={s.meta}>{groundedLabel(p.grounded_in ?? [])}</p>
                  {!closed && (
                  <>
                  <div className={s.actions}>
                    <Button small onClick={() => { t.savePersonas.reset(); setEditing({ kind: "persona", value: p, isNew: false }); }}>改<span className="sr-only">「{p.name}」</span></Button>
                    <Button small variant="quiet" blockedReason={people.length <= 1} aria-describedby={people.length <= 1 ? `only-${p.id}` : undefined}
                      onClick={() => { t.savePersonas.reset(); setRemoving({ kind: "persona", id: p.id, name: p.name }); }}>刪除<span className="sr-only">「{p.name}」</span></Button>
                  </div>
                  {people.length <= 1 && <p className={s.meta} id={`only-${p.id}`}>至少要有 1 位</p>}
                  </>
                  )}
                </li>
              ))}
            </ul>
            {!closed && (
            <div className={s.actions}>
              <Button blockedReason={people.length >= MAX_PERSONAS && `最多 ${MAX_PERSONAS} 位`}
                onClick={() => { t.savePersonas.reset(); setEditing({ kind: "persona", value: blankPersona(), isNew: true }); }}>新增人設</Button>
            </div>
            )}
            {!!personas?.assumptions?.length && (
              <Notice tone="info" title="產生時的假設"><ul>{personas.assumptions.map((a) => <li key={a}>{a}</li>)}</ul></Notice>
            )}
          </Document>

          {personas && personas.status !== "none" && (
            <Document kind="plan" doc={plan} query={t.plan} t={t} connection={connection} empty="還沒有測試計畫" closed={closed} notReady={Boolean(notReady)} onRegenerate={() => regenerate("plan")}>
              {!!plan?.review_items?.length && (
                <Notice tone="warn" title="開始前請看一下"><ul>{plan.review_items.map((r) => <li key={r.task_id + r.message}>{r.message}</li>)}</ul></Notice>
              )}
              <ul className={s.tasks}>
                {tasks.map((task) => (
                  <li key={task.id} className={s.card}>
                    <h3>{task.name}</h3>
                    <p>{task.goal}</p>
                    <h4>成功條件</h4>
                    <ul>{task.success_criteria.map((c) => <li key={c.id}>{c.description}</li>)}</ul>
                    <p className={s.meta}>最多操作 {task.max_actions} 次・連續 {task.no_progress_limit} 次沒有進展就停</p>
                    {!closed && (
                    <>
                    <div className={s.actions}>
                      <Button small onClick={() => { t.savePlan.reset(); setEditing({ kind: "task", value: task, isNew: false }); }}>改<span className="sr-only">「{task.name}」</span></Button>
                      <Button small variant="quiet" blockedReason={tasks.length <= 1} aria-describedby={tasks.length <= 1 ? `only-${task.id}` : undefined}
                        onClick={() => { t.savePlan.reset(); setRemoving({ kind: "task", id: task.id, name: task.name }); }}>刪除<span className="sr-only">「{task.name}」</span></Button>
                    </div>
                    {tasks.length <= 1 && <p className={s.meta} id={`only-${task.id}`}>至少要有 1 個任務</p>}
                    </>
                    )}
                  </li>
                ))}
              </ul>
              {!closed && (
              <div className={s.actions}>
                <Button blockedReason={tasks.length >= MAX_TASKS && `最多 ${MAX_TASKS} 個任務`}
                  onClick={() => { t.savePlan.reset(); setEditing({ kind: "task", value: blankTask(), isNew: true }); }}>新增任務</Button>
              </div>
              )}
            </Document>
          )}

          {editing?.kind === "persona" && (
            <PersonaDialog title={editing.isNew ? "新增人設" : "修改人設"} initial={editing.value} busy={t.savePersonas.isPending}
              error={failureText(t.savePersonas.error, "人設")} onReload={isConflict(t.savePersonas.error) ? reloadFromDialog : undefined} onClose={() => setEditing(undefined)} onSave={save("persona", () => setEditing(undefined)) as (p: Persona) => void} />
          )}
          {editing?.kind === "task" && (
            <TaskDialog title={editing.isNew ? "新增任務" : "修改任務"} initial={editing.value} busy={t.savePlan.isPending}
              error={failureText(t.savePlan.error, "計畫")} onReload={isConflict(t.savePlan.error) ? reloadFromDialog : undefined} onClose={() => setEditing(undefined)} onSave={save("task", () => setEditing(undefined)) as (task: Task) => void} />
          )}
          {regenerating && (
            <RegenerateDialog kind={regenerating} busy={t.generate.isPending} error={failureText(t.generate.error, NAME[regenerating])}
              onClose={() => setRegenerating(undefined)}
              onConfirm={(note) => t.generate.mutate({ kind: regenerating, ...(note && { note }) }, { onSuccess: () => setRegenerating(undefined) })} />
          )}
          {removing && (
            <ConfirmDialog title={`刪除「${removing.name}」？`} confirm="刪除" busy={t.savePersonas.isPending || t.savePlan.isPending} onClose={() => setRemoving(undefined)}
              onConfirm={() => {
                const done = { onSuccess: () => setRemoving(undefined) };
                if (removing.kind === "persona") t.savePersonas.mutate(people.filter((p) => p.id !== removing.id), done);
                else t.savePlan.mutate(tasks.filter((x) => x.id !== removing.id), done);
              }}>
              <p>舊版本會保留。</p>
              {(t.savePersonas.error ?? t.savePlan.error) && (
                <Notice tone="bad" title={failureText(t.savePersonas.error ?? t.savePlan.error, "內容")!} live="alert" level={3}
                  actions={isConflict(t.savePersonas.error ?? t.savePlan.error) && <Button small onClick={reloadFromDialog}>載入最新內容</Button>} />
              )}
            </ConfirmDialog>
          )}
        </>
      )}
    </ProjectShell>
  );
}

type DocumentProps = {
  kind: Kind;
  doc: PersonaSet | TestPlan | undefined;
  query: { isPending: boolean; isError: boolean; refetch(): unknown };
  t: ReturnType<typeof useTesting>;
  connection: "live" | "reconnecting";
  empty: string;
  closed: boolean;
  /** 不能產生；原因寫在標題下方。 */
  notReady: boolean;
  onRegenerate(): void;
  children: React.ReactNode;
};

/** 人設與計畫共用的狀態：讀取、讀取失敗、產生中、產生失敗、還沒有、過期。 */
function Document({ kind, doc, query, t, connection, empty, closed, notReady, onRegenerate, children }: DocumentProps) {
  const title = kind === "personas" ? "受測人設" : "測試計畫";
  const generate = () => t.generate.mutate({ kind });
  const running = doc?.job?.status === "running";
  const paused = doc?.job?.status === "paused_budget";
  return (
    <section aria-labelledby={`${kind}-title`} className={s.section}>
      <div className={s.head}>
        <h2 id={`${kind}-title`}>{title}</h2>
        {!closed && doc && doc.status !== "none" && !running && !paused && <Button small blockedReason={notReady} onClick={onRegenerate}>重新產生<span className="sr-only">{NAME[kind]}</span></Button>}
      </div>
      {query.isPending && <Skeleton />}
      {query.isError && <Notice tone="warn" title={`讀不到${title}`} live="alert" actions={<Button small onClick={() => void query.refetch()}>再試一次</Button>} />}
      {running && <ProgressCard title={`正在產生${NAME[kind]}`} connection={connection} />}
      {running && <p className={s.meta}>可以先離開這一頁。</p>}
      {doc?.job?.status === "failed" && (
        <Notice tone="bad" title={doc.job.error?.message ?? reasonText(doc.job.error?.code)} live="alert"
          actions={!closed && <Button small busy={t.generate.isPending} blockedReason={notReady} onClick={generate}>再試一次</Button>} />
      )}
      {t.generate.error && t.generate.variables?.kind === kind && <Notice tone="bad" title={failureText(t.generate.error, NAME[kind])!} live="alert" />}
      {doc?.stale && (
        <Notice tone="warn" title={kind === "plan" ? "計畫要重新確認" : "這份人設依舊版產生"}
>
          {doc.stale_reasons?.map((r) => <p key={r.code}>{r.message}</p>)}
          {!closed && <p>沿用的話，直接確認這一版即可。</p>}
        </Notice>
      )}
      {doc && doc.status === "none" && !running && !paused && doc.job?.status !== "failed" && (
        <EmptyState title={empty} action={!closed && <Button variant="primary" busy={t.generate.isPending} blockedReason={notReady} onClick={generate}>產生{NAME[kind]}</Button>} />
      )}
      {doc && doc.status !== "none" && children}
    </section>
  );
}

/** 依序只出現一張：先確認人設，再確認計畫並開始。 */
function Decision({ t, onStarted }: { t: ReturnType<typeof useTesting>; onStarted(rid: string): void }) {
  const { pid = "" } = useParams();
  const personas = t.personas.data;
  const plan = t.plan.data;
  const flow = t.flow.data;
  const project = useProject(pid).data;
  const [stayed, setStayed] = useState(false);
  const [picked, setDevice] = useState<"desktop" | "mobile">();
  if (!personas || !plan || !flow) return null;
  const device = picked ?? t.lastDevice ?? "desktop";

  // 產生時花費到上限：暫停卡取代決定卡。
  if (personas.job?.status === "paused_budget" || plan.job?.status === "paused_budget") {
    const amounts = project?.paused;
    if (amounts && !stayed) {
      return <BudgetPausedCard scope="project" spentUsd={amounts.spent_usd} limitUsd={amounts.limit_usd} onStay={() => setStayed(true)}
        onRaise={(limit) => t.raiseBudget.mutateAsync(limit).then(() => {})} />;
    }
    return (
      <Notice tone="warn" title="已暫停：花費到上限了"
        actions={amounts ? <Button small onClick={() => setStayed(false)}>調高上限並繼續</Button> : <Button small onClick={t.reload}>重新讀取金額</Button>}>
        <p>目前的結果都已保存。</p>
      </Notice>
    );
  }

  const active = flow.active_run_id ?? flow.paused_run_id;
  if (active) {
    return (
      <Notice tone="info" title={flow.active_run_id ? "已有一輪內測在跑" : "有一輪內測暫停中"}
        actions={<LinkButton to={`/projects/${pid}/testing/runs/${active}`} variant="primary">查看進度</LinkButton>} />
    );
  }
  const reload = (error: unknown) =>
    error instanceof ApiFailure && error.code === "version_conflict" ? { label: "載入最新內容", onClick: t.reload } : undefined;

  if (personas.status === "none" || personas.job?.status === "running") return null;
  if (personas.status !== "confirmed" || personas.stale) {
    return (
      <DecisionCard kind="decide" title={`用這 ${personas.personas?.length ?? 0} 位人設？`} busy={t.confirmPersonas.isPending}
        error={failureText(t.confirmPersonas.error, "人設")} secondary={reload(t.confirmPersonas.error)}
        primary={{ label: plan.status === "none" ? "確認並產生計畫" : "確認人設", onClick: () => t.confirmPersonas.mutate() }}>
        <p>人設是 AI 推測，不代表真實使用者。</p>
      </DecisionCard>
    );
  }
  if (plan.status === "none" || plan.job?.status === "running") return null;
  const oldPlan = plan.stale;
  return (
    <DecisionCard kind="decide" title="用這份計畫開始內測？" busy={t.startRun.isPending}
      error={failureText(t.startRun.error, "計畫")} errorAction={<RunActiveLink error={t.startRun.error} />} secondary={reload(t.startRun.error)}
      choice={{ legend: "用哪種畫面測", value: [device], onChange: (v) => setDevice(v[0] as "desktop" | "mobile"), options: [
        { value: "desktop", label: "網頁（1280×800）" },
        { value: "mobile", label: "手機尺寸（390×844）", description: "手機尺寸是把瀏覽器開成手機大小，不是用真手機" },
      ] }}
      primary={{ label: oldPlan ? "沿用這份計畫並開始內測" : "開始內測", onClick: () => t.startRun.mutate(device, { onSuccess: (run) => onStarted(run.id) }) }}>
      {oldPlan && <p>這份計畫是依舊版人設寫的。</p>}
      <p>{personas.personas?.length ?? 0} 位人設 × {plan.tasks?.length ?? 0} 個任務。本輪花費上限 {usd(flow.default_run_budget_usd)}，到上限會暫停。</p>
    </DecisionCard>
  );
}

function RegenerateDialog({ kind, busy, error, onConfirm, onClose }: { kind: Kind; busy: boolean; error?: string | undefined; onConfirm(note?: string): void; onClose(): void }) {
  const [note, setNote] = useState("");
  return (
    <Dialog title={`重新產生${NAME[kind]}`} size="sm" busy={busy} dirty={note !== ""} onClose={onClose} onSubmit={() => onConfirm(note.trim() || undefined)}
      footer={<><Button busy={busy} onClick={onClose}>取消</Button><Button type="submit" variant="primary" busy={busy}>{busy ? "送出中" : "重新產生"}</Button></>}>
      <p>舊版本會保留。</p>
      <TextArea label="希望這次怎麼改（選填）" value={note} onChange={(e) => setNote(e.target.value)} />
      {error && <Notice tone="bad" title={error} live="alert" level={3} />}
    </Dialog>
  );
}
