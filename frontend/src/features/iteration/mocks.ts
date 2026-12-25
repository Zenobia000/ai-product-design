/** /iteration/* 與 /versions 的 MSW 假資料（線 B）。寫入不保存。 */
import { http, HttpResponse, type RequestHandler } from "msw";
import { closingPrd, proposalSet, revision, versions, uploadVersions, UPLOAD_PROJECTS } from "./fixtures";
import { longClosingPrd, longProposalSet, longRevisions, longVersions } from "./longFixtures";

const BASE = "/api/projects/:pid";
const long = (pid: unknown) => pid === "demo-long";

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
