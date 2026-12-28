/** 0→1 頁面的外框：右欄是對話、一張決定卡、輸入框；標題列有「重做這一步」；花費到上限時換成暫停卡。 */
import { useFlow } from "../../shared/api/queries";
import { Fragment, useEffect, useLayoutEffect, useRef, useState, type ReactNode } from "react";
import { useLocation, useNavigate, useParams } from "react-router";
import { isTested, lastDecided, pendingPath } from "../../app/nav";
import { ProjectShell } from "../../app/ProjectShell";
import { Attachments, NO_ATTACHMENTS, hasAttachments } from "../../shared/ui/Attachments";
import { Button, LinkButton } from "../../shared/ui/Button";
import { ClosedNotice, useClosed } from "../../shared/ui/Closed";
import { CLOSING_GIVEN_UP, GiveUpClosing, useClosingPaused } from "../../shared/ui/ClosingPaused";
import { useProject } from "../../shared/api/queries";
import { TextArea } from "../../shared/ui/Field";
import { BudgetPausedCard, ReopenDialog } from "../../shared/ui/Loop";
import { MicButton, appendText } from "../../shared/ui/MicButton";
import { Notice } from "../../shared/ui/Notice";
import { ProgressCard } from "../../shared/ui/ProgressCard";
import { Tag } from "../../shared/ui/Tag";
import { REGEN_STEPS, RegenBudget, RegenContext, RegenDialog, RegenResult, regenInfo } from "./Regenerate";
import { useNarrow } from "../../shared/ui/useNarrow";
import { FailedContext, Skeleton, WorkingContext } from "../../shared/ui/States";
import { knownReason, reasonText } from "../../shared/ui/reasonText";
import { pendingOf, decisionText, decidedOf, useDiscovery, useRetry, useRaiseBudget, useReopen, useReopenPreview, useSend } from "./data";
import type { Checkpoint, Project } from "./types";
import s from "./DiscoveryShell.module.css";

export type DiscoveryShellProps = {
  title: string;
  /** 這一頁對應的把關點種類；決定過之後標題列出現「重做這一步」 */
  checkpointKind: string;
  /** 這一頁用到的文件種類；只有這些過期才顯示「依舊版產生」 */
  artifacts: string[];
  /** 右欄的決定卡；沒有等待事項回 null */
  card?(p: Project): ReactNode;
  children(p: Project): ReactNode;
};

export function DiscoveryShell(props: DiscoveryShellProps) {
  const { pid = "" } = useParams();
  return <Page key={`${pid}:${props.checkpointKind}`} pid={pid} {...props} />;
}

/** 右欄指路。P05、P06、P09、P10 的「重新產生」上線後，改成指向標題旁那顆按鈕（mvp-screens.md §3.1）。 */
function whereToChange(kind: string, tested: boolean, regenerable: boolean) {
  if (regenerable) return "對這頁的結果不滿意，按標題旁的「重新產生」。";
  if (kind === "trial" && tested) return null; // 按鈕是「依內測報告修改」，不用再指路
  if (kind === "confirm_brief" || kind === "trial") return "想修改，按決定卡的「需要修改」。";
  return "要改前面的步驟，到那一頁按「重做這一步」。";
}

function Page({ pid, title, checkpointKind, artifacts, card, children }: DiscoveryShellProps & { pid: string }) {
  const query = useDiscovery(pid);
  const p = query.data;
  const [redo, setRedo] = useState<Checkpoint | null>(null);
  const [stayed, setStayed] = useState(false);
  const [sending, setSending] = useState(false);
  const preview = useReopenPreview(pid, redo?.id ?? null, sending);
  const reopen = useReopen(pid);
  const raise = useRaiseBudget(pid);
  // 結案後所有寫入動作整個不顯示（mvp-screens.md §1.5）
  const closed = useClosed(pid);
  const narrow = useNarrow();
  const flow = useFlow(pid).data;
  const decided = !closed && p && decidedOf(p, checkpointKind);
  const working = p?.stages.find((x) => x.status === "running");
  const { pathname } = useLocation();
  const navigate = useNavigate();
  // 停下的可能是結案：不說清楚就調高上限，專案會被結掉
  const closing = useClosingPaused(pid, Boolean(useProject(pid).data?.paused) && !closed);
  // 重新產生：後端給了 attempt 才有
  const step = REGEN_STEPS[checkpointKind];
  const gate = p && pendingOf(p, checkpointKind);
  const regen = step && gate && !closed && !working && regenInfo(gate).attempt !== undefined ? gate : undefined;
  // 對話框記著是為哪個把關點開的：送出後換了把關點，就不會再跳出來
  const [asking, setAsking] = useState<{ gate: string; note: string } | null>(null);
  const openRegen = (note = "") => { if (regen) setAsking({ gate: regen.id, note }); };
  const running = p?.regenerating?.kind === checkpointKind ? p.regenerating : undefined;

  const shown = preview.data && {
    rerun: preview.data.rerun_stages.map((x) => ({ label: x.label, pastCostUsd: x.past_cost_usd })),
    stale: preview.data.will_mark_stale.map((kind) => ({ kind })),
    estimatedUsd: preview.data.estimated_cost_usd,
    remainingUsd: preview.data.budget.remaining_usd,
    blockedReason: preview.data.blocked_reason ?? undefined,
  };

  return (
    <ProjectShell
      title={title}
      actions={regen ? <Button small onClick={() => openRegen()}>{step!.button}</Button> : decided && !running && (
        <Button small blockedReason={working ? `正在${working.label}，完成後才能重做` : undefined} onClick={() => setRedo(decided)}>重做這一步</Button>
      )}
      cardFirst={checkpointKind === "confirm_brief"}
      aside={({ project }) => {
        if (!p) return null;
        // 後端只在等訊息時收訊息；停在把關點送訊息一定回 409
        // 不在等訊息時只在「這頁有等決定的關卡」指路；AI 處理中、已決定、等的是別頁都不說話
        const hint = !working && pendingOf(p, checkpointKind) ? whereToChange(checkpointKind, isTested(project, flow), Boolean(regen)) : null;
        const composer = p.awaiting_message
          ? <Composer key="composer" pid={pid} />
          : hint && <p key="composer" className={s.agent}>{hint}</p>;
        const decision = closed ? <ClosedNotice key="decision" /> : (
          <Fragment key="decision">
            {closing.checking ? <Skeleton /> : project.paused && !stayed
              ? <BudgetPausedCard scope="project" {...(closing.note && { note: closing.note })} spentUsd={project.paused.spent_usd} limitUsd={project.paused.limit_usd} onStay={() => setStayed(true)} onRaise={(n) => raise.mutateAsync(n).then(() => {})} />
              : <>{regen && <RegenBudget key={`budget-${regen.id}`} p={p} gate={regen} />}{card?.(p)}</>}
            {!project.paused && <NextStep path={pendingPath(project)} label={project.pending_action?.short} here={pathname} />}
            {project.paused && stayed && <Notice tone="warn" title="已暫停" actions={<Button small onClick={() => setStayed(false)}>調高上限並繼續</Button>}>{closing.note && <p>{closing.note}</p>}</Notice>}
            {closing.paused && <GiveUpClosing pid={pid} onDone={() => navigate(pathname, { replace: true, state: CLOSING_GIVEN_UP })} />}
          </Fragment>
        );
        const talk = (
          <Fragment key="talk">
            <Conversation p={p} />
            {!closed && composer}
            {working && <p className={s.agent} role="status">{p.progress?.message ?? `${working.label}處理中`}</p>}
          </Fragment>
        );
        // 手機寬度：決定卡在對話前面（換 DOM 順序，讓閱讀順序一致）
        return narrow ? [decision, talk] : (
          <Fragment>
            <Conversation p={p} />
            {decision}
            {!closed && composer}
            {working && <p className={s.agent} role="status">{p.progress?.message ?? `${working.label}處理中`}</p>}
          </Fragment>
        );
      }}
    >
      {({ project, connection }) => {
        // 到花費上限只顯示右欄的暫停卡，不當成失敗
        const failed = Boolean(p?.error) && !project.paused && (p?.failure?.kind ?? p?.error_kind) !== "budget";
        const stale = p?.stale_artifacts?.some((x) => artifacts.includes(x));
        return (
        <FailedContext.Provider value={failed}>
        <WorkingContext.Provider value={working?.label ?? null}>
          {query.isPending && <Skeleton />}
          {query.isError && <Notice tone="warn" title="讀不到內容" live="alert" actions={<Button small onClick={() => void query.refetch()}>再試一次</Button>} />}
          {failed && p && <Failed p={p} />}
          {stale && <Notice tone="warn" title="這份結果依舊版產生">前面的步驟改過了。你可以先看舊結果，或回到該步重做。</Notice>}
          {running && step && (
            <>
              <ProgressCard title={`正在重新產生${step.noun}`} startedAt={running.started_at ?? project.updated_at} connection={connection} />
              <p>你的說明：{running.note}</p>
              <p>離開這頁也會繼續。下面是 <Tag tone="plain">上一次的結果</Tag></p>
            </>
          )}
          {regen && <RegenResult gate={regen} onRetry={openRegen} />}
          <RegenContext.Provider value={regen ? { label: step!.button, open: openRegen } : null}>
            {p && children(p)}
          </RegenContext.Provider>
          {asking && regen?.id === asking.gate && <RegenDialog pid={pid} gate={regen} initialNote={asking.note} onClose={() => setAsking(null)} />}
          {redo && (
            <ReopenDialog step={title} current={decisionText(redo)}
              preview={preview.isError ? "error" : (shown ?? "loading")} onRetry={() => void preview.refetch()} onClose={() => { setRedo(null); setSending(false); }}
              onConfirm={(reason) => { setSending(true); return reopen.mutateAsync({ checkpointId: redo.id, reason }).then(() => {}, (e: unknown) => { setSending(false); throw e; }); }} />
          )}
        </WorkingContext.Provider>
        </FailedContext.Provider>
        );
      }}
    </ProjectShell>
  );
}

/** 要改設定才過得去的失敗：換選擇沒有用，改好後要能從同一步接著做。金鑰與型號設定是後端啟動時讀的，要重開。 */
const SETUP = ["auth", "billing", "quota", "spend_limit", "price_unknown", "model_setting"];
const NEEDS_RESTART = ["auth", "price_unknown", "model_setting"];

function Failed({ p }: { p: Project }) {
  const retry = useRetry(p.id);
  const closed = useClosed(p.id);
  const kind = p.failure?.kind ?? p.error_kind;
  const setup = SETUP.includes(kind ?? "");
  const retryable = setup || p.failure?.retryable !== false;
  // 拒答：重試多半還是被拒。需求釐清沒有前一步可撤回，帶著原文字另開專案；研究則回需求確認改內容。
  const refused = kind === "refused";
  const step = p.failure?.step;
  const { pathname } = useLocation();
  // 重試多半再失敗時的出路：回上一個做過決定的步驟重做
  const back = closed || setup ? undefined : lastDecided(p.id, p.checkpoints);
  return (
    <Notice tone="bad" title="這一步失敗了" live="alert"
      actions={!closed && (
        <>
          {retryable && <Button small busy={retry.isPending} onClick={() => retry.mutate()}>{setup && kind !== "quota" ? "設定好了，再試一次" : "再試一次"}</Button>}
          {refused && step === "pm_clarify" && <LinkButton to="/" state={{ idea: p.idea }}>修改想法後另開專案</LinkButton>}
          {back && back.path !== pathname && <LinkButton to={back.path}>回上一步：{back.name}</LinkButton>}
        </>
      )}>
      <p>{knownReason(kind) ?? p.failure?.message ?? p.error ?? reasonText(kind)}</p>
      {NEEDS_RESTART.includes(kind ?? "") && <p>改好設定後要先重新啟動系統，再按「設定好了，再試一次」。</p>}
      {refused && !back && <p>{step === "research" ? "可以重試一次；仍被拒絕時，到產品需求按「重做這一步」修改內容。" : "可以重試一次；仍被拒絕時，請修改內容。原專案會保留。"}</p>}
      {back && <p>{retryable ? "再試仍失敗時，可以" : "可以"}{back.path === pathname ? "" : `回「${back.name}」`}按「重做這一步」換個選擇；送出前會先列出影響與花費。</p>}
      {retry.isError && <p>{retry.error.message || "沒有重試成功"}</p>}
    </Notice>
  );
}

/** 等你決定的事在別頁時，指過去。 */
function NextStep({ path, label, here }: { path: string | undefined; label: string | undefined; here: string }) {
  if (!path || path === here) return null;
  return <Notice tone="ok" title="下一步在另一頁" live="status" actions={<LinkButton to={path} variant="primary">前往：{label ?? "下一步"}</LinkButton>} />;
}

function Conversation({ p }: { p: Project }) {
  const lines = p.messages.filter((m) => m.text && m.role !== "system");
  // 停在最新一則；使用者自己往上捲時不拉回
  const list = useRef<HTMLOListElement>(null);
  const pinned = useRef(true);
  const stick = () => { const el = list.current; if (el && pinned.current) el.scrollTop = el.scrollHeight; };
  useLayoutEffect(stick, [lines.length]);
  useEffect(() => {
    if (typeof ResizeObserver !== "function" || !list.current) return;
    const observer = new ResizeObserver(stick);
    observer.observe(list.current);
    return () => observer.disconnect();
  }, []);
  return (
    <ol className={s.chat} aria-label="對話紀錄" tabIndex={0} ref={list}
      onScroll={(e) => { const el = e.currentTarget; pinned.current = el.scrollHeight - el.scrollTop - el.clientHeight < 40; }}>
      {lines.map((m) => (
        <li key={m.id} className={m.role === "user" ? s.me : s.ai}>
          <span className="sr-only">{m.role === "user" ? "你：" : "AI："}</span>
          {m.text}
        </li>
      ))}
    </ol>
  );
}

function Composer({ pid }: { pid: string }) {
  const [text, setText] = useState("");
  const [attached, setAttached] = useState(NO_ATTACHMENTS);
  const send = useSend(pid);
  const empty = !text.trim() && !hasAttachments(attached);
  const submit = () => {
    if (empty || send.isPending) return;
    send.mutate({ content: text.trim(), attached }, { onSuccess: () => { setText(""); setAttached(NO_ATTACHMENTS); } });
  };
  return (
    <form className={s.composer} onSubmit={(e) => { e.preventDefault(); submit(); }}>
      <TextArea label="補充或提問" rows={2} value={text} onChange={(e) => setText(e.target.value)}
        onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); submit(); } }} />
      <Attachments value={attached} onChange={setAttached} disabled={send.isPending} />
      {send.isError && <Notice tone="bad" title="沒有收到結果，請先重新讀取" live="alert" />}
      <div className={s.send}>
        <MicButton onText={(t) => setText((v) => appendText(v, t))} />
        <Button type="submit" busy={send.isPending} blockedReason={empty}>傳送訊息</Button>
      </div>
    </form>
  );
}
