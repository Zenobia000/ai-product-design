/** 循環用元件（mvp-screens.md §2、§3.8）。 */
import { ApiFailure } from "../api/client";
import { useState } from "react";
import { Button } from "./Button";
import { Dialog } from "./Dialog";
import { TextArea, TextField } from "./Field";
import { Notice } from "./Notice";
import { Skeleton } from "./States";
import { usd } from "../time";
import s from "./Loop.module.css";
import { resultName } from "./names";

export type ReopenPreview = { rerun: { label: string; pastCostUsd?: number | undefined }[]; stale: { kind: string; version?: number | null | undefined }[]; estimatedUsd?: number | undefined; remainingUsd?: number | undefined; blockedReason?: string | undefined };
export type ReopenDialogProps = { step: string; current: string; preview: ReopenPreview | "loading" | "error"; onConfirm(reason?: string): Promise<void>; onClose(): void; onRetry?(): void };

export function ReopenDialog({ step, current, preview, onConfirm, onClose, onRetry }: ReopenDialogProps) {
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState(false);
  const data = typeof preview === "object" ? preview : null;
  const stale = [...new Set(data?.stale.map((x) => resultName(x.kind) + (x.version ? `（v${x.version}）` : "")))];
  const submit = () => { setBusy(true); setFailed(false); onConfirm(reason.trim() || undefined).then(onClose, () => { setBusy(false); setFailed(true); }); };
  const overBudget = data?.estimatedUsd !== undefined && data.remainingUsd !== undefined && data.estimatedUsd > data.remainingUsd;
  return (
    <Dialog title={`重做「${step}」`} busy={busy} onClose={onClose}
      footer={<>
        <Button busy={busy} data-autofocus onClick={onClose}>先不要</Button>
        <Button variant="primary" busy={busy} blockedReason={data ? data.blockedReason : true} onClick={submit}>{busy ? "送出中" : "確認重做"}</Button>
      </>}>
      {current && <p><b>目前的選擇：</b>{current}</p>}
      {preview === "loading" && <Skeleton label="正在讀取影響" lines={2} />}
      {preview === "error" && <Notice tone="bad" title="讀不到重做的影響" live="alert" actions={onRetry && <Button small onClick={onRetry}>再試一次</Button>} level={3} />}
      {data && (
        <>
          <section className={s.group}>
            <h3>會標成舊版的結果</h3>
            {stale.length ? <ul>{stale.map((x) => <li key={x}>{x}</li>)}</ul> : <p>沒有。</p>}
          </section>
          <section className={s.group}>
            <h3>會重跑的工作</h3>
            {data.rerun.length ? <ul>{data.rerun.map((x) => <li key={x.label}>{x.label}{x.pastCostUsd !== undefined && `（上次花費 ${usd(x.pastCostUsd)}）`}</li>)}</ul> : <p>不會自動重跑。</p>}
          </section>
          <p>{data.estimatedUsd === undefined ? "沒有過去的花費可以參考" : `預估花費 ${usd(data.estimatedUsd)}`}</p>
          {overBudget && <Notice tone="warn" title="可能會在途中暫停">預估超過剩餘額度。</Notice>}
          <TextArea label="原因（選填）" value={reason} onChange={(e) => setReason(e.target.value)} />
        </>
      )}
      {failed && <Notice tone="bad" title="沒有收到結果，請先重新讀取" live="alert" />}
    </Dialog>
  );
}

export type StaleBannerProps = { reasons: string[]; rerunLabel?: string; estimatedUsd?: number | undefined; onRerun(): void; onDiff?(): void };

/** reasons＝文件的 stale_reasons[].message（契約沒有變更時間）。 */
export const StaleBanner = ({ reasons, rerunLabel = "依新版重跑", estimatedUsd, onRerun, onDiff }: StaleBannerProps) => (
  <Notice tone="warn" title="這份結果依舊版產生"
    actions={<><Button small onClick={onRerun}>{rerunLabel}</Button>{onDiff && <Button small variant="quiet" onClick={onDiff}>看改了什麼</Button>}</>}>
    <ul>{reasons.map((r) => <li key={r}>{r}</li>)}</ul>
    <p>你可以先看舊結果，或依新內容重跑。{estimatedUsd === undefined ? "沒有過去的花費可以參考" : `重跑預估花費 ${usd(estimatedUsd)}`}</p>
  </Notice>
);

export type BudgetPausedCardProps = {
  /** project＝專案上限；run＝這一輪內測的上限 */
  scope: "project" | "run";
  note?: string;
  spentUsd: number;
  limitUsd: number;
  onRaise(limitUsd: number): Promise<void>;
  onStay(): void;
};

export function BudgetPausedCard({ scope, note, spentUsd, limitUsd, onRaise, onStay }: BudgetPausedCardProps) {
  const [value, setValue] = useState(limitUsd.toFixed(2));
  const [error, setError] = useState<string>();
  const [busy, setBusy] = useState(false);
  const submit = () => {
    const next = Number(value);
    if (!(next > spentUsd)) return setError("新上限要大於已花金額");
    setError(undefined);
    setBusy(true);
    onRaise(next).catch((e: unknown) => { setBusy(false); setError(e instanceof ApiFailure ? e.message : "沒有收到結果，請先重新讀取"); });
  };
  return (
    <div data-card="paused">
      <Notice tone="warn" title="已暫停：花費到上限了"
        actions={<><Button onClick={onStay}>先停在這裡看目前結果</Button><Button variant="primary" busy={busy} onClick={submit}>{busy ? "送出中" : "調高上限並繼續"}</Button></>}>
        <p>已花 {usd(spentUsd)}／{scope === "run" ? "本輪上限" : "專案上限"} {usd(limitUsd)}。目前的結果都已保存。</p>
        {note && <p>{note}</p>}
        <TextField label="新的上限（US$）" inputMode="decimal" value={value} error={error} onChange={(e) => setValue(e.target.value)} />
      </Notice>
    </div>
  );
}
