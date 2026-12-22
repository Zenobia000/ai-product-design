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
  rounds: new Map<string, Json>(),
  issues: new Map<string, Json>(),
  evidence: new Map<string, Json>(),
  judgments: [] as Json[],
  proposals: new Map<string, Json>(),
  linkConflictNext: 0, // 下一次連結回 409 的次數（模擬別人推進了版本）
};

/** 專案甲的 TRIA／REDS 種子：計畫、原型 v3、第 1 輪、三個 AI 候選問題（對齊 backend/seed 與 demo 腳本）。 */
export function seedTria() {
  db.objects.set("proto_1", envelope("proto_1", "project_a", "alice", { label: "proto-subscribe v3", url: "https://prototype.example.test/subscribe/", allowed_domains: [] }));
  db.plans.set("plan_seed", envelope("plan_seed", "project_a", "alice", {
    target_segment: "訂閱用戶", research_question: "q", prototype_version_ref: { id: "proto_1", version: 1 },
    core_tasks: ["t"], sample_criteria: "s", success_criteria: "c", retest_threshold: "r",
    completeness: "complete", missing_fields: [],
  }));
  db.rounds.set("round_1", envelope("round_1", "project_a", "alice", {
    round_no: 1, prototype_version_ref: { id: "proto_1", version: 1 }, test_plan_ref: { id: "plan_seed", version: 1 },
    carried_items: [], gaps: [],
  }));
  [["cand-001", "找不到入口"], ["cand-002", "文案誤解"], ["cand-003", "流程過長"]].forEach(([id, title]) =>
    db.issues.set(id, envelope(id, "project_a", "module:prec", {
      title, origin: "ai_observation", location: "/subscribe/plans", steps: ["開啟方案頁"], trace_step_ids: ["step-01"],
      prototype_version_ref: { id: "proto_1", version: 1 }, run_id: "run_seed", round_ref: null, evidence_ids: [],
    })),
  );
}

function issueOut(issue: Json): Json {
  const js = db.judgments.filter((j) => (j.issue_ref as Json).id === issue.id);
  const latest = js.at(-1) ?? null;
  const ids = (issue.evidence_ids as Json[]) ?? [];
  return {
    ...issue,
    verdict: latest ? latest.verdict : "none",
    human_evidence_count: ids.filter((r) => (db.evidence.get(r.id as string)?.kind) === "human_observation").length,
    latest_judgment: latest,
  };
}

function proposalOut(p: Json): Json {
  return p;
}

export function resetDb() {
  // project_a＝專案丙（1→100，alice、bob）；project_z＝專案甲（0→1）；project_b＝專案乙（carol，他案）
  db.members = new Map([
    ["project_a", ["alice", "bob"]],
    ["project_z", ["alice", "bob"]],
    ["project_b", ["carol"]],
  ]);
  db.projects = new Map([
    ["project_a", envelope("project_a", "project_a", "alice", { path: "one_to_hundred", name: "專案丙・訂閱流程改版", status: "draft" })],
    ["project_z", envelope("project_z", "project_z", "alice", { path: "zero_to_one", name: "專案甲", status: "draft" })],
    ["project_b", envelope("project_b", "project_b", "carol", { path: "zero_to_one", name: "專案乙", status: "draft" })],
  ]);
  db.objects = new Map();
  db.plans = new Map();
  db.keys = new Map();
  db.calls = [];
  db.failNext = 0;
  db.rounds = new Map();
  db.issues = new Map();
  db.evidence = new Map();
  db.judgments = [];
  db.proposals = new Map();
  db.linkConflictNext = 0;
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

const member = (request: Request, pid: string) => db.members.get(pid)?.includes(request.headers.get("X-Demo-User") ?? "");

export const triaRedsHandlers = [
  http.get("*/api/v1/projects/:pid/prototype-versions", ({ request, params }) => {
    record(request, null);
    if (!member(request, params.pid as string)) return err(404, "not_found", "找不到專案");
    const latest = new Map<string, Json>();
    for (const o of db.objects.values()) if (o.project_id === params.pid) latest.set(o.id as string, o);
    return HttpResponse.json({ items: [...latest.values()].map((o) => ({ ...o, approval_status: "approved" })) });
  }),
  http.get("*/api/v1/projects/:pid/prototype-versions/:oid/versions", ({ request, params }) => {
    record(request, null);
    if (!member(request, params.pid as string)) return err(404, "not_found", "找不到物件");
    const o = db.objects.get(params.oid as string);
    if (!o) return err(404, "not_found", "找不到物件");
    const items = Array.from({ length: o.version as number }, (_, i) => ({
      ...o, version: (o.version as number) - i, label: `${o.label}`.replace(/v\d+$/, `v${(o.version as number) - i}`),
    }));
    return HttpResponse.json({ items });
  }),
  http.get("*/api/v1/projects/:pid/rounds", ({ request, params }) => {
    record(request, null);
    if (!member(request, params.pid as string)) return err(404, "not_found", "找不到專案");
    return HttpResponse.json({ items: [...db.rounds.values()].filter((r) => r.project_id === params.pid) });
  }),
  http.get("*/api/v1/projects/:pid/issues", ({ request, params }) => {
    record(request, null);
    if (!member(request, params.pid as string)) return err(404, "not_found", "找不到專案");
    return HttpResponse.json({ items: [...db.issues.values()].filter((i) => i.project_id === params.pid).map(issueOut) });
  }),
  http.get("*/api/v1/projects/:pid/issues/:iid", ({ request, params }) => {
    record(request, null);
    if (!member(request, params.pid as string)) return err(404, "not_found", "找不到物件");
    const i = db.issues.get(params.iid as string);
    return i ? HttpResponse.json(issueOut(i)) : err(404, "not_found", "找不到物件");
  }),
  http.get("*/api/v1/projects/:pid/evidence", ({ request, params }) => {
    record(request, null);
    if (!member(request, params.pid as string)) return err(404, "not_found", "找不到專案");
    return HttpResponse.json({ items: [...db.evidence.values()].filter((e) => e.project_id === params.pid) });
  }),
  http.post("*/api/v1/projects/:pid/evidence", async ({ request, params }) => {
    const body = (await request.json()) as Json;
    record(request, body);
    const pid = params.pid as string;
    if (!member(request, pid)) return err(404, "not_found", "找不到專案");
    const key = request.headers.get("Idempotency-Key");
    const scope = `${pid}:evidence:${key}`;
    const hit = db.keys.get(scope);
    if (hit) return HttpResponse.json(db.evidence.get(hit), { status: 200 });
    const missing = ["content", "question_or_task_ref", "round_ref", "consent_scope", "reviewer_id"].filter((f) => blank(body[f]));
    if (missing.length) return err(422, "validation_failed", "缺必填欄位", missing);
    const id = nextId("evidence");
    db.evidence.set(id, envelope(id, pid, request.headers.get("X-Demo-User") ?? "", {
      kind: "human_observation", usable: true, retracted: false, privacy_status: "sanitized", ...body,
    }));
    db.keys.set(scope, id);
    return HttpResponse.json(db.evidence.get(id), { status: 201 });
  }),
  http.post("*/api/v1/projects/:pid/issues/:iid/evidence-links", async ({ request, params }) => {
    const body = (await request.json()) as { evidence_ref: Json; expected_prev_version: number };
    record(request, body);
    const issue = db.issues.get(params.iid as string);
    if (!issue || !member(request, params.pid as string)) return err(404, "not_found", "找不到物件");
    if (db.linkConflictNext > 0) {
      db.linkConflictNext--;
      issue.version = (issue.version as number) + 1; // 別人推進了一版
      return err(409, "stale_version", "版本已被取代");
    }
    if (body.expected_prev_version !== issue.version) return err(409, "stale_version", "版本已被取代");
    issue.evidence_ids = [...((issue.evidence_ids as Json[]) ?? []), body.evidence_ref];
    issue.version = (issue.version as number) + 1;
    return HttpResponse.json(issue, { status: 201 });
  }),
  http.post("*/api/v1/projects/:pid/issues/:iid/judgments", async ({ request, params }) => {
    const body = (await request.json()) as Json;
    record(request, body);
    const issue = db.issues.get(params.iid as string);
    if (!issue || !member(request, params.pid as string)) return err(404, "not_found", "找不到物件");
    if (blank(body.reason)) return err(422, "validation_failed", "理由不得為空", ["reason"]);
    if (body.verdict === "supported" && !(body.evidence_ids as Json[])?.length)
      return err(409, "human_evidence_required", "需先連結可回查的真人觀察");
    const key = request.headers.get("Idempotency-Key");
    const scope = `${params.pid}:judgment:${key}`;
    const hit = db.keys.get(scope);
    if (hit) return HttpResponse.json(db.judgments.find((j) => j.id === hit), { status: 200 });
    const id = nextId("judgment");
    const j = envelope(id, params.pid as string, request.headers.get("X-Demo-User") ?? "", {
      issue_ref: { id: issue.id, version: issue.version }, verdict: body.verdict, reason: body.reason, evidence_ids: body.evidence_ids,
    });
    db.judgments.push(j);
    db.keys.set(scope, id);
    return HttpResponse.json(j, { status: 201 });
  }),
  http.get("*/api/v1/projects/:pid/proposals", ({ request, params }) => {
    record(request, null);
    if (!member(request, params.pid as string)) return err(404, "not_found", "找不到專案");
    return HttpResponse.json({ items: [...db.proposals.values()].map(proposalOut) });
  }),
  http.get("*/api/v1/projects/:pid/proposals/:prid", ({ request, params }) => {
    record(request, null);
    if (!member(request, params.pid as string)) return err(404, "not_found", "找不到物件");
    const p = db.proposals.get(params.prid as string);
    return p ? HttpResponse.json(p) : err(404, "not_found", "找不到物件");
  }),
  http.post("*/api/v1/projects/:pid/issues/:iid/proposals", async ({ request, params }) => {
    const body = (await request.json()) as { change_summary?: string; expected_improvement?: string; new_prototype?: Json };
    record(request, body);
    const issue = db.issues.get(params.iid as string);
    if (!issue || !member(request, params.pid as string)) return err(404, "not_found", "找不到物件");
    if (issueOut(issue).verdict !== "supported") return err(409, "issue_not_supported", "判定為反駁，不需改版");
    const key = request.headers.get("Idempotency-Key");
    const scope = `${params.pid}:proposal:${key}`;
    const hit = db.keys.get(scope);
    if (hit) return HttpResponse.json(db.proposals.get(hit), { status: 200 });
    const protoId = nextId("prototype_version");
    db.objects.set(protoId, envelope(protoId, params.pid as string, "bob", { ...body.new_prototype, allowed_domains: [] }));
    const id = nextId("proposal");
    db.proposals.set(id, envelope(id, params.pid as string, request.headers.get("X-Demo-User") ?? "", {
      issue_ref: { id: issue.id, version: issue.version }, evidence_ids: issue.evidence_ids,
      change_summary: body.change_summary, expected_improvement: body.expected_improvement,
      new_prototype_version_ref: { id: protoId, version: 1 }, status: "pending_approval", retest_ready: false, approval: null,
    }));
    db.keys.set(scope, id);
    return HttpResponse.json(db.proposals.get(id), { status: 201 });
  }),
  http.post("*/api/v1/projects/:pid/proposals/:prid/approval", async ({ request, params }) => {
    const body = (await request.json()) as { outcome: string; proposal_ref?: Json };
    record(request, body);
    const p = db.proposals.get(params.prid as string);
    if (!p || !member(request, params.pid as string)) return err(404, "not_found", "找不到物件");
    if (body.proposal_ref && body.proposal_ref.version !== p.version) return err(409, "stale_version", "版本已被取代");
    p.status = body.outcome;
    p.retest_ready = body.outcome === "approved";
    p.approval = {
      decision_ref: { id: "dec_1", version: 1 }, outcome: body.outcome, decided_by: request.headers.get("X-Demo-User"),
      decided_at: "2026-12-21T05:00:00Z", target_ref: { id: p.id, version: p.version }, reason: null,
    };
    return HttpResponse.json(p, { status: 201 });
  }),
];

export const server = setupServer(...handlers, ...triaRedsHandlers);
resetDb();
