/** AI 引導面板（ai-guide-spec §3~§5；ADR-010；GUIDE-api-draft）。
 *  原則：AI 只引導與提修改建議；判定、核可、決策只給「前往」按鈕，面板不提供代按。
 *  對話區 role="log"；不可用時橫幅 role="alert"、輸入停用；主畫面與階段軌不受影響。 */
import { forwardRef, useRef, useState, type FormEvent } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { ApiError } from "../../../api/errors";
import type { Citation, EditProposalOut, GuideMessage, GuidePage, NextAction } from "../../../api/manual";
import { useAnnounce } from "../../../shared/announce";
import { useCurrentGuideTarget } from "../../../shared/guideTarget";
import { useIdempotencyKey } from "../../../shared/useIdempotencyKey";
import { GUIDE_COPY as C } from "../copy";
import { useApplyProposal, useGuideMessages, useGuideProposal, useGuideStage, useSendGuideMessage } from "../queries";
import { citationRoute, citationStyle, pageOf, pageRoute } from "../routes";
import styles from "./GuidePanel.module.css";

type Local = { kind: "thinking" } | { kind: "sys"; text: string; retry?: string };

export const GuidePanel = forwardRef<HTMLHeadingElement, { projectId: string; onClose: () => void }>(
  function GuidePanel({ projectId, onClose }, titleRef) {
    const stage = useGuideStage(projectId);
    const messages = useGuideMessages(projectId);
    const send = useSendGuideMessage(projectId);
    const target = useCurrentGuideTarget();
    const { pathname } = useLocation();
    const [key, renewKey] = useIdempotencyKey();
    const [text, setText] = useState("");
    const [mode, setMode] = useState<"guide" | "revise">("guide");
    const [local, setLocal] = useState<Local[]>([]);
    const abortRef = useRef<AbortController | null>(null);
    const inputRef = useRef<HTMLTextAreaElement>(null);

    const aiStatus = stage.isError ? "unavailable" : stage.data?.ai.status ?? "available";
    const down = aiStatus !== "available";
    const effectiveMode = target ? mode : "guide";

    async function submit(content: string) {
      if (!content.trim() || send.isPending || down) return;
      const ctrl = new AbortController();
      abortRef.current = ctrl;
      setLocal([{ kind: "thinking" }]);
      try {
        await send.mutateAsync({
          message: content.trim(),
          mode: effectiveMode,
          target_ref: effectiveMode === "revise" ? target!.ref : null,
          page: pageOf(pathname),
          idempotencyKey: key,
          signal: ctrl.signal,
        });
        setText("");
        setLocal([]);
      } catch (e) {
        const err = e instanceof ApiError ? e : null;
        if (err?.code === "stopped") setLocal([{ kind: "sys", text: C.stopped }]);
        else if (err?.code === "timeout") setLocal([{ kind: "sys", text: C.timeout, retry: content }]);
        else setLocal([{ kind: "sys", text: C.failed(err?.message ?? "發生錯誤"), retry: content }]);
      } finally {
        renewKey(); // 重試＝再送一次同一句話、新的冪等鍵（草案 G12）
        inputRef.current?.focus();
      }
    }

    function onSubmit(e: FormEvent) {
      e.preventDefault();
      submit(text);
    }

    const list = messages.data ?? [];
    return (
      <aside
        id="ai-panel"
        className={styles.panel}
        aria-labelledby="ai-title"
        onKeyDown={(e) => {
          if (e.key === "Escape") {
            e.stopPropagation();
            onClose();
          }
        }}
      >
        <div>
          <div className={styles.head}>
            <h2 id="ai-title" ref={titleRef} tabIndex={-1} className={styles.title}>
              {C.title}
            </h2>
            <span className={`tag ${down ? "err" : "ok"}`} id="ai-status">
              {down ? C.unavailableChip : C.available}
            </span>
          </div>
          <p className={styles.sub}>
            {C.sub}｜{C.local}
          </p>
        </div>

        {down && (
          <div className="banner err" role="alert" id="ai-down">
            {aiStatus === "budget_exhausted" ? C.budget : C.unavailable}
            {stage.data?.ai.reason && <span className="hint">原因：{stage.data.ai.reason}</span>}
            <div className="actions" style={{ marginTop: 8 }}>
              <button type="button" onClick={() => stage.refetch()}>
                {C.reconnect}
              </button>
            </div>
          </div>
        )}

        {stage.data && (stage.data.next_actions.length > 0 || stage.data.waiting_for) && (
          <StageGuide projectId={projectId} summary={stage.data.summary} waiting={stage.data.waiting_for} actions={stage.data.next_actions} />
        )}

        <div className={styles.log} role="log" aria-live="polite" aria-relevant="additions" aria-label={C.logLabel}>
          {list.length === 0 && local.length === 0 && <p className="hint">{C.emptyLog}</p>}
          {list.map((m, i) => (
            <MessageItem
              key={m.message_id}
              projectId={projectId}
              message={m}
              previousUserText={i > 0 && list[i - 1].role === "user" ? list[i - 1].content : undefined}
              onRetry={(t) => submit(t)}
              retryDisabled={down}
              onFocusInput={() => inputRef.current?.focus()}
            />
          ))}
          {local.map((l, i) =>
            l.kind === "thinking" ? (
              <div key={i} className={styles.ai} aria-busy="true">
                <span>{C.thinking}</span>{" "}
                <button type="button" className={styles.linkBtn} onClick={() => abortRef.current?.abort()}>
                  {C.stop}
                </button>
              </div>
            ) : (
              <div key={i} className={styles.sysErr}>
                {l.text}{" "}
                {l.retry && (
                  <button type="button" className={styles.linkBtn} onClick={() => submit(l.retry!)} disabled={down}>
                    {C.retry}
                  </button>
                )}
              </div>
            ),
          )}
        </div>

        <form className={styles.composer} onSubmit={onSubmit}>
          {target && (
            <fieldset className={styles.modes}>
              <legend className={styles.inputLabel}>{C.modeLegend}</legend>
              <label>
                <input type="radio" name="ai-mode" value="guide" checked={mode === "guide"} onChange={() => setMode("guide")} disabled={down} />{" "}
                {C.modeAsk}
              </label>
              <label>
                <input type="radio" name="ai-mode" value="revise" checked={mode === "revise"} onChange={() => setMode("revise")} disabled={down} />{" "}
                {C.modeRevise(target.label)}
              </label>
            </fieldset>
          )}
          <label htmlFor="ai-prompt" className={styles.inputLabel}>
            {effectiveMode === "revise" ? C.inputLabelRevise : C.inputLabel}
          </label>
          <div className={styles.box}>
            <textarea
              id="ai-prompt"
              ref={inputRef}
              value={text}
              placeholder={C.placeholder}
              disabled={down}
              aria-describedby={down ? "ai-down" : "ai-prompt-hint"}
              onChange={(e) => setText(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
                  e.preventDefault();
                  submit(text);
                }
              }}
            />
            <button type="submit" className="primary" disabled={down || send.isPending}>
              {C.send}
            </button>
          </div>
          <span className="hint" id="ai-prompt-hint">
            {C.inputHint}
          </span>
        </form>
      </aside>
    );
  },
);

/** 只有「前往」：判定、核可、決策一律在主畫面由人記錄（ADR-010 §2.4、§2.8）。畫面未做的頁面停用。 */
function GoButton({ projectId, page, label, primary }: { projectId: string; page: GuidePage | null | undefined; label: string; primary?: boolean }) {
  const navigate = useNavigate();
  const to = pageRoute(projectId, page);
  return (
    <button type="button" className={primary ? "primary" : undefined} disabled={!to} onClick={() => to && navigate(to)}>
      {label}
      {!to && C.notOpen}
    </button>
  );
}

function StageGuide({
  projectId,
  summary,
  waiting,
  actions,
}: {
  projectId: string;
  summary: string;
  waiting: { who: string; what: string } | null;
  actions: NextAction[];
}) {
  return (
    <section className="decision" aria-labelledby="stage-guide-title" style={{ margin: 0 }}>
      <h3 id="stage-guide-title" className="decision-label">
        {waiting ? C.waitingFor(waiting.who, waiting.what) : C.nextTitle}
      </h3>
      <p style={{ margin: "0 0 8px" }}>{summary}</p>
      <div className="actions" style={{ marginTop: 0 }}>
        {actions.map((a) => (
          <GoButton key={a.action_id} projectId={projectId} page={a.route} label={a.label} primary />
        ))}
      </div>
    </section>
  );
}

export function CitationChip({ projectId, c }: { projectId: string; c: Citation }) {
  const navigate = useNavigate();
  const style = citationStyle(c);
  const cls = style === "human" ? styles.citeHuman : style === "ai" ? styles.citeAi : styles.citeObj;
  const sym = style === "human" ? "● " : style === "ai" ? "◇ " : "";
  const to = citationRoute(projectId, c);
  if (!to)
    return (
      <span className={`${styles.cite} ${cls}`}>
        {sym}
        {c.label}
      </span>
    );
  return (
    <button
      type="button"
      className={`${styles.cite} ${cls}`}
      aria-label={`${c.label}：${C.openCitation} ${c.id} 第 ${c.version} 版`}
      onClick={() => navigate(to)}
    >
      {sym}
      {c.label}
    </button>
  );
}

function Citations({ projectId, items }: { projectId: string; items?: Citation[] }) {
  if (!items?.length) return <span className={styles.noCite}>{C.noCite}</span>;
  return (
    <span className={styles.cites}>
      {items.map((c) => (
        <CitationChip key={`${c.id}@${c.version}`} projectId={projectId} c={c} />
      ))}
    </span>
  );
}

function Dropped({ m }: { m: GuideMessage }) {
  return (
    <>
      {m.status === "PARTIAL" && m.dropped && m.dropped.length > 0 && (
        <div className={styles.dropped}>
          <strong>{C.droppedTitle}</strong>
          <ul>
            {m.dropped.map((d, i) => (
              <li key={i}>
                {C.droppedKind[d.kind]}：{d.detail}（{d.reason}）
              </li>
            ))}
          </ul>
        </div>
      )}
      {m.notices?.map((n, i) => (
        <p key={i} className="hint">
          {n}
        </p>
      ))}
    </>
  );
}

function MessageItem({
  projectId,
  message: m,
  previousUserText,
  onRetry,
  retryDisabled,
  onFocusInput,
}: {
  projectId: string;
  message: GuideMessage;
  previousUserText?: string;
  onRetry: (text: string) => void;
  retryDisabled: boolean;
  onFocusInput: () => void;
}) {
  if (m.role === "user")
    return (
      <div className={styles.user}>
        <span className="sr-only">{C.youSaid}</span>
        {m.content}
      </div>
    );
  if (m.status === "UNAVAILABLE" || m.status === "BLOCKED_BUDGET" || m.status === "ERROR")
    return (
      <div className={styles.sysErr}>
        <span className="sr-only">{C.aiSaid}</span>
        {m.status === "BLOCKED_BUDGET" ? C.budget : m.status === "UNAVAILABLE" ? C.unavailableShort : C.failed(m.error ?? "格式無法解析")}
        {m.error && m.status !== "ERROR" && <span className="hint">原因：{m.error}</span>}{" "}
        {previousUserText && (
          <button type="button" className={styles.linkBtn} disabled={retryDisabled} onClick={() => onRetry(previousUserText)}>
            {C.retry}
          </button>
        )}
      </div>
    );
  if (m.status === "REFUSED" || m.refusal)
    return (
      <div className={styles.refuse}>
        <span className="sr-only">{C.aiSaid}</span>
        <h3>{C.refuseTitle}</h3>
        <p>{C.refuseBody}</p>
        {m.content && (
          <p>
            {m.content} <Citations projectId={projectId} items={m.citations} />
          </p>
        )}
        <GoButton projectId={projectId} page={m.redirect_route} label={C.goDecide} />
      </div>
    );
  if (m.mode === "revise" && m.proposal_ref)
    return (
      <div>
        <p className={styles.ai}>
          <span className="sr-only">{C.aiSaid}</span>
          {m.content}
        </p>
        <Dropped m={m} />
        <ProposalCard projectId={projectId} id={m.proposal_ref.id} onFocusInput={onFocusInput} />
      </div>
    );
  if (m.next_actions?.length)
    return (
      <div className="decision">
        <span className="sr-only">{C.aiSaid}</span>
        <span className="decision-label">{C.waiting}</span>
        <p style={{ margin: "0 0 8px" }}>
          {m.content} <Citations projectId={projectId} items={m.citations} />
        </p>
        <Dropped m={m} />
        <div className="actions" style={{ marginTop: 0 }}>
          {m.next_actions.map((a) => (
            <GoButton key={a.action_id} projectId={projectId} page={a.route} label={a.label} primary />
          ))}
        </div>
      </div>
    );
  return (
    <div className={styles.ai}>
      <p style={{ margin: 0 }}>
        <span className="sr-only">{C.aiSaid}</span>
        {m.content} <Citations projectId={projectId} items={m.citations} />
      </p>
      <Dropped m={m} />
    </div>
  );
}

function fmt(v: unknown): string {
  if (v == null || v === "") return C.empty;
  if (Array.isArray(v)) return v.join("、") || C.empty;
  return String(v);
}

/** 修改建議的套用目標頁（目前只有測試計畫；研究設定、交付物的畫面尚未做） */
function targetRoute(projectId: string, p: EditProposalOut, ref = p.target_ref): string | null {
  if (p.target_label.startsWith("測試計畫")) return `/projects/${projectId}/plan/view?plan=${ref.id}#plan-detail`;
  return null;
}

function ProposalCard({ projectId, id, onFocusInput }: { projectId: string; id: string; onFocusInput: () => void }) {
  const proposal = useGuideProposal(projectId, id);
  const apply = useApplyProposal(projectId);
  const [dropped, setDropped] = useState(false);
  const [stale, setStale] = useState(false);
  const { announce } = useAnnounce();
  const navigate = useNavigate();
  const p = proposal.data;
  if (!p) return null;
  const next = p.target_ref.version + 1;

  async function onApply() {
    if (!p || apply.isPending) return;
    try {
      const r = await apply.mutateAsync(p);
      const msg = C.applied(r.target.ref.version, r.target.created_by);
      announce(msg);
      const to = targetRoute(projectId, p, r.target.ref);
      if (to) navigate(to, { state: { flash: msg } });
    } catch (e) {
      if (e instanceof ApiError && (e.code === "stale_version" || e.isConflict)) setStale(true);
    }
  }

  const status = stale ? "stale" : p.status;
  return (
    <div className={styles.proposal}>
      <span className={`${styles.cite} ${styles.citeAi}`}>{C.proposalTag}</span>
      {p.edits.map((e, i) => (
        <div key={i}>
          <h3>{C.proposalTarget(p.target_label, p.target_ref.version, e.field_label ?? e.field)}</h3>
          {status === "pending" && !dropped && (
            <>
              <div className={styles.diff}>
                <div className={styles.old}>
                  <b>{C.removed}</b>
                  <span className="sr-only">{C.before}</span>
                  <span className={styles.oldText}>{fmt(e.before)}</span>
                </div>
                <div className={styles.new}>
                  <b>{C.added}</b>
                  <span className="sr-only">{C.after}</span>
                  <span className={styles.newText}>{fmt(e.after)}</span>
                </div>
              </div>
              {e.reason && (
                <p className={styles.reason}>
                  理由：{e.reason} <Citations projectId={projectId} items={e.citations} />
                </p>
              )}
            </>
          )}
        </div>
      ))}
      {dropped ? (
        <p className="hint">{C.dropped}</p>
      ) : status === "applied" ? (
        <p className="hint">{p.applied ? C.applied(p.applied.ref.version, p.applied.confirmed_by) : C.appliedCard}</p>
      ) : status === "stale" ? (
        <p className="hint" role="status">
          {C.stale}
        </p>
      ) : (
        // 套用不需要模型：地端不可用時照樣可以套用（GUIDE-api-draft §2.5；SRS 寫停用，待 PM 確認 §7 #4）
        <div className="actions" style={{ marginTop: 8 }}>
          <button type="button" className="primary" onClick={onApply} disabled={apply.isPending}>
            {apply.isPending ? C.applying : C.apply(next)}
          </button>
          <button
            type="button"
            onClick={() => {
              setDropped(true); // 放棄不呼叫後端（草案 G11）
              onFocusInput();
            }}
          >
            {C.drop}
          </button>
        </div>
      )}
    </div>
  );
}
