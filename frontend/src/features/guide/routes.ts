/** 後端回的頁面詞與引用 → 前端實際網址（GUIDE-api-draft §2.1：route 是頁面詞，由前端對到路由）。
 *  回 null＝這個畫面本輪還沒做（按鈕停用並標「尚未開放」、引用顯示為不可點的標籤）。 */
import type { Citation, GuidePage } from "../../api/manual";

const PAGE: Partial<Record<GuidePage, string>> = {
  plan: "plan/view",
  evidence: "evidence",
  redesign: "redesign",
};

export function pageRoute(pid: string, page: GuidePage | null | undefined): string | null {
  const p = page ? PAGE[page] : undefined;
  return p ? `/projects/${pid}/${p}` : null;
}

/** 引用回查：hash 指向畫面上該物件的 id，AppShell 會把焦點移過去。 */
export function citationRoute(pid: string, c: Citation): string | null {
  switch (c.kind) {
    case "evidence":
      return `/projects/${pid}/evidence#evidence-${c.id}`;
    case "issue":
      return `/projects/${pid}/evidence/issues/${c.id}#ai-${c.id}`;
    case "test_plan":
      return `/projects/${pid}/plan/view?plan=${c.id}#plan-detail`;
    case "redesign_proposal":
      return `/projects/${pid}/redesign/${c.id}`;
    default:
      return null;
  }
}

export const AI_PREFIX = "AI 觀察・不是證據";
export function citationStyle(c: Citation): "human" | "ai" | "obj" {
  if (c.label.startsWith(AI_PREFIX)) return "ai";
  if (c.kind === "evidence") return "human";
  return "obj";
}

/** 修改目標的頁面詞（送 page 用，只影響上下文排序） */
export function pageOf(pathname: string): GuidePage | null {
  if (/\/plan(\/|$)/.test(pathname)) return "plan";
  if (/\/evidence(\/|$)/.test(pathname)) return "evidence";
  if (/\/redesign(\/|$)/.test(pathname)) return "redesign";
  return null;
}
