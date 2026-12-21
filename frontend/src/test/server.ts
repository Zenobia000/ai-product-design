/** MSW 假後端：只模擬 PLAN-1 用到的端點，行為對齊 PLAN 草案 §3 與 CORE 錯誤格式。
 *  規則邏輯（完整性判定、冪等）在後端有 pytest；這裡只求前端拿到形狀正確的回應。 */
import { http, HttpResponse } from "msw";
import { setupServer } from "msw/node";

const FIELDS = [
  "target_segment",
  "research_question",
  "prototype_version_ref",
  "core_tasks",
  "sample_criteria",
  "success_criteria",
  "retest_threshold",
] as const;

type Json = Record<string, unknown>;

export const db = {
  members: new Map<string, string[]>(),
  projects: new Map<string, Json>(),
  objects: new Map<string, Json>(),
  plans: new Map<string, Json>(),
  keys: new Map<string, string>(), // scope → object id
  calls: [] as { method: string; path: string; user: string | null; key: string | null; body: unknown }[],
  failNext: 0, // 下一次建立計畫回 500 的次數
};

export function resetDb() {
  db.members = new Map([
    ["project_a", ["alice", "bob"]],
    ["project_b", ["carol"]],
  ]);
  db.projects = new Map([
    ["project_a", envelope("project_a", "project_a", "alice", { path: "zero_to_one", name: "專案甲", status: "draft" })],
    ["project_b", envelope("project_b", "project_b", "carol", { path: "zero_to_one", name: "專案乙", status: "draft" })],
  ]);
  db.objects = new Map();
  db.plans = new Map();
  db.keys = new Map();
  db.calls = [];
  db.failNext = 0;
}

function envelope(id: string, projectId: string, by: string, rest: Json): Json {
  return {
    schema_version: "1", id, version: 1, prev_version: null, project_id: projectId,
    created_by: by, created_at: "2026-12-21T04:00:00Z", sensitivity: "unknown", review_flag: "none", ...rest,
  };
}

const err = (status: number, code: string, message: string, param: string[] = []) =>
  HttpResponse.json({ error: { type: "invalid_request_error", code, message, param, request_id: "req_test" } }, { status });

function blank(v: unknown): boolean {
  if (v == null) return true;
  if (typeof v === "string") return v.trim() === "";
  if (Array.isArray(v)) return v.every(blank);
  return false;
}

function record(request: Request, body: unknown) {
  db.calls.push({
    method: request.method,
    path: new URL(request.url).pathname,
    user: request.headers.get("X-Demo-User"),
    key: request.headers.get("Idempotency-Key"),
    body,
  });
}

let seq = 0;
const nextId = (p: string) => `${p}_${++seq}`;

export const handlers = [
  http.get("*/demo/accounts", () =>
    HttpResponse.json({
      accounts: [
        { user_id: "alice", projects: ["專案甲"] },
        { user_id: "bob", projects: ["專案甲"] },
        { user_id: "carol", projects: ["專案乙"] },
      ],
    }),
  ),
  http.get("*/api/v1/projects", ({ request }) => {
    record(request, null);
    const user = request.headers.get("X-Demo-User") ?? "";
    const items = [...db.projects.values()].filter((p) => db.members.get(p.id as string)?.includes(user));
    return HttpResponse.json({ items });
  }),
  http.post("*/api/v1/projects", async ({ request }) => {
    const body = (await request.json()) as Json;
    record(request, body);
    const user = request.headers.get("X-Demo-User") ?? "";
    const key = request.headers.get("Idempotency-Key");
    if (!key) return err(422, "validation_failed", "缺少 Idempotency-Key", ["Idempotency-Key"]);
    const scope = `project:${user}:${key}`;
    const hit = db.keys.get(scope);
    if (hit) return HttpResponse.json({ project: db.projects.get(hit), reused: true }, { status: 200 });
    const id = nextId("project");
    db.projects.set(id, envelope(id, id, user, { path: body.path, name: body.name, status: "draft" }));
    db.members.set(id, [user]);
    db.keys.set(scope, id);
    return HttpResponse.json({ project: db.projects.get(id), reused: false }, { status: 201 });
  }),
  http.post("*/api/v1/projects/:pid/objects", async ({ request, params }) => {
    const body = (await request.json()) as { kind: string; fields: Json };
    record(request, body);
    const pid = params.pid as string;
    const user = request.headers.get("X-Demo-User") ?? "";
    if (!db.members.get(pid)?.includes(user)) return err(404, "not_found", "找不到專案");
    const key = request.headers.get("Idempotency-Key");
    const scope = `${pid}:prototype_version:${key}`;
    const hit = db.keys.get(scope);
    if (hit) return HttpResponse.json({ object: db.objects.get(hit), reused: true }, { status: 200 });
    const id = nextId("prototype_version");
    db.objects.set(id, envelope(id, pid, user, { ...body.fields, allowed_domains: [] }));
    db.keys.set(scope, id);
    return HttpResponse.json({ object: db.objects.get(id), reused: false }, { status: 201 });
  }),
  http.get("*/api/v1/projects/:pid/objects/:oid", ({ request, params }) => {
    record(request, null);
    const user = request.headers.get("X-Demo-User") ?? "";
    if (!db.members.get(params.pid as string)?.includes(user)) return err(404, "not_found", "找不到物件");
    const obj = db.objects.get(params.oid as string);
    return obj ? HttpResponse.json(obj) : err(404, "not_found", "找不到物件");
  }),
  http.post("*/api/v1/projects/:pid/test-plans", async ({ request, params }) => {
    const body = (await request.json()) as Json;
    record(request, body);
    const pid = params.pid as string;
    const user = request.headers.get("X-Demo-User") ?? "";
    if (!db.members.get(pid)?.includes(user)) return err(404, "not_found", "找不到專案");
    if (db.failNext > 0) {
      db.failNext--;
      return err(500, "internal_error", "伺服器暫時無法處理");
    }
    const key = request.headers.get("Idempotency-Key");
    if (!key) return err(422, "validation_failed", "缺少 Idempotency-Key", ["Idempotency-Key"]);
    const scope = `${pid}:test_plan:${key}`;
    const hit = db.keys.get(scope);
    if (hit) return HttpResponse.json(db.plans.get(hit), { status: 200 });
    const missing = FIELDS.filter((f) => blank(body[f]));
    const id = nextId("test_plan");
    const plan = envelope(id, pid, user, {
      target_segment: "", research_question: "", prototype_version_ref: null, core_tasks: [],
      sample_criteria: "", success_criteria: "", retest_threshold: "",
      ...Object.fromEntries(Object.entries(body).filter(([, v]) => v != null)),
      completeness: missing.length ? "incomplete" : "complete",
      missing_fields: missing,
    });
    db.plans.set(id, plan);
    db.keys.set(scope, id);
    return HttpResponse.json(plan, { status: 201 });
  }),
  http.get("*/api/v1/projects/:pid/test-plans", ({ request, params }) => {
    record(request, null);
    const pid = params.pid as string;
    const user = request.headers.get("X-Demo-User") ?? "";
    if (!db.members.get(pid)?.includes(user)) return err(404, "not_found", "找不到專案");
    const items = [...db.plans.values()]
      .filter((p) => p.project_id === pid)
      .map(({ id, version, completeness, missing_fields, created_by, created_at }) => ({
        id, version, completeness, missing_fields, created_by, created_at,
      }));
    return HttpResponse.json({ items });
  }),
  http.get("*/api/v1/projects/:pid/test-plans/:planId", ({ request, params }) => {
    record(request, null);
    const user = request.headers.get("X-Demo-User") ?? "";
    if (!db.members.get(params.pid as string)?.includes(user)) return err(404, "not_found", "找不到物件");
    const plan = db.plans.get(params.planId as string);
    return plan ? HttpResponse.json(plan) : err(404, "not_found", "找不到物件");
  }),
];

export const server = setupServer(...handlers);
resetDb();
