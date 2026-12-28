/**
 * 重新產生這一步（mvp-screens.md §2.5；API 見 docs/06_api/MVP-regenerate-steps.md）。
 * 只有後端在把關點 context 給了 attempt 才出現按鈕：還沒支援的後端不會看到任何東西。
 */
import { resultName } from "../../shared/ui/names";
import { createContext, useContext, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, post } from "../../shared/api/client";
import { projectKey } from "../../shared/api/queries";
import { Button } from "../../shared/ui/Button";
import { Dialog } from "../../shared/ui/Dialog";
import { TextField } from "../../shared/ui/Field";
import { Notice } from "../../shared/ui/Notice";
import { RegenerateDialog } from "../../shared/ui/RegenerateDialog";
import { knownReason } from "../../shared/ui/reasonText";
import { writeError, useRaiseBudget } from "./data";
import type { Checkpoint, Project } from "./types";

export const REGEN_STEPS: Partial<Record<string, { button: string; noun: string; redo: string; example: string; keeps?: string }>> = {
  select_pain: { button: "重新產生痛點", noun: "痛點", redo: "重新做一次研究：找公開貼文、整理痛點、比較競品", example: "例如：多找學生的意見、加上「面交」這個關鍵字" },
  debate_decide: { button: "重新產生辯論", noun: "辯論", redo: "重新產生人設與辯論", example: "例如：加入賣家的角度" },
  select_mvp: { button: "重新產生概念書", noun: "概念書", redo: "重新整理功能範圍與概念書", example: "例如：範圍再小一點，先不做付款" },
  select_style: { button: "重新產生風格提案", noun: "風格提案", redo: "重新安排頁面與版面，再給三個提案", example: "例如：首頁東西太多，把搜尋放最上面",
    keeps: "三種風格的顏色和字級不會變。想改顏色或字級，選好風格後寫在「選好後要微調什麼？」。" },
};

export type RegenInfo = { attempt?: number; regen_note?: string | null; regen_failure?: { kind: string; message?: string; note: string } | null };
export const regenInfo = (gate: Checkpoint | undefined): RegenInfo => (gate?.context ?? {}) as RegenInfo;

/**
 * 勾選跟著把關點走：重新產生後選項編號可能和上次一樣、內容卻不同，換了把關點就當沒勾。
 * 失敗退回來的新把關點內容沒變（attempt 不變），沿用原本的勾選；成功過一次 attempt 就加 1，
 * 更早的勾選不會在下一次失敗時跑回來。回傳的函式給某個把關點取得 [值, 設定]。
 */
export function usePicks() {
  const [state, setState] = useState<{ gate: string; attempt: number | undefined; ids: string[] }>({ gate: "", attempt: undefined, ids: [] });
  return (gate: Checkpoint, initial: string[] = []) => {
    const { attempt, regen_failure } = regenInfo(gate);
    const same = state.gate === gate.id || (Boolean(regen_failure) && state.attempt === attempt);
    const ids = same ? state.ids.filter((id) => gate.options.some((o) => o.id === id)) : initial;
    return [ids, (next: string[]) => setState({ gate: gate.id, attempt, ids: next })] as const;
  };
}

/** 這一步現在能不能重新產生；能的話給打開對話框的方法（頁面內的第二顆按鈕用）。 */
export const RegenContext = createContext<{ label: string; open(): void } | null>(null);
export const useRegen = () => useContext(RegenContext);

/** 報告彈窗左欄最後的同一顆按鈕：先關報告再開對話框，不疊兩層。 */
export function RegenInReport({ close }: { close(): void }) {
  const regen = useRegen();
  return regen && <div><Button small onClick={() => { close(); regen.open(); }}>{regen.label}</Button></div>;
}

/** 後端與模型看到的同一個上限（agents/common/regen.MAX_NOTE）。 */
const NOTE_MAX = 1000;

type Preview = { estimated_cost_usd: number | null; remaining_usd: number | null; will_mark_stale: string[]; blocked_reason: string | null };
const usd = (n: number) => `US$${n.toFixed(2)}`;

export function useRegenerate(pid: string, checkpointId: string | undefined) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (note: string) => post(`/projects/${pid}/checkpoints/${checkpointId}/regenerate`, { note }),
    onSettled: () => client.invalidateQueries({ queryKey: projectKey(pid) }),
  });
}

export function RegenDialog({ pid, gate, initialNote, onClose }: { pid: string; gate: Checkpoint; initialNote: string; onClose(): void }) {
  const step = REGEN_STEPS[gate.kind as string]!;
  const regenerate = useRegenerate(pid, gate.id);
  // 送出後舊把關點就失效了，再查只會 409；按下時就停用，比事件觸發的重讀早
  const [sending, setSending] = useState(false);
  const preview = useQuery({
    queryKey: [...projectKey(pid), "regenerate", gate.id],
    queryFn: () => api<Preview>(`/projects/${pid}/checkpoints/${gate.id}/regenerate-preview`),
    enabled: !sending,
  });
  const p = preview.data;
  const cost = p?.estimated_cost_usd;
  return (
    <RegenerateDialog title={step.button} hint={step.example} initialNote={initialNote} noteRequired maxLength={NOTE_MAX}
      busy={regenerate.isPending} error={regenerate.isError ? writeError(regenerate.error) : undefined}
      blockedReason={p ? (p.blocked_reason ?? undefined) : preview.isError ? "讀不到影響範圍" : "讀取影響範圍中"}
      onConfirm={(note) => { setSending(true); regenerate.mutate(note, { onSuccess: onClose, onError: () => setSending(false) }); }} onClose={onClose}>
      {preview.isError && <Notice tone="warn" title="讀不到影響範圍" level={3} actions={<Button small onClick={() => void preview.refetch()}>再試一次</Button>} />}
      {p && (
        <>
          {step.keeps && <p>{step.keeps}</p>}
          <p>重新產生後</p>
          <ul>
            <li>{step.redo}，完成後再請你決定</li>
            <li>決定卡上已勾選的項目會清空</li>
            <li>這次的結果會保留，畫面上目前還不能查看</li>
            {p.will_mark_stale.length > 0 && <li>這些結果會標成「依舊版產生」：{[...new Set(p.will_mark_stale.map(resultName))].join("、")}</li>}
          </ul>
          <p>會花費 AI 額度，{cost == null ? "沒有過去的花費可以參考" : cost < 0.01 ? "預估不到 US$0.01" : `預估 ${usd(cost)}`}</p>
          {cost != null && p.remaining_usd != null && cost > p.remaining_usd && <Notice tone="warn" title={`剩餘額度 ${usd(p.remaining_usd)}，可能會在途中暫停`} level={3} />}
        </>
      )}
    </RegenerateDialog>
  );
}

/** 失敗原因：只寫看得懂的話；完整錯誤在後端日誌。 */
const reason = (f: NonNullable<RegenInfo["regen_failure"]>) =>
  f.kind === "refused" ? "AI 不處理這個說明，請換個說法" : (knownReason(f.kind) ?? f.message ?? "原因不明");

export function RegenResult({ gate, onRetry }: { gate: Checkpoint; onRetry(note: string): void }) {
  const { regen_failure: failure, regen_note: note } = regenInfo(gate);
  if (failure?.kind === "budget") return null; // 到上限的處理放在決定卡上方
  if (failure) {
    return (
      <Notice tone="bad" title={failure.kind === "bug" ? "系統出錯，沒有重新產生" : "重新產生沒有完成"} live="alert" actions={<Button small onClick={() => onRetry(failure.note)}>再試一次</Button>}>
        {failure.kind !== "bug" && <p>{reason(failure)}</p>}
        <p>上一次的結果沒有被改動，可以照舊決定。</p>
      </Notice>
    );
  }
  return note ? <Notice tone="info" title="已依你的說明重新產生" live="status"><p>你的說明：{note}</p></Notice> : null;
}

/** 花費到上限：舊結果照樣可以決定；要再做一次得先在對話框填新上限。 */
export function RegenBudget({ p, gate }: { p: Project; gate: Checkpoint }) {
  const { regen_failure: failure } = regenInfo(gate);
  const [open, setOpen] = useState(false);
  if (failure?.kind !== "budget") return null;
  return (
    <>
      <Notice tone="warn" title="花費到上限，這次沒有重新產生" live="alert" actions={<Button small onClick={() => setOpen(true)}>調高上限</Button>}>
        <p>上一次的結果可以照舊決定。</p>
      </Notice>
      {open && <RaiseDialog p={p} gate={gate} note={failure.note} onClose={() => setOpen(false)} />}
    </>
  );
}

function RaiseDialog({ p, gate, note, onClose }: { p: Project; gate: Checkpoint; note: string; onClose(): void }) {
  const [value, setValue] = useState("");
  const raise = useRaiseBudget(p.id);
  const regenerate = useRegenerate(p.id, gate.id);
  const limit = p.usage?.limit_usd;
  const next = Number(value);
  const busy = raise.isPending || regenerate.isPending;
  const error = raise.error ?? regenerate.error;
  const blocked = next > 100 ? "上限最多 US$100" : next > (limit ?? 0) ? undefined : "填比目前高的金額";
  return (
    <Dialog title="調高上限" size="sm" busy={busy} dirty={value !== ""} onClose={onClose}
      onSubmit={() => { if (!blocked) raise.mutate(next, { onSuccess: () => regenerate.mutate(note, { onSuccess: onClose }) }); }}
      footer={<><Button busy={busy} onClick={onClose}>先不要</Button><Button type="submit" variant="primary" busy={busy} blockedReason={blocked}>{busy ? "送出中" : "調高並重新產生"}</Button></>}>
      {limit != null && <p>目前上限 {usd(limit)}。</p>}
      <TextField label="新的上限（US$）" inputMode="decimal" value={value} onChange={(e) => setValue(e.target.value)} />
      <p>你的說明：{note}</p>
      {error && <Notice tone="bad" title={writeError(error)} live="alert" level={3} />}
    </Dialog>
  );
}
