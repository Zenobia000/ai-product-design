/** 0→1 頁面的外框：右欄是對話、一張決定卡、輸入框；標題列有「重做這一步」；花費到上限時換成暫停卡。 */
import { useState, type ReactNode } from "react";
import { useParams } from "react-router";
import { ProjectShell } from "../../app/ProjectShell";
import { Attachments, NO_ATTACHMENTS, hasAttachments } from "../../shared/ui/Attachments";
import { Button } from "../../shared/ui/Button";
import { TextArea } from "../../shared/ui/Field";
import { BudgetPausedCard, ReopenDialog } from "../../shared/ui/Loop";
import { MicButton, appendText } from "../../shared/ui/MicButton";
import { Notice } from "../../shared/ui/Notice";
import { Skeleton } from "../../shared/ui/States";
import { decidedOf, useDiscovery, useRaiseBudget, useReopen, useReopenPreview, useSend } from "./data";
import type { Checkpoint, Project } from "./types";
import s from "./DiscoveryShell.module.css";

export type DiscoveryShellProps = {
  title: string;
  /** 這一頁對應的把關點種類；決定過之後標題列出現「重做這一步」 */
  checkpointKind: string;
  /** 右欄的決定卡；沒有等待事項回 null */
  card?(p: Project): ReactNode;
  children(p: Project): ReactNode;
};

export function DiscoveryShell(props: DiscoveryShellProps) {
  const { pid = "" } = useParams();
  return <Page key={`${pid}:${props.checkpointKind}`} pid={pid} {...props} />;
}

function Page({ pid, title, checkpointKind, card, children }: DiscoveryShellProps & { pid: string }) {
  const query = useDiscovery(pid);
  const p = query.data;
  const [redo, setRedo] = useState<Checkpoint | null>(null);
  const [stayed, setStayed] = useState(false);
  const preview = useReopenPreview(pid, redo?.id ?? null);
  const reopen = useReopen(pid);
  const raise = useRaiseBudget(pid);
  const decided = p && decidedOf(p, checkpointKind);
  const working = p?.stages.find((x) => x.status === "running");

  const shown = preview.data && {
    rerun: preview.data.rerun_stages.map((x) => ({ label: x.label, pastCostUsd: x.past_cost_usd })),
    stale: preview.data.will_mark_stale,
    estimatedUsd: preview.data.estimated_cost_usd,
    remainingUsd: preview.data.budget.remaining_usd,
    blockedReason: preview.data.blocked_reason ?? undefined,
  };

  return (
    <ProjectShell
      title={title}
      actions={decided && (
        <Button small blockedReason={working ? `正在${working.label}，完成後才能重做` : undefined} onClick={() => setRedo(decided)}>重做這一步</Button>
      )}
      aside={({ project }) => p && (
        <>
          <Conversation p={p} />
          {project.paused && !stayed
            ? <BudgetPausedCard scope="project" spentUsd={project.paused.spent_usd} limitUsd={project.paused.limit_usd} onStay={() => setStayed(true)} onRaise={(n) => raise.mutateAsync(n).then(() => {})} />
            : card?.(p)}
          {project.paused && stayed && <Notice tone="warn" title="已暫停" actions={<Button small onClick={() => setStayed(false)}>調高上限並繼續</Button>} />}
          <Composer pid={pid} />
          {working && <p className={s.agent} role="status">{p.progress?.message ?? `${working.label}處理中`}</p>}
        </>
      )}
    >
      {() => (
        <>
          {query.isPending && <Skeleton />}
          {query.isError && <Notice tone="warn" title="讀不到內容" live="alert" actions={<Button small onClick={() => void query.refetch()}>再試一次</Button>} />}
          {p && (p.stale_artifacts?.length ?? 0) > 0 && <Notice tone="warn" title="這份結果依舊版產生">前面的步驟改過了。你可以先看舊結果，或回到該步重做。</Notice>}
          {p && children(p)}
          {redo && (
            <ReopenDialog step={title} current={redo.user_decision?.text || redo.options.filter((o) => redo.user_decision?.option_ids.includes(o.id)).map((o) => o.label).join("、") || "已決定"}
              preview={preview.isError ? "error" : (shown ?? "loading")} onRetry={() => void preview.refetch()} onClose={() => setRedo(null)}
              onConfirm={(reason) => reopen.mutateAsync({ checkpointId: redo.id, reason }).then(() => {})} />
          )}
        </>
      )}
    </ProjectShell>
  );
}

function Conversation({ p }: { p: Project }) {
  const lines = p.messages.filter((m) => m.text && m.role !== "system");
  return (
    <ol className={s.chat} aria-label="對話紀錄" tabIndex={0}>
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
