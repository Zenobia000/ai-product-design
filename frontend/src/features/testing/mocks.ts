/** /testing/* 的 MSW 假資料（線 B）。 */
import { http, HttpResponse, type RequestHandler } from "msw";
import { LONG_RUNS, longPersonas, longPlan, longReport, longRun } from "./longFixtures";
import { flow, reportedFlow, personaSet, testPlan, testReport, testRun, type DemoRunId } from "./fixtures";

const DOCS = "/api/projects/:pid/testing";
const running = { status: "running" as const };
const long = (pid: unknown) => pid === "demo-long";

export const testingHandlers: RequestHandler[] = [
  http.get("/api/projects/:pid/flow", ({ params }) => {
    if (params.pid === "demo-iteration") return undefined; // 0→1 示範專案用共用的預設值
    if (params.pid === "demo-closed") return HttpResponse.json({ ...reportedFlow, phase: "closed", actions: ["reopen"], back_targets: [] });
    return HttpResponse.json(params.pid === "demo-reported" || long(params.pid) ? reportedFlow : flow);
  }),
  http.get(`${DOCS}/personas`, ({ params }) => HttpResponse.json(long(params.pid) ? longPersonas() : personaSet("confirmed"))),
  http.post(`${DOCS}/personas/generate`, () => HttpResponse.json({ ...personaSet("none"), job: running }, { status: 202 })),
  http.put(`${DOCS}/personas`, async ({ request }) => {
    const { personas } = (await request.json()) as { personas: unknown[] };
    return HttpResponse.json({ ...personaSet("draft"), version: 2, personas });
  }),
  http.post(`${DOCS}/personas/confirm`, () => HttpResponse.json(personaSet("confirmed"))),
  http.get(`${DOCS}/plan`, ({ params }) => HttpResponse.json(long(params.pid) ? longPlan() : testPlan("draft"))),
  http.post(`${DOCS}/plan/generate`, () => HttpResponse.json({ ...testPlan("none"), job: running }, { status: 202 })),
  http.put(`${DOCS}/plan`, async ({ request }) => {
    const { tasks } = (await request.json()) as { tasks: unknown[] };
    return HttpResponse.json({ ...testPlan("draft"), version: 2, tasks });
  }),
  http.post(`${DOCS}/plan/confirm`, () => HttpResponse.json(testPlan("confirmed"))),
  http.get(`${DOCS}/runs`, ({ params }) => HttpResponse.json(long(params.pid) ? LONG_RUNS.map(longRun) : (["run_demo-stopped", "run_demo-completed", "run_demo-mobile"] as const).map(testRun))),
  http.get(`${DOCS}/runs/:rid/report`, ({ params }) => HttpResponse.json((long(params.pid) ? longReport : testReport)(params.rid as DemoRunId))),
  // 假截圖：灰底的色塊，只用來看標記位置。
  http.get(`${DOCS}/runs/:rid/evidence/:file`, ({ params }) => {
    const [width, height, box] = params.rid === "run_demo-mobile" ? [390, 844, '<rect x="75" y="171" width="240" height="80"'] : [1280, 800, '<rect x="520" y="200" width="240" height="80"'];
    return new HttpResponse(
      `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#e8e8ec"/>${box} rx="12" fill="#fff"/></svg>`,
      { headers: { "content-type": "image/svg+xml" } });
  }),
  http.get(`${DOCS}/runs/:rid`, ({ params }) => HttpResponse.json((long(params.pid) ? longRun : testRun)(params.rid as DemoRunId))),
  http.post(`${DOCS}/runs/:rid/stop`, () => HttpResponse.json(testRun("run_demo-stopped"), { status: 202 })),
  http.post(`${DOCS}/runs/:rid/resume`, () => HttpResponse.json(testRun("run_demo-running"), { status: 202 })),
  http.post(`${DOCS}/runs/:rid/analysis`, () => HttpResponse.json(testRun("run_demo-analyzing"), { status: 202 })),
  http.post(`${DOCS}/runs`, () => HttpResponse.json({ id: "run_demo-running" }, { status: 202 })),
  http.get("/api/upload-limits", () => HttpResponse.json({ max_bytes: 20 * 1024 * 1024, extensions: [".html", ".zip"] })),
  http.post("/api/projects/upload", () => HttpResponse.json({ id: "demo-upload" }, { status: 201 })),
];
