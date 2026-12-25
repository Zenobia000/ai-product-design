/** 左欄與階段列由專案狀態推出來，頁面不自己組（mvp-screens.md §3.1、§3.2）。 */
import type { Flow, ProjectSummary, StageKey } from "../shared/api/types";
import type { StageItem } from "../shared/ui/StageRail";

export type NavId = "overview" | "requirements" | "research" | "design" | "prototype" | "verification" | "decisions" | "delivery";
export type NavItem = { id: NavId; label: string; to?: string; current?: boolean; state: "open" | "locked" | "soon" | "skipped"; reason?: string; waiting?: boolean; stale?: boolean };

const ORDER: StageKey[] = ["clarify", "research", "design", "develop", "verify"];

/** 0→1 專案目前走到第幾站；做完 0→1 後回 ORDER.length。 */
function reached(project: ProjectSummary): number {
  if (project.phase !== "discovery") return ORDER.length;
  const current = project.stages.find((s) => s.status !== "done" && s.status !== "pending");
  return current ? ORDER.indexOf(current.key) : 0;
}

const PENDING_PAGE: Record<string, string> = {
  confirm_brief: "discovery/intake", select_pain: "discovery/pains", debate_decide: "discovery/debate", expert_decide: "discovery/gap",
  evidence: "discovery/evidence", select_mvp: "discovery/concept", select_style: "discovery/style", trial: "discovery/prototype",
};

const BACK_NAME: Record<string, string> = {
  confirm_brief: "產品需求", select_pain: "痛點研究", debate_decide: "人設辯論", expert_decide: "競品缺口與專家問卷",
  evidence: "真人資料", select_mvp: "產品概念書", select_style: "設計方案", trial: "開發原型",
};

/** 失敗時可以回去重做的上一步：最近一個已決定、還有效的把關點。 */
export function lastDecided(projectId: string, checkpoints: { kind: string; status: string; superseded?: boolean | null }[]): { path: string; name: string } | undefined {
  const last = [...checkpoints].reverse().find((c) => c.status === "decided" && !c.superseded && PENDING_PAGE[c.kind]);
  return last && { path: `/projects/${projectId}/${PENDING_PAGE[last.kind]}`, name: BACK_NAME[last.kind]! };
}

/** 等使用者處理的那一頁；沒有等待事項回 undefined。 */
export function pendingPath(project: ProjectSummary): string | undefined {
  const action = project.pending_action;
  if (!action) return undefined;
  return `/projects/${project.id}/${PENDING_PAGE[action.kind] ?? (action.type === "answer" ? "discovery/intake" : "discovery/prototype")}`;
}

/** 每個左欄項目擁有哪些子路由（mvp-screens.md §1.1）。 */
const OWNS: Record<NavId, RegExp | null> = {
  overview: /^$/, requirements: /^\/discovery\/(intake|concept)/, research: /^\/discovery\/(pains|debate|gap|evidence)/,
  design: /^\/(discovery\/style|iteration\/(proposals|revising|revisions))/, prototype: /^\/(discovery\/prototype|testing\/)/,
  verification: null, decisions: null, delivery: /^\/iteration\/closing-prd/,
};

/** 做過至少一輪內測：改原型要走改版流程，才會留下紀錄。 */
export const isTested = (project: ProjectSummary, flow?: Flow): boolean =>
  // 上傳專案跑完第一輪後 phase 仍是 testing，要看 /flow 能不能產生方案
  project.phase === "iteration" || project.phase === "closed" || Boolean(flow?.actions?.some((a) => a === "propose" || a === "select_proposal"));

export function buildNav(project: ProjectSummary, flow?: Flow, pathname = ""): NavItem[] {
  const base = `/projects/${project.id}`;
  const upload = project.mode === "1to100";
  const at = reached(project);
  const tested = isTested(project, flow);

  const discovery = (id: NavId, label: string, path: string, stage: number, before: string): NavItem => {
    if (upload) return { id, label, state: "skipped", reason: "這個專案沒有這一步" };
    if (at < stage) return { id, label, state: "locked", reason: `先完成 ${before}` };
    return { id, label, state: "open", to: `${base}/discovery/${path}` };
  };

  const design: NavItem = tested
    ? { id: "design", label: "設計方案", state: "open", to: `${base}/iteration/proposals` }
    : upload
      ? { id: "design", label: "設計方案", state: "locked", reason: "先完成一輪內測" }
      : discovery("design", "設計方案", "style", 2, "研究");

  const prototype: NavItem = upload || project.phase !== "discovery"
    ? { id: "prototype", label: "開發原型", state: "open", to: `${base}/testing/personas` }
    : discovery("prototype", "開發原型", "prototype", 3, "設計");

  const items: NavItem[] = [
    { id: "overview", label: "專案總覽", state: "open", to: base },
    discovery("requirements", "產品需求", "intake", 0, ""),
    discovery("research", "研究中心", "pains", 1, "需求"),
    design,
    prototype,
    { id: "verification", label: "測試驗證", state: "soon", reason: "真人測試，尚未開放" },
    { id: "decisions", label: "決策紀錄", state: "soon", reason: "尚未開放" },
    project.phase === "closed"
      ? { id: "delivery", label: "交付文件", state: "open", to: `${base}/iteration/closing-prd` }
      : { id: "delivery", label: "交付文件", state: "locked", reason: "先完成結案" },
  ];
  const sub = pathname.startsWith(base) ? pathname.slice(base.length).replace(/\/$/, "") : null;
  return items.map((item) => ({ ...item, current: sub !== null && Boolean(OWNS[item.id]?.test(sub)) }));
}

export function buildStages(project: ProjectSummary, pathname = ""): StageItem[] {
  const stages = stagesOf(project);
  // 改版頁（P16～P18）亮「設計」
  if (project.phase === "closed" || !/\/iteration\/(proposals|revising|revisions)/.test(pathname)) return stages;
  return stages.map((s) => (s.id === "design" ? { ...s, state: "current" } : s.id === "develop" && s.state === "current" ? { ...s, state: "done" } : s));
}

function stagesOf(project: ProjectSummary): StageItem[] {
  const base = `/projects/${project.id}`;
  const upload = project.mode === "1to100";
  const last: Record<StageKey, string> = {
    clarify: `${base}/discovery/intake`, research: `${base}/discovery/concept`, design: `${base}/discovery/style`,
    develop: `${base}/discovery/prototype`, verify: base,
  };
  return ORDER.map((id, index): StageItem => {
    // 「測試」指真人測試，MVP 一律未開始。上傳專案的前三站沒做過，不可打勾。
    if (id === "verify") return { id, state: "idle" };
    if (upload && index < 3) return { id, state: "skipped" };
    if (project.phase === "closed") return { id, state: "done", to: upload ? `${base}/testing/personas` : last[id] };
    if (project.phase !== "discovery") {
      return id === "develop" ? { id, state: "current", to: `${base}/testing/personas` } : { id, state: "done", to: last[id] };
    }
    // 原型做好在等確認時，後端把各站都記成完成；這時仍停在「開發」
    if (id === "develop" && project.pending_action?.kind === "trial") return { id, state: "waiting", to: last[id] };
    const status = project.stages.find((s) => s.key === id)?.status ?? "pending";
    const active = status === "running" || status === "waiting" || status === "failed";
    const state = active && project.paused ? "paused" : status === "running" ? "current" : status === "pending" ? (upload && id === "develop" ? "current" : "idle") : status;
    return { id, state, ...(state !== "idle" && { to: upload ? `${base}/testing/personas` : last[id] }) };
  });
}
