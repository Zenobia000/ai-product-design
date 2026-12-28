/** 0→1 各頁共用的讀取與寫入。 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigate, useSearchParams } from "react-router";
import { ApiFailure, api, post } from "../../shared/api/client";
import { useProject, projectKey } from "../../shared/api/queries";
import { attachmentBody, type AttachmentValue } from "../../shared/ui/Attachments";
import { compose } from "./compose";
import type { Checkpoint, CheckpointKind, Project, ReopenPreview } from "./types";

export const useDiscovery = (pid: string) => useQuery({ queryKey: [...projectKey(pid), "discovery"], queryFn: () => compose(pid) });

/** 目前還沒決定的某種把關點。kind 包含型別檔沒列的 select_pain 等。 */
export const pendingOf = (p: Project, kind: string): Checkpoint | undefined =>
  [...p.checkpoints].reverse().find((c) => (c.kind as string) === kind && c.status === "pending" && !c.superseded);
export const decidedOf = (p: Project, kind: string): Checkpoint | undefined =>
  [...p.checkpoints].reverse().find((c) => (c.kind as CheckpointKind | string) === kind && c.status === "decided" && !c.superseded);

/** 當時決定了什麼：使用者寫的字，或選項名稱。 */
export const decisionText = (c: Checkpoint): string =>
  c.user_decision?.text || c.options.filter((o) => c.user_decision?.option_ids.includes(o.id)).map((o) => o.label).join("、") || "已決定";

/** 有代碼的錯誤是後端寫給使用者看的話（例如有一輪內測在跑、專案已結案）；其他情況結果不明。 */
export const writeError = (error: unknown): string =>
  error instanceof ApiFailure && error.code ? error.message : "沒有收到結果，請先重新讀取";

function useWrite<V>(pid: string, write: (value: V) => Promise<unknown>) {
  const client = useQueryClient();
  return useMutation({ mutationFn: write, onSettled: () => client.invalidateQueries({ queryKey: projectKey(pid) }) });
}

export const useDecide = (pid: string) => {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const project = useProject(pid).data;
  const revising = project?.phase === "iteration" && ["select_mvp", "select_style"].includes(project.pending_action?.kind ?? "");
  // 做過人設後在原型頁直接寫的修改算一次改版：結果在 P17／P18，原型頁沒有入口可以過去
  const trialInTesting = project?.phase !== "discovery" && project?.pending_action?.kind === "trial";
  return useWrite(pid, async ({ checkpointId, optionIds, text }: { checkpointId: string; optionIds: string[]; text?: string }) => {
    await post(`/projects/${pid}/checkpoints/${checkpointId}/decision`, { option_ids: optionIds, ...(text && { text }) });
    // 改版途中過來決定的（P17），送出後回改版頁
    if (revising || (trialInTesting && optionIds.includes("revise")) || params.get("from") === "revising") void navigate(`/projects/${pid}/iteration/revising`);
  });
};

export type Outgoing = { content: string; answers?: Record<string, string | string[]>; startNow?: boolean; attached?: AttachmentValue };
export const useSend = (pid: string) =>
  useWrite(pid, ({ content, answers, startNow, attached }: Outgoing) =>
    post(`/projects/${pid}/messages`, { content, ...(answers && { answers }), ...(startNow && { start_now: true }), ...(attached && attachmentBody(attached)) }));

export const useRaiseBudget = (pid: string) => useWrite(pid, (limit_usd: number) => post(`/projects/${pid}/budget`, { limit_usd }));

export const useReopen = (pid: string) =>
  useWrite(pid, ({ checkpointId, reason }: { checkpointId: string; reason?: string | undefined }) =>
    post(`/projects/${pid}/checkpoints/${checkpointId}/reopen`, { acknowledge_cost: true, ...(reason && { reason }) }));

/** 送出重做後舊把關點就失效了，再查只會 409：送出期間停用，事件觸發的重讀才不會查它。 */
export const useReopenPreview = (pid: string, checkpointId: string | null, sending: boolean) =>
  useQuery({
    queryKey: [...projectKey(pid), "reopen", checkpointId],
    queryFn: () => api<ReopenPreview>(`/projects/${pid}/checkpoints/${checkpointId}/reopen-preview`),
    enabled: Boolean(checkpointId) && !sending,
  });

export function useRetry(pid: string) {
  const client = useQueryClient();
  return useMutation({ mutationFn: () => post(`/projects/${pid}/retry`), onSettled: () => client.invalidateQueries({ queryKey: projectKey(pid) }) });
}
