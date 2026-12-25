/** 「先前的修正沒有保留」提示，P11 與 P18 共用（mvp-screens.md P18）。和「沒做到」同時出現時合成一張。 */
import type { ReactNode } from "react";
import { Notice } from "./Notice";

export type LostFix = { version: number; text?: string | null | undefined };

// 欄位名稱待後端契約定案；型別檔有了之後只改這裡
export const lostFixesOf = (source: object | null | undefined): LostFix[] => (source as { lost_fixes?: LostFix[] | null } | null | undefined)?.lost_fixes ?? [];

export const lostFixName = (fix: LostFix) => (fix.text ? `v${fix.version} 修過：「${fix.text}」` : `v${fix.version} 的一項修正（沒有留下說明）`);
export const lostFixUnverified = (fix: LostFix) => (fix.text ? `v${fix.version} 修過的「${fix.text}」可能沒有保留` : `v${fix.version} 的一項修正（沒有留下說明）可能沒有保留`);

const WHY = "同一頁重新產生時沒有帶到，原本的問題可能又出現。";

export function LostFixes({ version, lost, notDone = [], advice, actions }: {
  version: number;
  lost: LostFix[];
  notDone?: { text: string; reason: string }[];
  /** 清單下的下一步建議；不給就不寫（已結案）。 */
  advice?: string | undefined;
  actions?: ReactNode;
}) {
  if (!lost.length && !notDone.length) return null;
  const missed = notDone.length > 0 && `有 ${notDone.length} 項沒做到`;
  const dropped = lost.length > 0 && `先前的 ${lost.length} 項修正沒有保留`;
  const both = Boolean(missed && dropped);
  const missedList = <ul>{notDone.map((n) => <li key={n.text}>{n.text}：{n.reason}</li>)}</ul>;
  const lostList = (
    <>
      <ul>{lost.map((f) => <li key={`${f.version}-${f.text}`}>{lostFixName(f)}</li>)}</ul>
      {advice && <p>{WHY}{advice}</p>}
    </>
  );
  return (
    <Notice tone="warn" title={`產生了 v${version}，但${[missed, dropped].filter(Boolean).join("，")}`} actions={actions}>
      {both
        ? <><h3>這次沒做到</h3>{missedList}<h3>先前修過、這版沒有保留</h3>{lostList}</>
        : <>{notDone.length > 0 && missedList}{lost.length > 0 && lostList}</>}
    </Notice>
  );
}
