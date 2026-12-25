// backend 建立的一輪測試：建立、停止、花費到上限時暫停、續跑、存檔與進度事件（MVP 契約 §2.5、§3）。
// 每個狀態都先寫入檔案，再更新記憶體與送出事件；執行器關閉時不改狀態，由下次啟動的復原標為中斷。
import { readFileSync } from "node:fs";
import { setTimeout as sleep } from "node:timers/promises";
import { latestAttempts } from "../../shared/attempts.ts";
import { chartData, hashJson } from "../../shared/derive.ts";
import type { ExecutionErrorReason } from "../../shared/generated/common.schema.d.ts";
import type { Evidence } from "../../shared/generated/evidence.schema.d.ts";
import type { CreateRunRequest, RunResult, RunView } from "../../shared/generated/internal.schema.d.ts";
import type { RunEvent } from "../../shared/generated/run-event.schema.d.ts";
import type { TaskAttempt } from "../../shared/generated/task-attempt.schema.d.ts";
import type { TestRun } from "../../shared/generated/test-run.schema.d.ts";
import { underPrefix, type TaskBrowser, type TaskBrowserOptions } from "../browser/index.ts";
import { openRunLog, pendingAttempt, runTask, type AttemptResult, type RunLog } from "../runner/index.ts";
import { createFeed } from "../runs/feed.ts";
import { files, type Storage } from "../storage/index.ts";
import { backendSteps, type Backend } from "./backend.ts";
import { InternalError } from "./errors.ts";

export type InternalRunsOptions = {
  storage: Storage; backend: Backend;
  /** 開一個全新的瀏覽器；連線限制由呼叫端決定。 */
  openBrowser: (options: Pick<TaskBrowserOptions, "limits" | "viewport" | "signal">) => Promise<TaskBrowser>;
  /** 遮蔽執行器自己的機密（兩個 token）。 */
  redact: (text: string) => string;
  /** 不能當作受測對象的「主機:埠」，例如 API 與前端。 */
  isBlocked: (url: string) => boolean;
  /** 啟動時復原失敗的測試：檔案寫著進行中，但沒有人在執行。 */
  unrecovered?: readonly string[];
  /** 供日誌使用；可能含網址，不可顯示。 */
  onError?: (error: unknown, runId: string) => void;
};
export type InternalRuns = ReturnType<typeof createInternalRuns>;
type RunError = NonNullable<TestRun["error"]>;
type Progress = RunView["progress"];
type Pause = NonNullable<TestRun["pause"]>;
type Active = {
  run: TestRun; log: RunLog; progress: Progress | null;
  stop: AbortController;
  /** 按下停止後，「停止中」寫入檔案的工作；不會丟出錯誤。 */
  stopping: Promise<void> | null;
  changes: Promise<unknown>;
  /** 結果已決定，正在寫入最後狀態。 */
  ending: boolean;
  /** 最後狀態寫不進檔案時才有值；之後的查詢會再試著寫入。 */
  unsaved: { run: TestRun; attempts: TaskAttempt[] } | null;
  done: Promise<void>;
};
/** 這一輪為什麼停下來。 */
type Outcome = { kind: "completed" } | { kind: "stopped" } | { kind: "failed"; error: RunError } | { kind: "paused"; pause: Pause };

const VERSION = "1.2.0", SAVE_RETRY_MS = [200, 1000], WORKING = ["pending", "running", "stopping"];
const labels = new Map((JSON.parse(readFileSync(new URL("../../../contracts/catalog/reason-codes.v1.json", import.meta.url), "utf8")) as { reasons: { code: string; label: string }[] }).reasons.map((r) => [r.code, r.label]));
const failure = (code: RunError["code"], message = labels.get(code) ?? code): Outcome => ({ kind: "failed", error: { code, message } });
const now = () => new Date().toISOString();
const IDLE = { stage: "waiting", currentAttemptId: null, currentActionCount: null, currentMaxActions: null } as const;

function progressOf(attempts: readonly TaskAttempt[], last: Omit<Progress, "counts"> | null): Progress {
  const count = (status: TaskAttempt["scheduleStatus"]) => attempts.filter((a) => a.scheduleStatus === status).length;
  const { stage, currentAttemptId, currentActionCount, currentMaxActions } = last ?? IDLE;
  return { stage, currentAttemptId, currentActionCount, currentMaxActions, counts: { pending: count("pending"), running: count("running"), finished: count("finished"), interrupted: count("interrupted"), not_run: count("not_run") } };
}
function viewOf(run: TestRun, attempts: readonly TaskAttempt[], last: Omit<Progress, "counts"> | null): RunView {
  const { runId, status, stopReason, error, pause, startedAt, endedAt } = run;
  const at = WORKING.includes(status) ? last : status === "paused" ? null : { ...IDLE, stage: "ended" as const };
  return { runId, status, stopReason, error, pause, progress: progressOf(attempts, at), attempts: [...attempts], startedAt, endedAt };
}
const notRun = (attempt: TaskAttempt, scheduleReason: "user_stopped" | "run_failed" | "budget_paused"): TaskAttempt => ({ ...attempt, scheduleStatus: "not_run", scheduleReason });

/** schema 檢查不到的部分：受測位置與任務要互相對得上，而且不能指向產品自己的服務。 */
function check({ target, personas, tasks }: CreateRunRequest, isBlocked: (url: string) => boolean): void {
  const allowed = new Set(target.allowedOrigins.map((o) => new URL(o).origin)), unique = (ids: string[]) => new Set(ids).size === ids.length;
  const inside = (url: string) => allowed.has(new URL(url).origin) && underPrefix(url, target.pathPrefix);
  const earlier = new Set<string>();
  const ok = target.network === "preview" && inside(target.startUrl) && ![...allowed].some(isBlocked) && unique(personas.map((p) => p.personaId)) && unique(tasks.map((t) => t.taskId))
    && tasks.every(({ taskId, startConditions, allowedScope }) => {
      const good = inside(startConditions.startUrl) && allowedScope.origins.every((o) => allowed.has(new URL(o).origin)) && startConditions.prerequisiteTaskIds.every((id) => earlier.has(id));
      earlier.add(taskId);
      return good;
    });
  if (!ok) throw new InternalError("validation_failed");
}

export function createInternalRuns({ storage, backend, openBrowser, redact, isBlocked, unrecovered = [], onError = () => {} }: InternalRunsOptions) {
  const feed = createFeed((runId) => storage.readLog(files.events(runId))), streams = new Map<() => void, string>(), closing = new AbortController();
  const broken = new Set(unrecovered), startedAt = now();
  /** 還在記憶體中的測試：進行中的那一輪，以及最後狀態還沒存進檔案的。暫停中的只在檔案裡。 */
  const live = new Map<string, Active>();
  const working = () => [...live.values()].find((a) => !a.unsaved);
  /** 建立、停止暫停中的一輪與續跑依序處理，才不會同時開始兩輪。 */
  let last: Promise<unknown> = Promise.resolve();
  function inTurn<T>(work: () => Promise<T>): Promise<T> {
    const result = last.then(() => { if (closing.signal.aborted) throw new InternalError("internal_error"); return work(); });
    last = result.catch(() => {});
    return result;
  }

  // ---- 讀取 ----
  async function saved(runId: string): Promise<{ run: TestRun; attempts: TaskAttempt[] }> {
    const run = await storage.read(files.testRun(runId)), lost = run && isLost(run);
    const attempts = await storage.read(files.attempts(runId)).catch((error: unknown) => { if (lost) return null; throw error; });
    if (lost) return interrupted(run, attempts);
    if (!run || !attempts) throw new InternalError("not_found");
    return { run, attempts: attempts.sort((a, b) => a.order - b.order) };
  }
  /** 復原失敗、而且檔案寫著進行中（或已由下面補存為中斷）。啟動時剛好讀不到、其實是暫停或已結束的，照檔案上的狀態。 */
  const isLost = (run: TestRun) => broken.has(run.runId) && (WORKING.includes(run.status) || run.stopReason === "app_interrupted");
  /** 復原失敗的一輪不會再有進展：一律當作程式中斷，每次查詢都再試著存檔。讀不到的任務紀錄不猜。 */
  async function interrupted(old: TestRun, stored: TaskAttempt[] | null): Promise<{ run: TestRun; attempts: TaskAttempt[] }> {
    const attempts = (stored ?? []).map((a): TaskAttempt => (a.scheduleStatus === "running" ? { ...a, scheduleStatus: "interrupted", scheduleReason: "app_interrupted", endedAt: startedAt }
      : a.scheduleStatus === "pending" ? { ...a, scheduleStatus: "not_run", scheduleReason: "app_interrupted" } : a)).sort((a, b) => a.order - b.order);
    if (!WORKING.includes(old.status)) return { run: old, attempts };
    const run: TestRun = { ...old, status: "failed", stopReason: "app_interrupted", error: { code: "app_interrupted", message: labels.get("app_interrupted") ?? "app_interrupted" }, pause: null, endedAt: startedAt };
    try {
      if (stored) await storage.write(files.attempts(run.runId), attempts);
      await storage.write(files.testRun(run.runId), run); // 最後才寫，和復原的順序相同
    } catch (error) { onError(error, run.runId); }
    return { run, attempts };
  }
  /** 目前的紀錄；記憶體中有就用記憶體的。 */
  async function latest(runId: string) {
    const active = live.get(runId);
    if (active?.unsaved) await persist(active, active.unsaved).catch((error: unknown) => onError(error, runId)); // 磁碟恢復後補存
    if (active?.unsaved && live.has(runId)) return { ...active.unsaved, progress: null };
    if (active && live.has(runId)) return { run: active.run, attempts: [...active.log.attempts], progress: active.progress };
    return { ...await saved(runId), progress: null };
  }
  async function get(runId: string): Promise<RunView> {
    const { run, attempts, progress } = await latest(runId);
    return viewOf(run, attempts, progress);
  }
  async function result(runId: string): Promise<RunResult> {
    const { run, attempts } = await latest(runId);
    if (WORKING.includes(run.status)) throw new InternalError("run_not_finished");
    const [actions, evidence] = await Promise.all([storage.readLog(files.actions(runId)), storage.readLog(files.evidence(runId))]);
    // 重跑過的任務保留舊紀錄供回查，但點擊圖只算最新的。
    const current = latestAttempts(attempts), ids = new Set<string>(current.map((a) => a.attemptId)), own = (x: { attemptId: string }) => ids.has(x.attemptId);
    const chart = chartData({ attempts: current, actions: actions.filter(own), evidence: evidence.filter(own) }, { personaIds: run.request.personas.map((p) => p.personaId), taskIds: run.request.tasks.map((t) => t.taskId) });
    return { runId, attempts, actions, evidence, chart } as RunResult;
  }
  async function evidence(runId: string, evidenceId: string): Promise<Evidence> {
    if (!await storage.read(files.testRun(runId))) throw new InternalError("not_found");
    const found = (await storage.readLog(files.evidence(runId))).find((e) => e.evidenceId === evidenceId);
    if (!found) throw new InternalError("not_found");
    return found;
  }
  async function image(runId: string, evidenceId: string): Promise<Buffer> {
    const png = await storage.readPng(files.evidenceImage(runId, (await evidence(runId, evidenceId)).evidenceId));
    if (!png) throw new InternalError("not_found");
    return png;
  }

  // ---- 開始 ----
  async function activate(run: TestRun, attempts: readonly TaskAttempt[]): Promise<Active> {
    const log = await openRunLog({ storage, run, attempts, onEvent: (event) => {
      if (event.type === "progress.updated") active.progress = event.data;
      feed.publish(event);
    } });
    const active: Active = { run, log, progress: null, stop: new AbortController(), stopping: null, changes: Promise.resolve(), ending: false, unsaved: null, done: Promise.resolve() };
    return active;
  }
  async function noneWorking(): Promise<void> {
    const other = working();
    if (other?.ending) await other.done; // 只剩最後的事件還在寫，不誤報還有測試在執行
    if (working()) throw new InternalError("run_already_active");
  }
  const create = (request: CreateRunRequest): Promise<RunView> => inTurn(async () => {
    const { runId } = request, requestSha256 = hashJson(request), known = live.get(runId)?.run ?? await storage.read(files.testRun(runId));
    if (known) {
      if (known.requestSha256 !== requestSha256) throw new InternalError("run_conflict");
      return get(runId); // 重送：回同一輪，不重新開始
    }
    check(request, isBlocked);
    await noneWorking();
    const run: TestRun = { schemaVersion: VERSION, runId, request: request as TestRun["request"], requestSha256, status: "pending", stopReason: null, error: null, pause: null, createdAt: now(), startedAt: null, stopRequestedAt: null, endedAt: null };
    const attempts = request.personas.flatMap((p, i) => request.tasks.map((t, j) => pendingAttempt(runId, p.personaId, t.taskId, i * request.tasks.length + j + 1)));
    // test-run.json 最後寫：沒有它的資料夾不算一輪測試，中途失敗時可以用同一個編號重來。
    await storage.write(files.attempts(runId), attempts);
    const active = await activate(run, attempts);
    await storage.write(files.testRun(runId), run);
    live.set(runId, active);
    const view = viewOf(run, attempts, null);
    active.done = execute(active, null);
    return view;
  });

  /** 暫停時正在跑的人設從第一個任務重做：每個任務新增一筆，舊的留著供回查。 */
  const resume = (runId: string): Promise<RunView> => inTurn(async () => {
    const active = live.get(runId);
    if (active && !active.ending) return get(runId); // 已經在跑，重送不影響
    await active?.done;
    const { run, attempts } = await saved(runId);
    if (run.status !== "paused" || !run.pause) throw new InternalError("run_not_active");
    await noneWorking();
    const { personaId } = run.pause, highest = Math.max(...attempts.map((a) => a.order));
    broken.delete(runId); // 從這裡起由記憶體裡的這一輪負責
    const next = await activate(run, attempts);
    // 上次續跑到一半就中斷時，可能已經有新增、但沒開始的任務。
    for (const a of attempts) if (a.personaId === personaId && a.scheduleStatus === "pending") await next.log.saveAttempt(notRun(a, "budget_paused"));
    await next.log.addAttempts(run.request.tasks.map((t, i) => pendingAttempt(runId, personaId, t.taskId, highest + i + 1)));
    await changeRun(next, () => ({ status: "running", pause: null }));
    live.set(runId, next);
    const view = viewOf(next.run, next.log.attempts, null);
    next.done = execute(next, personaId);
    return view;
  });

  // ---- 執行 ----
  /** 存好檔案才更新記憶體並送出事件。輪到這一筆時才決定怎麼改；回傳 null 就不改。 */
  function changeRun(active: Active, change: (run: TestRun) => Partial<TestRun> | null): Promise<void> {
    const work = active.changes.then(async () => {
      const patch = change(active.run);
      if (!patch) return;
      const next: TestRun = { ...active.run, ...patch };
      await storage.write(files.testRun(next.runId), next);
      active.run = next;
      await active.log.emit("run.status_changed", { status: next.status, stopReason: next.stopReason, error: next.error });
    });
    active.changes = work.catch(() => {});
    return work;
  }
  /** 任務迴圈用的紀錄：先記下「停止中」再記任務中斷；執行器關閉時不再改狀態。 */
  function taskLog({ log, ...active }: Active, owner: Active): RunLog {
    void active;
    const gate = async (work: () => Promise<void>) => { await owner.stopping; if (!closing.signal.aborted) await work(); };
    return { get attempts() { return log.attempts; }, recorder: log.recorder, emit: log.emit, addAttempts: log.addAttempts, saveAttempt: (a) => gate(() => log.saveAttempt(a)), progress: (...args) => gate(() => log.progress(...args)) };
  }

  async function execute(active: Active, first: string | null): Promise<void> {
    const { runId } = active.run, ended: { attempt?: TaskAttempt } = {};
    let outcome: Outcome;
    try { outcome = await runAll(active, first, ended); } catch (error) {
      onError(error, runId);
      outcome = failure(error instanceof Error && ["StorageDataError", "ApiError"].includes(error.name) ? "storage_failed" : "internal_error");
    }
    if (closing.signal.aborted) return;
    active.ending = true; // 從這裡開始不再接受停止，結果不會中途改變
    if (active.stop.signal.aborted) outcome = { kind: "stopped" };
    await settle(active, outcome, ended.attempt).catch((error: unknown) => onError(error, runId));
  }

  /** 人設 1 的全部任務 → 人設 2 ……；續跑時先做被暫停的那一位。 */
  async function runAll(active: Active, first: string | null, ended: { attempt?: TaskAttempt }): Promise<Outcome> {
    const { run: { runId, request }, stop } = active, { limits, viewport, target } = request, log = taskLog(active, active);
    await changeRun(active, (run) => (stop.signal.aborted ? null : run.status === "running" ? null : { status: "running", startedAt: run.startedAt ?? now() }));
    const todo = active.log.attempts.filter((a) => a.scheduleStatus === "pending").sort((a, b) => Number(b.personaId === first) - Number(a.personaId === first) || a.order - b.order);
    let browser: TaskBrowser | null = null, personaId: string | null = null, errors = 0;
    const closeBrowser = async () => {
      const old = browser;
      browser = null;
      try { await old?.close(); } catch (error) { onError(error, runId); }
    };
    try {
      for (const { attemptId, taskId, personaId: next } of todo) {
        if (stop.signal.aborted) return { kind: "stopped" };
        if (next !== personaId) { await closeBrowser(); personaId = next; } // 人設之間不共用登入、cookie 與頁面
        if (stop.signal.aborted) return { kind: "stopped" };
        const persona = request.personas.find((p) => p.personaId === next)!, task = request.tasks.find((t) => t.taskId === taskId)!;
        const { attempt, endsRun, halted, error }: AttemptResult = await runTask({
          plan: { runId, persona, task, limits, target: { kind: "project_url" }, siteUrl: target.startUrl, pathPrefix: target.pathPrefix },
          attemptId, log, stop: stop.signal, login: async () => null, redactor: async () => redact,
          steps: backendSteps({ backend, runId, attemptId, persona, task, viewport }),
          browser: async () => {
            if (task.startConditions.session === "fresh") await closeBrowser();
            return browser ??= await openBrowser({ limits, viewport, signal: closing.signal });
          },
        });
        ended.attempt = attempt;
        if (error && !(stop.signal.aborted && error instanceof Error && error.name === "AbortError")) onError(error, runId); // 停止造成的中斷不是問題
        if (stop.signal.aborted || halted === "ended") return { kind: "stopped" };
        if (endsRun) return failure(endsRun);
        if (halted === "budget") return { kind: "paused", pause: { reason: "budget_exceeded", personaId: next as Pause["personaId"], pausedAt: now() } };
        if (attempt.stopReason === "browser_crashed" || attempt.stopReason === "browser_tool_failed") await closeBrowser();
        errors = attempt.outcome === "execution_error" ? errors + 1 : 0;
        if (errors >= limits.maxConsecutiveExecutionErrors) {
          const code = attempt.outcomeReason as ExecutionErrorReason;
          return failure(code, `連續 ${errors} 個任務發生執行錯誤，所以中止這一輪。最後一個是：${labels.get(code) ?? code}。`);
        }
      }
      return { kind: "completed" };
    } finally { await closeBrowser(); }
  }

  // ---- 結束與暫停 ----
  async function settle(active: Active, outcome: Outcome, ended: TaskAttempt | undefined): Promise<void> {
    const { runId } = active.run;
    await active.stopping;
    const reason = outcome.kind === "stopped" ? "user_stopped" : "run_failed";
    const attempts = active.log.attempts.map((stored): TaskAttempt => {
      const attempt = stored.attemptId === ended?.attemptId ? ended : stored; // 最後一個結果可能剛才沒存成功
      if (attempt.scheduleStatus === "running") return { ...attempt, scheduleStatus: "interrupted", scheduleReason: outcome.kind === "paused" ? "budget_paused" : reason, endedAt: now() };
      if (attempt.scheduleStatus !== "pending") return attempt;
      // 暫停時，這位人設還沒做的任務不留著：續跑會從第一個任務重新列出。其他人設照舊等待。
      if (outcome.kind === "paused") return attempt.personaId === outcome.pause.personaId ? notRun(attempt, "budget_paused") : attempt;
      return notRun(attempt, reason);
    });
    const run: TestRun = { ...active.run, ...(outcome.kind === "paused" ? { status: "paused", pause: outcome.pause }
      : { status: outcome.kind, stopReason: outcome.kind === "completed" ? null : reason, error: outcome.kind === "failed" ? outcome.error : null, endedAt: now() }) };
    for (const wait of [...SAVE_RETRY_MS, null]) {
      try { return await persist(active, { run, attempts }); } catch (error) {
        onError(error, runId);
        if (wait === null || closing.signal.aborted) break;
        await sleep(wait);
      }
    }
    active.unsaved = { run, attempts };
    endStreams(runId); // 事件也寫不進去，讓 backend 重新查詢
  }
  const saving = new Map<Active, Promise<void>>();
  /** 同時有好幾個查詢要補存時只存一次。 */
  function persist(active: Active, final: { run: TestRun; attempts: TaskAttempt[] }): Promise<void> {
    let work = saving.get(active);
    if (!work) saving.set(active, work = write(active, final).finally(() => saving.delete(active)));
    return work;
  }
  async function write(active: Active, { run, attempts }: { run: TestRun; attempts: TaskAttempt[] }): Promise<void> {
    for (const attempt of attempts) if (hashJson(active.log.attempts.find((a) => a.attemptId === attempt.attemptId)) !== hashJson(attempt)) await active.log.saveAttempt(attempt);
    await active.log.progress(run.status === "paused" ? "waiting" : "ended");
    await changeRun(active, () => run);
    live.delete(run.runId);
    if (run.status !== "paused") endStreams(run.runId);
  }
  function endStreams(runId: string): void { for (const [end, id] of streams) if (id === runId) { streams.delete(end); end(); } }

  // ---- 停止 ----
  async function stop(runId: string): Promise<RunView> {
    const active = live.get(runId);
    if (!active || active.unsaved) return stopPaused(runId);
    if (active.ending && !active.stopping) { await active.done; return stopPaused(runId); } // 可能剛好停在暫停
    if (!active.stopping) {
      const stopRequestedAt = now();
      active.stop.abort(); // 同一刻起，不會再有新的任務、操作或 decide 請求
      active.stopping = changeRun(active, ({ status }) => (status === "running" ? { status: "stopping", stopRequestedAt } : { stopRequestedAt })).catch((error: unknown) => {
        onError(error, runId); // 沒存成功仍然照樣停止，最後狀態會再試著寫入
        active.run = { ...active.run, status: "stopping", stopRequestedAt };
      });
    }
    await active.stopping;
    return get(runId);
  }
  const stopPaused = (runId: string): Promise<RunView> => inTurn(async () => {
    if (live.has(runId) && !live.get(runId)!.unsaved) return stop(runId); // 排隊期間剛好續跑了
    const { run, attempts } = await saved(runId);
    if (isLost(run)) return get(runId); // 早就沒有在執行，直接回已中斷的結果
    if (run.status === "stopped") return get(runId); // 重送停止：回同樣的結果
    if (run.status !== "paused") throw new InternalError("run_not_active");
    const active = await activate(run, attempts), at = now();
    await write(active, { run: { ...run, status: "stopped", stopReason: "user_stopped", pause: null, stopRequestedAt: at, endedAt: at }, attempts: attempts.map((a) => (a.scheduleStatus === "pending" ? notRun(a, "user_stopped") : a)) });
    return get(runId);
  });

  return {
    create, get, result, stop, resume, evidence, image,
    /** 補送 after 之後的事件並持續接收，直到呼叫回傳的函式。onEnd：之後不會再有事件，請關閉連線。暫停時連線保留。 */
    async follow(runId: string, after: number, deliver: (event: RunEvent) => void, onEnd: () => void): Promise<() => void> {
      if (closing.signal.aborted) throw new InternalError("internal_error");
      const { run } = await latest(runId);
      streams.set(onEnd, runId);
      try {
        const cancel = await feed.follow(runId, after, deliver);
        if (["stopped", "completed", "failed"].includes(run.status) && streams.delete(onEnd)) onEnd();
        return () => { streams.delete(onEnd); cancel(); };
      } catch (error) {
        if (!streams.delete(onEnd) || !broken.has(runId)) throw error;
        onEnd(); // 事件檔讀不到；結束連線，讓 backend 改用查詢
        return () => {};
      }
    },
    /** 停下進行中的測試並關閉瀏覽器，不改寫狀態。要在關閉儲存之前呼叫。 */
    async close(): Promise<void> {
      closing.abort();
      const halt = async () => { for (const active of live.values()) active.stop.abort(); await Promise.all([...live.values()].map((a) => a.done)); };
      await halt();
      await last;
      await halt();
      await Promise.allSettled(saving.values());
      for (const end of streams.keys()) end();
      streams.clear();
    },
  };
}
