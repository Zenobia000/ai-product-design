/** 改版與結案各頁共用的查詢與小元件（線 B）。 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "react-router";
import { api, post } from "../../shared/api/client";
import { projectKey, useProject } from "../../shared/api/queries";
import type { Schemas } from "../../shared/api/types";
import { BudgetPausedCard, Button, LinkButton, Notice } from "../../shared/ui";

export const useDoc = <T,>(pid: string, key: (string | number)[], path: string, enabled = true) =>
  useQuery({ queryKey: [...projectKey(pid), ...key], queryFn: () => api<T>(`/projects/${pid}${path}`), enabled });

export const useRefresh = (pid: string) => {
  const client = useQueryClient();
  return () => client.invalidateQueries({ queryKey: projectKey(pid) });
};

/** 花費到專案上限：暫停卡。金額只能從專案快照取得，沒有就只寫文字。 */
export function ProjectPaused({ pid }: { pid: string }) {
  const paused = useProject(pid).data?.paused;
  const refresh = useRefresh(pid);
  const raise = useMutation({ mutationFn: (limit_usd: number) => post<Schemas["BudgetState"]>(`/projects/${pid}/budget`, { limit_usd }), onSuccess: () => void refresh() });
  const [stayed, setStayed] = useState(false);
  if (paused && !stayed) {
    return <BudgetPausedCard scope="project" spentUsd={paused.spent_usd} limitUsd={paused.limit_usd} onStay={() => setStayed(true)}
      onRaise={(limit) => raise.mutateAsync(limit).then(() => {})} />;
  }
  return (
    <Notice tone="warn" title="已暫停：花費到上限了"
      actions={<Button small onClick={() => (paused ? setStayed(false) : void refresh())}>{paused ? "調高上限並繼續" : "重新讀取金額"}</Button>}>
      <p>目前的結果都已保存。</p>
    </Notice>
  );
}

export function ClosedNotice() {
  const { pid = "" } = useParams();
  return <Notice tone="info" title="專案已結案，重新打開後才能修改" actions={<LinkButton to={`/projects/${pid}/iteration/closing-prd`}>看結案 PRD</LinkButton>} />;
}

export const useClosed = (pid: string) => useProject(pid).data?.phase === "closed";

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
