/** 目前頁面上「可以請 AI 修改的草稿」（ADR-010 U2：0→1 研究設定、測試計畫、未審核的交付物）。
 *  頁面登記後，AI 面板才出現「請 AI 修改這份草稿」模式，送出時帶 target_ref（GUIDE-api-draft §2.3：mode 由前端決定）。 */
import { createContext, useContext, useEffect } from "react";
import type { Ref } from "../api/manual";

export interface GuideTarget {
  ref: Ref;
  /** 給人看的名稱，例：「測試計畫 v1」 */
  label: string;
}
export interface GuideTargetContextValue {
  target: GuideTarget | null;
  setTarget: (t: GuideTarget | null) => void;
}
export const GuideTargetContext = createContext<GuideTargetContextValue>({ target: null, setTarget: () => {} });
export const useCurrentGuideTarget = () => useContext(GuideTargetContext).target;

/** 頁面呼叫：登記目前草稿（null＝沒有）；離開頁面自動取消。 */
export function useGuideTarget(target: GuideTarget | null): void {
  const { setTarget } = useContext(GuideTargetContext);
  const key = target ? `${target.ref.id}@${target.ref.version}|${target.label}` : "";
  useEffect(() => {
    setTarget(target);
    return () => setTarget(null);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, setTarget]);
}
