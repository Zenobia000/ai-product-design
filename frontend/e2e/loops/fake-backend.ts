/**
 * 會記住狀態的假後端：只涵蓋 1→100 的循環（再測、再改、回前面步驟、結案、重新打開）。
 * 規則照 docs/06_api/MVP-merge-contract.md；不合契約的寫入回 4xx 並記在 violations。
 */
import type { Page, Route } from "@playwright/test";
import { closingPrd, proposalSet, revision } from "../../src/features/iteration/fixtures";
import { personaSet, testPlan, testReport, testRun } from "../../src/features/testing/fixtures";

type Json = Record<string, unknown>;
type Revision = ReturnType<typeof revision>;
type Run = ReturnType<typeof testRun>;
export type Seed = { mode?: "0to1" | "1to100"; closed?: boolean; noRevision?: boolean; editable?: boolean; needsDecision?: "select_mvp" | "select_style" };

export const PID = "demo-loop";
const AT = "2026-12-25T09:00:00Z";
/** 編號刻意和真後端一樣看不出種類，前端必須查 kind。 */
export const CHECKPOINT = { select_mvp: "cp_0a1b2c3d4e", select_style: "cp_9f8e7d6c5b" } as const;
const KIND_LABEL = { select_mvp: "概念書", select_style: "視覺提案" } as const;

export class FakeBackend {
  writes: { path: string; body: Json }[] = [];
  violations: string[] = [];
  private phase: "testing" | "iteration" | "closed";
  private revisions: Revision[];
  private runs: Run[];
  private set = structuredClone(proposalSet);
  private prd: Json;
  /** 跑到一半的工作，讀過幾次後就完成（代替真後端的時間）。 */
  private ticks = 0;

  constructor(private seed: Seed = {}) {
    this.phase = seed.closed ? "closed" : "iteration";
    this.runs = [{ ...testRun("run_demo-completed"), project_id: PID }];
    this.revisions = seed.noRevision ? []
      : seed.needsDecision ? [{ ...revision("needs_decision"), checkpoint_id: CHECKPOINT[seed.needsDecision] }]
      : [revision("completed")];
    this.prd = seed.closed ? { ...closingPrd, target_version: this.version } : { ...closingPrd, status: "none", version: 0 };
    if (seed.editable === false) Object.assign(this.set, { editable: false, reason: "這是編譯後的檔案，AI 不能直接改" });
  }

  private get version() { return Math.max(1, ...this.revisions.map((r) => r.to_version ?? 1)); }
  private get mode() { return this.seed.mode ?? "1to100"; }

  async install(page: Page) {
    await page.route((url) => url.pathname.startsWith("/api/"), (route) => this.handle(route));
  }

  private async handle(route: Route) {
    const request = route.request();
    const url = new URL(request.url());
    const path = url.pathname.replace(`/api/projects/${PID}`, "");
    const send = (body: unknown, status = 200) => route.fulfill({ status, contentType: "application/json", body: JSON.stringify(body) });
    if (path === "/events") return route.fulfill({ contentType: "text/event-stream", body: "retry: 400\n\n" }); // 重連時前端會重新讀取
    if (path.endsWith(".png")) return route.fulfill({ contentType: "image/svg+xml", body: '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="800"><rect width="1280" height="800" fill="#e8e8ec"/></svg>' });
    if (request.method() === "GET") {
      const found = this.read(path);
      return found === undefined ? send({ detail: "找不到", code: "not_found" }, 404) : send(found);
    }
    const body = (request.postDataJSON() ?? {}) as Json;
    this.writes.push({ path, body });
    const reject = (status: number, code: string) => {
      this.violations.push(`${request.method()} ${path} → ${status} ${code} ${JSON.stringify(body)}`);
      return send({ detail: { code, message: code } }, status);
    };
    if (this.phase === "closed" && path !== "/iteration/reopen" && !(path === "/iteration/closing-prd" && request.method() === "PUT")) return reject(409, "project_closed");
    return this.write(path, body, send, reject);
  }

  private project() {
    const stages = this.mode === "1to100" ? [] : (["clarify", "research", "design", "develop", "verify"] as const).map((key, i) => ({
      key, label: ["需求", "研究", "設計", "開發", "測試"][i], status: i < 3 ? "done" : i === 3 ? "waiting" : "pending",
    }));
    return {
      id: PID, title: "範例專案", idea: "範例想法", mode: this.mode, phase: this.phase, stage: this.mode === "0to1" ? "develop" : null, stages, status: "waiting", round: 1,
      status_label: this.phase === "closed" ? "已結案" : "內測完成", stale_artifacts: [], waiting_for: null, pending_checkpoint: null, created_at: AT, updated_at: AT,
    };
  }

  private checkpoints() {
    if (this.mode === "1to100") return [];
    return (["select_mvp", "select_style"] as const).map((kind, i) => {
      const pending = this.seed.needsDecision === kind && this.revisions.at(-1)?.status === "needs_decision";
      return {
        id: CHECKPOINT[kind], kind, seq: i, stage: kind === "select_mvp" ? "research" : "design", question: `要重新決定${KIND_LABEL[kind]}嗎？`, created_at: AT,
        options: [{ id: "opt-1", label: "範例選項" }], multi_select: kind === "select_mvp", allow_text: true, context: {},
        status: pending ? "pending" : "decided", user_decision: pending ? null : { option_ids: ["opt-1"], text: "" },
      };
    });
  }

  /** 只算那一頁自己的讀取，前端才一定先看到「執行中」。 */
  private settle(path: string) {
    const run = this.runs.at(-1)!;
    const last = this.revisions.at(-1);
    const waiting = run.status === "running" ? path === `/testing/runs/${run.id}` : last?.status === "running" && path === "/iteration/revisions";
    if (!waiting || ++this.ticks < 4) return;
    this.ticks = 0;
    if (run.status === "running") {
      this.runs[this.runs.length - 1] = { ...testRun("run_demo-completed"), id: run.id, project_id: PID, target_version: run.target_version };
      this.phase = "iteration";
    } else if (last) {
      Object.assign(last, { ...revision("completed"), id: last.id, proposal_id: last.proposal_id, base_version: last.base_version, note: last.note, to_version: this.version + 1 });
    }
  }

  private read(path: string): unknown {
    this.settle(path);
    const report = /^\/testing\/runs\/([^/]+)\/report$/.exec(path)?.[1];
    const runId = /^\/testing\/runs\/([^/]+)$/.exec(path)?.[1];
    if (report) return this.runs.some((r) => r.id === report) ? { ...testReport("run_demo-completed"), run_id: report } : undefined;
    if (runId) return this.runs.find((r) => r.id === runId);
    switch (path) {
      case "": return this.project();
      case "/api/projects": return [this.project()];
      case "/flow": return {
        phase: this.phase, last_event_id: 0, default_run_budget_usd: 5, current_version: this.version, blockers: [], paused_run_id: null,
        active_run_id: this.runs.find((r) => r.status === "running")?.id ?? null,
        actions: this.phase === "closed" ? ["reopen"] : ["propose", "select_proposal", "retest", "revise", "back", "finish"],
        back_targets: this.phase === "closed" ? [] : [
          { step: "personas", label: "受測人設", checkpoint_id: null, needs_cost_ack: false },
          { step: "plan", label: "測試計畫", checkpoint_id: null, needs_cost_ack: false },
          { step: "proposals", label: "改版方案", checkpoint_id: null, needs_cost_ack: false },
          ...this.checkpoints().map((c) => ({ step: "checkpoint", label: KIND_LABEL[c.kind], checkpoint_id: c.id, needs_cost_ack: true })),
        ],
      };
      case "/impact": return { step: "personas", will_stale: [{ kind: "report", label: "內測報告", version: 1 }], reruns: [], estimated_cost_usd: null, blocked: null };
      case "/testing/personas": return personaSet("confirmed");
      case "/testing/plan": return testPlan("confirmed");
      case "/testing/runs": return this.runs;
      case "/iteration/proposals": return this.set;
      case "/iteration/revisions": return this.revisions;
      case "/iteration/closing-prd": return this.prd;
      case "/versions": return Array.from({ length: this.version }, (_, i) => ({ version: i + 1, source: i ? "revision" : "upload", revision_id: null, preview_url: null, download_url: null, stale: false, created_at: AT }));
      case "/usage": return { total: { prompt_tokens: 0, completion_tokens: 0, cost_usd: 0.4 }, budget: { limit_usd: 3, spent_usd: 0.4, exceeded: false } };
      case "/checkpoints": return this.checkpoints();
      case "/messages": case "/artifacts": case "/tasks": return [];
      case "/concept": return { version: 1, unverified: [], sections: [{ id: "one", title: "一句話", status: "ok", items: [{ label: "產品", text: "範例", source: "user" }] }] };
      default: return undefined;
    }
  }

  private write(path: string, body: Json, send: (b: unknown, s?: number) => Promise<void>, reject: (s: number, code: string) => Promise<void>) {
    const known = (id: unknown) => this.runs.some((r) => r.id === id);
    if (path === "/iteration/next") {
      const done = (run: Run | null = null) => send({ action: body.action, phase: this.phase, run }, 202);
      switch (body.action) {
        case "retest": {
          const run = { ...testRun("run_demo-running"), id: `run_demo-round${this.runs.length + 1}`, project_id: PID, target_version: (body.target_version as number) ?? this.version } as Run;
          this.runs.push(run);
          this.phase = "testing";
          this.ticks = 0;
          return done(run);
        }
        case "revise":
          if (!known(body.run_id)) return reject(422, "run_id_required");
          this.regenerate(body);
          return done();
        case "back":
          if (body.step === "checkpoint" && (!body.checkpoint_id || body.acknowledge_cost !== true)) return reject(422, "cost_ack_required");
          return done();
        case "finish":
          this.phase = "closed";
          this.prd = { ...closingPrd, version: Number(this.prd.version) + 1, target_version: this.version };
          return done();
        default: return reject(422, "unknown_action");
      }
    }
    if (path === "/iteration/proposals") {
      if (!known(body.run_id)) return reject(422, "run_id_required");
      this.regenerate(body);
      return send(this.set, 202);
    }
    const chosen = /^\/iteration\/proposals\/([^/]+)\/select$/.exec(path)?.[1];
    if (chosen) {
      if (this.set.editable === false) return reject(409, "not_editable");
      const next = { ...revision("running"), id: `rev_demo-${this.revisions.length + 1}`, proposal_id: chosen, base_version: (body.base_version as number) ?? this.version, note: (body.note as string) ?? null, created_at: `2026-12-25T1${this.revisions.length}:00:00Z` };
      this.revisions.push(next);
      this.ticks = 0;
      return send(next, 202);
    }
    if (path === "/iteration/reopen") {
      if (this.phase !== "closed") return reject(409, "not_closed");
      this.phase = "iteration";
      this.prd = { ...this.prd, stale: true, stale_reasons: [{ code: "upstream_reopened", message: "專案重新打開過" }] };
      return send({ action: "back", phase: this.phase, run: null }, 202);
    }
    if (/^\/checkpoints\/[^/]+\/decision$/.test(path)) {
      Object.assign(this.revisions.at(-1)!, { status: "running", stage: "editing", checkpoint_id: null });
      this.ticks = 0;
      return send(this.project(), 202);
    }
    return reject(404, "not_in_fake");
  }

  private regenerate(body: Json) {
    this.set = { ...this.set, version: this.set.version + 1, run_id: body.run_id as string, base_version: (body.base_version as number) ?? this.version, note: (body.note as string) ?? null, selectable_base_versions: Array.from({ length: this.version }, (_, i) => i + 1) } as typeof this.set;
  }
}
