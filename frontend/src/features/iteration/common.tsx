/** 改版與結案各頁共用的查詢與小元件（線 B）。 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { api, post } from "../../shared/api/client";
import { projectKey, useProject } from "../../shared/api/queries";
import type { Schemas } from "../../shared/api/types";
import { useLocation, useNavigate } from "react-router";
import { BudgetPausedCard, Button, CLOSING_GIVEN_UP, ConfirmDecision, GiveUpClosing, Notice, Skeleton, TextArea, useClosingPaused } from "../../shared/ui";

export const useDoc = <T,>(pid: string, key: (string | number)[], path: string, enabled = true) =>
  useQuery({ queryKey: [...projectKey(pid), ...key], queryFn: () => api<T>(`/projects/${pid}${path}`), enabled });

export type Revision = Schemas["Revision"];

export const useRefresh = (pid: string) => {
  const client = useQueryClient();
  return () => client.invalidateQueries({ queryKey: projectKey(pid) });
};

export const NOTE_LABEL = "想加註的意見（選填）";
export const NOTE_HINT = "會交給 AI 參考，也會原文寫進 PRD";
/** 結案的內容；意見沒填就不送。 */
export const finishBody = (note: string) => ({ action: "finish" as const, ...(note.trim() && { note: note.trim() }) });

/** 結案前的再次確認，報告、方案、改版完成與結案 PRD 頁共用。 */
export function FinishDialog({ basis, unverified, busy, error, onConfirm, onClose }: { basis: string[]; unverified: string[]; busy: boolean; error?: string | undefined; onConfirm(note: string): void; onClose(): void }) {
  const [note, setNote] = useState("");
  return (
    <ConfirmDecision title="結案並產生 PRD？" confirm="結案" busy={busy} basis={basis} unverified={unverified}
      next="AI 會整理結案 PRD，會用到專案的花費。之後仍可重新打開。" onConfirm={() => onConfirm(note)} onClose={onClose}>
      <TextArea label={NOTE_LABEL} hint={NOTE_HINT} maxLength={4000} value={note} onChange={(e) => setNote(e.target.value)} />
      {/* 失敗時不關掉，填好的意見才不會消失 */}
      {error && <Notice tone="bad" title={error} live="alert" level={3} />}
    </ConfirmDecision>
  );
}

/** 花費到專案上限：暫停卡。金額只能從專案快照取得，沒有就只寫文字。 */
export function ProjectPaused({ pid, onGivenUp }: { pid: string; onGivenUp?(left: Schemas["ClosingPrd"]): void | Promise<void> }) {
  const paused = useProject(pid).data?.paused;
  const refresh = useRefresh(pid);
  const raise = useMutation({ mutationFn: (limit_usd: number) => post<Schemas["BudgetState"]>(`/projects/${pid}/budget`, { limit_usd }), onSuccess: () => void refresh() });
  const [stayed, setStayed] = useState(false);
  const navigate = useNavigate();
  const here = useLocation().pathname;
  const closing = useClosingPaused(pid, true);
  const giveUp = closing.paused && <GiveUpClosing pid={pid} onDone={onGivenUp ?? (() => navigate(here, { replace: true, state: CLOSING_GIVEN_UP }))} />;
  if (closing.checking) return <Skeleton />;
  if (paused && !stayed) {
    return <><BudgetPausedCard scope="project" {...(closing.note && { note: closing.note })} spentUsd={paused.spent_usd} limitUsd={paused.limit_usd} onStay={() => setStayed(true)}
      onRaise={(limit) => raise.mutateAsync(limit).then(() => {})} />{giveUp}</>;
  }
  return (
    <><Notice tone="warn" title="已暫停：花費到上限了"
      actions={<Button small onClick={() => (paused ? setStayed(false) : void refresh())}>{paused ? "調高上限並繼續" : "重新讀取金額"}</Button>}>
      <p>目前的結果都已保存。</p>
      {closing.note && <p>{closing.note}</p>}
    </Notice>{giveUp}</>
  );
}

const GATE_PAGE: Record<string, string> = {
  confirm_brief: "intake", select_pain: "pains", debate_decide: "debate", expert_decide: "gap",
  evidence: "evidence", select_mvp: "concept", select_style: "style", trial: "prototype",
};

/** 把關點編號是亂數，要查它的種類才知道去哪一頁；查不到回專案總覽。 */
export async function gatePath(pid: string, checkpointId: string | null | undefined): Promise<string> {
  const gates = await api<{ id: string; kind: string }[]>(`/projects/${pid}/checkpoints`).catch(() => []);
  const page = GATE_PAGE[gates.find((g) => g.id === checkpointId)?.kind ?? ""];
  return page ? `/projects/${pid}/discovery/${page}` : `/projects/${pid}`;
}
