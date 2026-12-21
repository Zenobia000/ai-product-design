/** E2E 共用 fixture：AI 管家（guide）後端尚未合入整合版，先在瀏覽器層攔截
 *  /api/v1/projects/{pid}/guide/** 並依 docs/06_api/GUIDE-api-draft.md（feat/guide-backend 1b04b03）回應；其他請求一律打真後端。
 *  後端完成後刪掉這個攔截，改打真的 API。TODO(guide-api) */
import { test as base, expect, type Page, type Route } from "@playwright/test";

export const API = "http://127.0.0.1:8010";

type Availability = "available" | "unavailable" | "budget_exceeded";
export interface GuideMock {
  availability: Availability;
}

const STAGES: Record<string, [string, string, string, boolean][]> = {
  one_to_hundred: [
    ["plan", "測試計畫", "plan", true], ["precheck", "AI 預檢", "precheck", false], ["triage", "證據判定", "evidence", true],
    ["redesign", "改版方案", "redesign", true], ["compare", "複測對照", "compare", false], ["deliver", "交付", "deliverables", false],
  ],
  zero_to_one: [["kickoff", "研究設定", "kickoff", false], ["triage", "證據判定", "evidence", true], ["direction", "方向決策", "direction", false], ["handoff", "交接", "handoff", false]],
};
const AI = { available: "available", unavailable: "unavailable", budget_exceeded: "budget_exhausted" } as const;

async function backend(path: string, user: string) {
  const r = await fetch(API + path, { headers: { "X-Demo-User": user } });
  return r.ok ? r.json() : null;
}

export async function installGuideMock(page: Page, mock: GuideMock) {
  const messages: Record<string, unknown[]> = {};
  const proposals: Record<string, Record<string, unknown>> = {};
  let seq = 0;
  await page.route(/\/api\/v1\/projects\/[^/]+\/guide\//, async (route: Route) => {
    const req = route.request();
    const url = new URL(req.url());
    const [, , , , pid, , ...rest] = url.pathname.split("/");
    const user = req.headers()["x-demo-user"] ?? "";
    const projects = (await backend("/api/v1/projects", user))?.items ?? [];
    const project = projects.find((p: { id: string }) => p.id === pid);
    if (!project) return route.fulfill({ status: 404, json: { error: { code: "not_found", message: "找不到專案", param: [] } } });
    const issues = (await backend(`/api/v1/projects/${pid}/issues`, user))?.items ?? [];
    const evidence = (await backend(`/api/v1/projects/${pid}/evidence?kind=human_observation`, user))?.items ?? [];
    const first = issues.find((i: { title: string }) => i.title === "找不到入口") ?? issues[0];
    const human = evidence.slice(0, 1).map((e: { id: string; version: number }) => ({ id: e.id, version: e.version, kind: "evidence", label: "P1 證言" }));
    const ai = first ? [{ id: first.id, version: first.version, kind: "issue", label: `AI 觀察・不是證據「${first.title}」` }] : [];
    const stage = () => {
      const list = STAGES[project.path];
      const ci = list.findIndex(([k]) => k === "triage");
      return {
        path: project.path,
        stages: list.map(([key, label, r, available], i) => ({ key, label, route: r, available, status: i < ci ? "done" : i === ci ? "current" : "upcoming" })),
        current_stage: "triage",
        summary: "目前在「證據判定」：還有候選問題沒有判定。",
        waiting_for: first ? { who: "研究員", what: "判定候選問題" } : null,
        next_actions: first ? [{ action_id: "act-triage", label: "前往判定候選問題", route: "evidence", detail: null }] : [],
        ai: { status: AI[mock.availability], reason: mock.availability === "available" ? null : "地端模型沒有回應", checked_at: null },
      };
    };
    const key = rest.join("/");
    if (req.method() === "GET" && key === "stage") return route.fulfill({ json: stage() });
    if (req.method() === "GET" && key === "messages") return route.fulfill({ json: { thread_id: "thread_default", items: messages[pid] ?? [] } });
    if (req.method() === "GET" && rest[0] === "proposals") return route.fulfill({ json: proposals[rest[1]] });
    if (req.method() === "POST" && key === "messages") {
      const body = req.postDataJSON() as { message: string; mode: string; target_ref?: { id: string; version: number } | null };
      const m = (role: string, extra: object) => ({
        message_id: `m${++seq}`, project_id: pid, thread_id: "thread_default", role, content: "", citations: [], next_actions: [], refusal: false,
        redirect_route: null, proposal_ref: null, dropped: [], notices: [], error: null, status: role === "user" ? null : "DONE",
        created_by: role === "user" ? user : "module:guide", created_at: new Date().toISOString(), ...extra,
      });
      const u = m("user", { content: body.message });
      let reply;
      let proposal = null;
      if (mock.availability !== "available") {
        reply = m("assistant", { status: mock.availability === "budget_exceeded" ? "BLOCKED_BUDGET" : "UNAVAILABLE", error: "地端模型沒有回應" });
      } else if (/判定|核可|決定|推進|採用|幫我選/.test(body.message)) {
        reply = m("assistant", { mode: "guide", status: "REFUSED", refusal: true, content: "我可以幫你整理依據：", citations: [...human, ...ai], redirect_route: "evidence" });
      } else if (body.mode === "revise" && body.target_ref) {
        const plan = await backend(`/api/v1/projects/${pid}/test-plans/${body.target_ref.id}`, user);
        const id = `edit_proposal_${seq}`;
        proposal = {
          id, version: 1, origin: "ai_draft", target_ref: { id: plan.id, version: plan.version }, target_label: "測試計畫",
          instruction_ref: { id: u.message_id, version: 1 }, status: "pending", applied: null, created_by: "module:guide", created_at: new Date().toISOString(),
          edits: [{ field: "success_criteria", field_label: "成功條件", before: plan.success_criteria, after: (body.message.split("改成")[1] ?? body.message).trim(), reason: "照你的指示改寫",
            citations: [{ id: plan.id, version: plan.version, kind: "test_plan", label: `測試計畫 v${plan.version}` }] }],
        };
        proposals[id] = proposal;
        reply = m("assistant", { mode: "revise", content: "我準備了一份修改建議，你確認後才會存檔。", proposal_ref: { id, version: 1 } });
      } else if (/依據/.test(body.message)) {
        reply = m("assistant", { mode: "guide", status: "PARTIAL", content: "P1 在方案頁花了一分鐘才看到年繳選項；AI 預檢也標出同一頁，但那只是 AI 觀察。", citations: [...human, ...ai],
          dropped: [{ kind: "citation", detail: "ev_999", reason: "不在這次的上下文" }] });
      } else {
        reply = m("assistant", { mode: "guide", content: "目前在證據判定階段。下一步是到判定頁記錄你的判定。", next_actions: stage().next_actions, citations: ai });
      }
      (messages[pid] ??= []).push(u, reply);
      return route.fulfill({ status: 201, json: { user_message: u, assistant_message: reply, proposal } });
    }
    return route.fulfill({ status: 404, json: { error: { code: "not_found", message: "mock 未支援", param: [] } } });
  });
}

/** 所有 spec 共用：預設 AI 可用。需要其他狀態時在測試裡改 guideMock.availability。 */
export const test = base.extend<{ guideMock: GuideMock }>({
  guideMock: async ({ page }, use) => {
    const mock: GuideMock = { availability: "available" };
    await installGuideMock(page, mock);
    await use(mock);
  },
  page: async ({ page }, use) => {
    await use(page);
  },
});

// 讓每個測試自動安裝攔截（即使測試沒有直接用到 guideMock）
test.beforeEach(async ({ guideMock }) => {
  void guideMock;
});

export { expect };
