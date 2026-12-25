/** /iteration/* 與 /versions 的 MSW 假資料（線 B）。寫入不保存。 */
import { http, HttpResponse, type RequestHandler } from "msw";
import { closingPrd, proposalSet, revision, versions } from "./fixtures";

const BASE = "/api/projects/:pid";

export const iterationHandlers: RequestHandler[] = [
  http.get(`${BASE}/iteration/proposals`, () => HttpResponse.json(proposalSet)),
  http.post(`${BASE}/iteration/proposals`, () => HttpResponse.json({ ...proposalSet, job: { status: "running" } }, { status: 202 })),
  http.post(`${BASE}/iteration/proposals/:id/select`, () => HttpResponse.json(revision("running"), { status: 202 })),
  http.get(`${BASE}/iteration/revisions`, () => HttpResponse.json([revision()])),
  http.get(`${BASE}/versions`, ({ params }) => (params.pid === "demo-iteration" ? undefined : HttpResponse.json(versions))),
  http.get(`${BASE}/iteration/closing-prd`, () => HttpResponse.json(closingPrd)),
  http.put(`${BASE}/iteration/closing-prd`, async ({ request }) => {
    const { outcome } = (await request.json()) as { outcome: unknown };
    return HttpResponse.json({ ...closingPrd, version: 2, outcome });
  }),
];
