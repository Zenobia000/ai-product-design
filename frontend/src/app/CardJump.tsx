/** 手機寬度時決定卡在內容之後：h1 下放一行跳轉連結（mvp-screens.md §3.1）。 */
import { createContext, useContext } from "react";

export type CardTarget = { label: string; go(): void } | null;
export const CardContext = createContext<CardTarget>(null);

export function CardJump() {
  const card = useContext(CardContext);
  if (!card) return null;
  return <a href="#card" style={{ display: "flex", alignItems: "center", minHeight: 44 }} onClick={(e) => { e.preventDefault(); card.go(); }}>{card.label}</a>;
}
