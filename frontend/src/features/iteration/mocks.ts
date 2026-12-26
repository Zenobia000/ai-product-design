/** /iteration/* 與 /versions 的 MSW 假資料（線 B）。寫入不保存。 */
import { http, HttpResponse, type RequestHandler } from "msw";
import type { Schemas } from "../../shared/api/types";
import { closingPrd, proposalSet, revision, versions, uploadVersions, UPLOAD_PROJECTS } from "./fixtures";
import { longClosingPrd, longProposalSet, longRevisions, longVersions } from "./longFixtures";

const BASE = "/api/projects/:pid";
const long = (pid: unknown) => pid === "demo-long";

/** 「先前的修正沒有保留」的示範情境：不列在專案清單，直接開 /projects/<id>/iteration/revisions/2。 */
const LOST_FIXES: Schemas["LostFix"][] = [{ version: 1, text: "首頁找不到「預約座位」的入口" }, { version: 1, text: null }];
const LOST: Record<string, object> = {
  "demo-lost": { lost_fixes: [LOST_FIXES[0]] },
  "demo-lost-both": { lost_fixes: LOST_FIXES, not_done: [{ text: "加上通知信", reason: "原型不能寄信" }] },
  "demo-lost-closed": { lost_fixes: LOST_FIXES },
};
export const lostFixHandlers: RequestHandler[] = [
  http.get("/api/projects/:pid", ({ params }) => {
    const id = String(params.pid);
    return LOST[id]
      ? HttpResponse.json({ id, title: "範例專案壬", mode: "0to1", phase: id === "demo-lost-closed" ? "closed" : "iteration", stages: [], status_label: "改版完成", updated_at: "2026-12-25T09:00:00Z" })
      : undefined;
  }),
  http.get(`${BASE}/iteration/revisions`, ({ params }) => (LOST[String(params.pid)] ? HttpResponse.json([{ ...revision(), ...LOST[String(params.pid)] }]) : undefined)),
];

/** 在原型頁直接寫說明的改版：demo-direct（完成）、-notdone、-nochange、-failed。 */
const NOTE = "首頁搜尋找不到書時，改列最接近的書";
const direct = (extra: Partial<Schemas["Revision"]>) => ({ ...revision(), source: "direct" as const, proposal_id: null, note: NOTE, changes: [], unverified: [], comparisons: [], ...extra });
const DIRECT: Record<string, Schemas["Revision"]> = {
  "demo-direct": direct({}),
  "demo-direct-notdone": direct({ not_done: [{ text: "寄通知信", reason: "原型不能寄信" }] }),
  "demo-direct-nochange": direct({ status: "no_change", to_version: null, error: { code: "not_applied" as never, message: "AI 這次沒有成功改到原型。" } }),
  "demo-direct-failed": direct({ status: "failed", to_version: null, error: { code: "internal_error", message: "服務重新啟動過，這次修改沒有做完" } }),
};
export const directHandlers: RequestHandler[] = [
  http.post("/api/projects/:pid/retry", ({ params }) => (DIRECT[String(params.pid)] ? HttpResponse.json({}, { status: 202 }) : undefined)),
  http.get("/api/projects/:pid", ({ params }) => (DIRECT[String(params.pid)]
    ? HttpResponse.json({ id: params.pid, title: "範例專案癸", mode: "0to1", phase: "iteration", stages: [], status_label: "改版", updated_at: "2026-12-25T09:00:00Z" })
    : undefined)),
  http.get(`${BASE}/iteration/revisions`, ({ params }) => (DIRECT[String(params.pid)] ? HttpResponse.json([DIRECT[String(params.pid)]]) : undefined)),
  http.get(`${BASE}/iteration/proposals`, ({ params }) => (DIRECT[String(params.pid)] ? HttpResponse.json({ ...proposalSet, status: "none", run_id: null, proposals: [] }) : undefined)),
  http.get(`${BASE}/testing/runs`, ({ params }) => (DIRECT[String(params.pid)] ? HttpResponse.json([]) : undefined)),
];

export const iterationHandlers: RequestHandler[] = [
  http.get(`${BASE}/iteration/proposals`, ({ params }) => HttpResponse.json(long(params.pid) ? longProposalSet : proposalSet)),
  http.post(`${BASE}/iteration/proposals`, () => HttpResponse.json({ ...proposalSet, job: { status: "running" } }, { status: 202 })),
  http.post(`${BASE}/iteration/proposals/:id/select`, () => HttpResponse.json(revision("running"), { status: 202 })),
  http.get(`${BASE}/iteration/revisions`, ({ params }) => HttpResponse.json(long(params.pid) ? longRevisions : [revision()])),
  http.get(`${BASE}/versions`, ({ params }) => {
    if (params.pid === "demo-iteration") return undefined;
    const list = long(params.pid) ? longVersions : versions;
    return HttpResponse.json(UPLOAD_PROJECTS.includes(String(params.pid)) ? uploadVersions(list) : list);
  }),
  http.get(`${BASE}/iteration/closing-prd`, ({ params }) => HttpResponse.json(long(params.pid) ? longClosingPrd : closingPrd)),
  http.put(`${BASE}/iteration/closing-prd`, async ({ request }) => {
    const { outcome } = (await request.json()) as { outcome: unknown };
    return HttpResponse.json({ ...closingPrd, version: 2, outcome });
  }),
];
