/** /testing/* 的 MSW 假資料（線 B）。 */
import { http, HttpResponse, type RequestHandler } from "msw";
import { flow, personaSet, testPlan, testRun, type DemoRunId } from "./fixtures";

const DOCS = "/api/projects/:pid/testing";
const running = { status: "running" as const };

export const testingHandlers: RequestHandler[] = [
  http.get("/api/projects/:pid/flow", () => HttpResponse.json(flow)),
  http.get(`${DOCS}/personas`, () => HttpResponse.json(personaSet("confirmed"))),
  http.post(`${DOCS}/personas/generate`, () => HttpResponse.json({ ...personaSet("none"), job: running }, { status: 202 })),
  http.put(`${DOCS}/personas`, async ({ request }) => {
    const { personas } = (await request.json()) as { personas: unknown[] };
    return HttpResponse.json({ ...personaSet("draft"), version: 2, personas });
  }),
  http.post(`${DOCS}/personas/confirm`, () => HttpResponse.json(personaSet("confirmed"))),
  http.get(`${DOCS}/plan`, () => HttpResponse.json(testPlan("draft"))),
  http.post(`${DOCS}/plan/generate`, () => HttpResponse.json({ ...testPlan("none"), job: running }, { status: 202 })),
  http.put(`${DOCS}/plan`, async ({ request }) => {
    const { tasks } = (await request.json()) as { tasks: unknown[] };
    return HttpResponse.json({ ...testPlan("draft"), version: 2, tasks });
  }),
  http.post(`${DOCS}/plan/confirm`, () => HttpResponse.json(testPlan("confirmed"))),
  http.get(`${DOCS}/runs/:rid`, ({ params }) => HttpResponse.json(testRun(params.rid as DemoRunId))),
  http.post(`${DOCS}/runs/:rid/stop`, () => HttpResponse.json(testRun("run_demo-stopped"), { status: 202 })),
  http.post(`${DOCS}/runs/:rid/resume`, () => HttpResponse.json(testRun("run_demo-running"), { status: 202 })),
  http.post(`${DOCS}/runs/:rid/analysis`, () => HttpResponse.json(testRun("run_demo-analyzing"), { status: 202 })),
  http.post(`${DOCS}/runs`, () => HttpResponse.json({ id: "run_demo-running" }, { status: 202 })),
  http.get("/api/upload-limits", () => HttpResponse.json({ max_bytes: 20 * 1024 * 1024, extensions: [".html", ".zip"] })),
  http.post("/api/projects/upload", () => HttpResponse.json({ id: "demo-upload" }, { status: 201 })),
];
