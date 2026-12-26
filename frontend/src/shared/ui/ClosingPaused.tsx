/** 停在花費上限的是結案時：任何一張專案暫停卡都要先說「會接著結案」，並且可以放棄。 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, post } from "../api/client";
import { projectKey } from "../api/queries";
import type { Schemas } from "../api/types";
import { Button } from "./Button";
import { Notice } from "./Notice";

type Prd = Schemas["ClosingPrd"];
export const CLOSING_GIVEN_UP = { notice: "已放棄這次結案，專案還沒結案" };

/** 讀到以前是 checking，先不要給「調高上限」。note 放進暫停卡。 */
export function useClosingPaused(pid: string, on: boolean) {
  const query = useQuery({ queryKey: [...projectKey(pid), "closing-prd"], queryFn: () => api<Prd>(`/projects/${pid}/iteration/closing-prd`), enabled: on });
  const paused = on && query.data?.job?.status === "paused_budget";
  const note = paused ? "調高上限後會接著產生 PRD 並結案。" : on && query.isError ? "讀不到停下的是哪一項。如果是結案，調高上限後會接著產生 PRD 並結案。可以先重新整理頁面確認。" : undefined;
  return { checking: on && query.isPending, paused, note };
}

export function GiveUpClosing({ pid, onDone }: { pid: string; onDone(left: Prd): void | Promise<void> }) {
  const client = useQueryClient();
  const cancel = useMutation({
    mutationFn: () => post<Prd>(`/projects/${pid}/iteration/closing-prd/cancel`),
    onSuccess: async (left) => { await client.invalidateQueries({ queryKey: projectKey(pid) }); await onDone(left); },
  });
  return (
    <>
      <p>不想現在結案？放棄後專案維持未結案，可以繼續內測或改版。這次填的意見不會保留，已花的費用不會退回。</p>
      <Button busy={cancel.isPending} onClick={() => cancel.mutate()}>{cancel.isPending ? "處理中" : "放棄這次結案"}</Button>
      {cancel.error && <Notice tone="bad" title="沒有放棄成功，請再按一次" live="alert" />}
    </>
  );
}
