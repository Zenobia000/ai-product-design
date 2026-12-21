/** guide 模組的查詢（docs/06_api/GUIDE-api-draft.md；後端合入前由 MSW／Playwright 攔截模擬）。TODO(gen) */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../../api/client";
import { ApiError } from "../../api/errors";
import type { ApplyOut, EditProposalOut, GuideMessageList, GuideStageOut, SendMessageIn, SendMessageOut } from "../../api/manual";

/** 等完整回覆、不串流；60 秒逾時（ADR-010 U4、草案 G10）。測試可以縮短。 */
export const GUIDE_TIMEOUT_MS = { value: 60_000 };

// guide 端點尚未出現在 OpenAPI：用未型別化呼叫；中介層（帳號、冪等鍵檢查、錯誤正規化）相同。
const raw = api as unknown as {
  GET: (path: string, init?: object) => Promise<{ data?: unknown }>;
  POST: (path: string, init?: object) => Promise<{ data?: unknown }>;
};

export const guideKeys = {
  stage: (pid: string) => ["projects", pid, "guide", "stage"] as const,
  messages: (pid: string) => ["projects", pid, "guide", "messages"] as const,
  proposal: (pid: string, id: string) => ["projects", pid, "guide", "proposals", id] as const,
};

export function useGuideStage(pid: string | undefined) {
  return useQuery({
    queryKey: guideKeys.stage(pid ?? ""),
    enabled: !!pid,
    retry: false,
    queryFn: async () => (await raw.GET(`/api/v1/projects/${pid}/guide/stage`)).data as GuideStageOut,
  });
}

export function useGuideMessages(pid: string | undefined) {
  return useQuery({
    queryKey: guideKeys.messages(pid ?? ""),
    enabled: !!pid,
    retry: false,
    queryFn: async () => ((await raw.GET(`/api/v1/projects/${pid}/guide/messages`)).data as GuideMessageList).items,
  });
}

export function useGuideProposal(pid: string, id: string | undefined, initial?: EditProposalOut | null) {
  return useQuery({
    queryKey: guideKeys.proposal(pid, id ?? ""),
    enabled: !!id,
    initialData: initial ?? undefined,
    queryFn: async () => (await raw.GET(`/api/v1/projects/${pid}/guide/proposals/${id}`)).data as EditProposalOut,
  });
}

/** 送出一句話，等完整回覆。逾時與停止用 Promise.race 判定（不依賴 fetch 能否被中斷）；
 *  signal 仍會傳下去，讓瀏覽器真的取消請求。AI 層面的失敗（UNAVAILABLE 等）是 201 回覆的 status，不是例外。 */
export function useSendGuideMessage(pid: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (input: SendMessageIn & { idempotencyKey: string; signal: AbortSignal }) => {
      const ctrl = new AbortController();
      let timer = 0;
      const onAbort = () => ctrl.abort();
      input.signal.addEventListener("abort", onAbort);
      const timeout = new Promise<never>((_, reject) => {
        timer = window.setTimeout(() => {
          ctrl.abort();
          reject(new ApiError(0, "timeout", "AI 沒有回應（逾時）"));
        }, GUIDE_TIMEOUT_MS.value);
      });
      const stopped = new Promise<never>((_, reject) => {
        if (input.signal.aborted) reject(new ApiError(0, "stopped", "已停止"));
        input.signal.addEventListener("abort", () => reject(new ApiError(0, "stopped", "已停止")));
      });
      const { idempotencyKey, signal: _s, ...body } = input;
      const request = raw
        .POST(`/api/v1/projects/${pid}/guide/messages`, {
          body,
          headers: { "Idempotency-Key": idempotencyKey },
          signal: ctrl.signal,
        })
        .then(({ data }) => data as SendMessageOut);
      try {
        const out = await Promise.race([request, timeout, stopped]);
        if (out.proposal) qc.setQueryData(guideKeys.proposal(pid, out.proposal.id), out.proposal);
        return out;
      } finally {
        window.clearTimeout(timer);
        input.signal.removeEventListener("abort", onAbort);
        request.catch(() => {}); // 被逾時或停止搶先時，吞掉之後的取消錯誤
      }
    },
    onSettled: () => {
      qc.invalidateQueries({ queryKey: guideKeys.messages(pid) });
      // AI 可用狀態依最近一次呼叫推算（草案 §2.1 ai.status）：送出後重抓
      qc.invalidateQueries({ queryKey: guideKeys.stage(pid) });
    },
  });
}

/** 套用修改建議（人工把關點）：只帶 expected_prev_version，不帶冪等鍵；目標已被改過回 409 stale_version。 */
export function useApplyProposal(pid: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (proposal: EditProposalOut) => {
      const { data } = await raw.POST(`/api/v1/projects/${pid}/guide/proposals/${proposal.id}/apply`, {
        body: { expected_prev_version: proposal.target_ref.version },
      });
      return data as ApplyOut;
    },
    onSettled: () => {
      // 套用後目標物件出了新版本：重抓這個專案的查詢（計畫、建議狀態、階段）
      qc.invalidateQueries({ queryKey: ["projects", pid] });
    },
  });
}
