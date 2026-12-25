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
