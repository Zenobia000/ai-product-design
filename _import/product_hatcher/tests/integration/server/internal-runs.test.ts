// /internal/runs：真的 HTTP 假 backend、假的瀏覽器，走完整的路由、排程、存檔與復原。
import { appendFile, mkdir, mkdtemp, readFile, readdir, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, beforeEach, expect, test } from "vitest";
import { buildApp } from "../../../src/server/app.ts";
import { loadConfig } from "../../../src/server/config.ts";
import { createBackend } from "../../../src/server/internal/backend.ts";
import { validator } from "../../../src/shared/contracts.ts";
import type { CreateRunRequest, DecideRequest, RunResult, RunView } from "../../../src/shared/generated/internal.schema.d.ts";
import example from "../../../contracts/examples/valid/internal/create-run.request.json" with { type: "json" };
import firstDecide from "../../../contracts/examples/valid/internal/decide-first.request.json" with { type: "json" };
import { fakeBackend, type FakeBackend, type Script } from "../../fixtures/fake-backend.ts";
import { AUTH, TOKENS } from "../../fixtures/tokens.ts";
import { fakeBrowser } from "../runner/fake-browser.ts";

const isError = validator("internal.schema.json#/$defs/error");
const CLICK = { name: "click", input: { elementId: "e1", x: null, y: null, clickCount: 1, reason: "找開放時間" } }, LOOK = { name: "wait_and_observe", input: { reason: "先看畫面" } };
const FINISH = { name: "finish_task", input: { claim: "completed", explanation: "看到了星期六 09:00。" } };
let dir: string, backend: FakeBackend, app: Awaited<ReturnType<typeof buildApp>>, opened: ReturnType<typeof fakeBrowser>[], logs: string, answer: () => string;

async function start(script?: Script, env: Record<string, string> = {}, webRoot = join(dir, "none")) {
  if (script) backend = await fakeBackend(script);
  const config = loadConfig({ ...process.env, UXT_DATA_DIR: join(dir, "data"), UXT_SECRETS_DIR: join(dir, "keys"), UXT_BACKEND_URL: backend.url, ...env });
  app = await buildApp({ config, webRoot, logStream: { write: (line) => { logs += line; } }, openBrowser: async () => {
    const fake = fakeBrowser({ first: { text: "圖書館", elements: [["button", "開放時間"]] }, act: () => ({ to: { text: answer(), elements: [["button", "回首頁"]] } }) });
    opened.push(fake);
    return fake.browser;
  } });
}
beforeEach(async () => { dir = await mkdtemp(join(tmpdir(), "uxt-internal-")); opened = []; logs = ""; answer = () => "星期六 09:00"; });
afterEach(async () => { await app.close(); await backend.stop(); await rm(dir, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 }); });

const call = (method: "GET" | "POST", path: string, payload?: object, headers: Record<string, string> = {}) =>
  app.inject({ method, url: `/internal${path}`, headers: { ...AUTH, host: "127.0.0.1:4310", ...headers }, ...(payload && { payload }) });
/** personas 位人設 × tasks 個任務。 */
function request(personas = 1, tasks = 1, runId = "run_one"): CreateRunRequest {
  const base = structuredClone(example) as unknown as CreateRunRequest & { personas: object[]; tasks: { successCriteria: object[] }[] };
  const two = (n: number) => String(n + 1).padStart(2, "0");
  return { ...base, runId,
    personas: Array.from({ length: personas }, (_, i) => ({ ...base.personas[0], personaId: `per_${two(i)}` })),
    tasks: Array.from({ length: tasks }, (_, i) => ({ ...base.tasks[0], taskId: `tsk_${two(i)}`, successCriteria: base.tasks[0]!.successCriteria.map((c) => ({ ...c, criterionId: `crt_${two(i)}-1` })) })) } as unknown as CreateRunRequest;
}
const view = async (runId = "run_one") => (await call("GET", `/runs/${runId}`)).json<RunView>();
const until = async (status: RunView["status"], runId = "run_one") => { await expect.poll(async () => (await view(runId)).status, { timeout: 10_000 }).toBe(status); return view(runId); };
const result = async (runId = "run_one") => { const r = await call("GET", `/runs/${runId}/result`); expect(r.statusCode, r.body).toBe(200); return r.json<RunResult>(); };
const refused = (response: Awaited<ReturnType<typeof call>>, status: number, code: string) => { expect(response.json()).toMatchObject({ error: { code } }); expect(response.statusCode).toBe(status); expect(isError(response.json())).toBe(true); };
/** 先看畫面、按一下、完成。 */
const happy = ({ turn }: DecideRequest) => [LOOK, CLICK, FINISH][turn - 1]!;

test("建立一輪、走完、取得結果、證據與事件", async () => {
  await start({ decide: happy });
  const created = await call("POST", "/runs", request(2, 2));
  expect(created.statusCode, created.body).toBe(200);
  expect(created.json<RunView>().attempts).toHaveLength(4);
  const done = await until("completed");
  expect(done.attempts.map((a) => [a.personaId, a.taskId, a.scheduleStatus, a.outcome])).toEqual([["per_01", "tsk_01", "finished", "completed"], ["per_01", "tsk_02", "finished", "completed"], ["per_02", "tsk_01", "finished", "completed"], ["per_02", "tsk_02", "finished", "completed"]]);
  const { actions, evidence, chart } = await result();
  expect(actions.filter((a) => a.status !== "in_progress")).toHaveLength(4);
  expect(chart.totals.personaCount).toBe(2);
  const id = evidence[0]!.evidenceId;
  expect((await call("GET", `/runs/run_one/evidence/${id}`)).json()).toMatchObject({ evidenceId: id });
  expect((await call("GET", `/runs/run_one/evidence/${id}/image`)).headers["content-type"]).toBe("image/png");
  const events = (await call("GET", "/runs/run_one/events?after=0")).body;
  expect(events).toContain('"status":"completed"');
  expect(backend.problems).toEqual([]);
  expect(opened.every((b) => b.closed)).toBe(true);
  refused(await call("POST", "/runs/run_one/stop"), 409, "run_not_active");
});

test("第一次問 AI 不附畫面，也不透露成功條件、次數上限與網址", async () => {
  await start({ decide: happy });
  await call("POST", "/runs", request());
  await until("completed");
  const first = JSON.stringify(backend.seen[0]!.body);
  expect(backend.seen[0]!.body).not.toHaveProperty("screenshot");
  for (const secret of ["星期六 09:00", "crt_01-1", "maxActions", "127.0.0.1"]) expect(first).not.toContain(secret);
});

/** 每按一下就換一頁，每頁都想放棄；fails 裡的任務（從 1 算起）改為回覆一直不能用。 */
function restless(fails: number[] = []): Script {
  const order: string[] = [];
  let page = 0;
  answer = () => `第 ${++page} 頁，沒有開放時間`;
  return {
    decide: ({ attemptId, turn }) => {
      if (!order.includes(attemptId)) order.push(attemptId);
      if (fails.includes(order.indexOf(attemptId) + 1)) return { error: "model_output_invalid" };
      return turn === 1 ? LOOK : turn % 2 ? CLICK : { name: "finish_task", input: { claim: "gave_up", explanation: "看過的頁面都沒有開放時間。" } };
    },
    // 這個任務的條件由程式核對，送去判定的清單是空的；backend 會補一筆佔位（契約要求至少一筆）。
    judge: () => ({ criteria: [{ criterionId: "none", verdict: "uncertain", rationale: "沒有需要核對的條件。", quote: null, evidenceIds: [] }], blockedReason: null, blockedRationale: null, blockedEvidenceIds: [] }),
  };
}
test("每位人設都太早放棄：都是未完成，不算執行錯誤，整輪照樣跑完", async () => {
  await start(restless());
  await call("POST", "/runs", request(5));
  await expect.poll(async () => (await view()).endedAt, { timeout: 10_000 }).toBeTruthy();
  const done = await view();
  expect(done.attempts.map((a) => [a.outcome, a.outcomeReason])).toEqual(Array(5).fill(["not_completed", "persona_gave_up"]));
  expect(backend.problems).toEqual([]);
});
test("連續錯誤的計算：中間有人設正常放棄就重新算起", async () => {
  await start(restless([1, 2, 4, 5]));
  await call("POST", "/runs", request(6));
  await expect.poll(async () => (await view()).endedAt, { timeout: 10_000 }).toBeTruthy();
  const done = await view();
  expect(done.attempts.map((a) => a.outcome)).toEqual(["execution_error", "execution_error", "not_completed", "execution_error", "execution_error", "not_completed"]);
});

test("停止：立刻中斷等待中的 decide，不再送請求", async () => {
  await start({ decide: ({ turn }) => (turn === 1 ? LOOK : "hang") });
  await call("POST", "/runs", request(1, 2));
  await expect.poll(() => backend.seen.length).toBe(2);
  const response = await call("POST", "/runs/run_one/stop");
  expect(response.statusCode, response.body).toBe(200);
  const done = await until("stopped");
  expect(done.attempts.map((a) => [a.scheduleStatus, a.scheduleReason])).toEqual([["interrupted", "user_stopped"], ["not_run", "user_stopped"]]);
  await expect.poll(() => backend.closed.length).toBe(1);
  expect(backend.seen).toHaveLength(2);
  expect(opened[0]!.closed).toBe(true);
  expect(logs).not.toContain("run problem"); // 正常停止不記成錯誤
  expect((await call("POST", "/runs/run_one/stop")).json<RunView>()).toMatchObject({ status: "stopped" }); // 重送停止，結果相同
  refused(await call("POST", "/runs/run_one/resume"), 409, "run_not_active");
});

test("花費到上限就暫停；續跑時，那位人設從第一個任務重做，舊紀錄保留", async () => {
  let budget = true;
  // 人設 1 的第二個任務問第二次時，花費到上限。
  await start({ decide: (body) => (budget && body.turn === 2 && new Set(backend.seen.map((x) => x.body.attemptId)).size === 2 ? { error: "budget_exceeded", status: 402 } : happy(body)) });
  await call("POST", "/runs", request(2, 2));
  const paused = await until("paused");
  expect(paused.pause).toMatchObject({ reason: "budget_exceeded" });
  expect(paused.error).toBeNull();
  expect(paused.endedAt).toBeNull();
  expect(paused.attempts.map((a) => [a.scheduleStatus, a.scheduleReason])).toEqual([["finished", null], ["interrupted", "budget_paused"], ["pending", null], ["pending", null]]);
  const interrupted = paused.attempts[1]!;
  expect(paused.pause!.personaId).toBe("per_01");
  expect(opened.every((b) => b.closed)).toBe(true);
  expect((await call("GET", "/runs/run_one/result")).statusCode).toBe(200);

  budget = false;
  expect((await call("POST", "/runs/run_one/resume")).json<RunView>()).toMatchObject({ status: "running", pause: null });
  const done = await until("completed"), again = done.attempts.filter((a) => a.order > 4);
  expect(again.map((a) => [a.personaId, a.taskId, a.order, a.outcome])).toEqual([[interrupted.personaId, "tsk_01", 5, "completed"], [interrupted.personaId, "tsk_02", 6, "completed"]]);
  expect(done.attempts.find((a) => a.attemptId === interrupted.attemptId)).toMatchObject({ scheduleStatus: "interrupted", scheduleReason: "budget_paused" });
  expect((await result()).attempts).toHaveLength(6);
  expect(backend.problems).toEqual([]);
}, 20_000);

test("暫停中可以直接停止，也撐得過執行器重新啟動", async () => {
  await start({ decide: () => ({ error: "budget_exceeded", status: 402 }) });
  await call("POST", "/runs", request(1, 2));
  await until("paused");
  await app.close();
  await start();
  expect((await view()).status).toBe("paused");
  expect((await call("POST", "/runs/run_one/stop")).json<RunView>()).toMatchObject({ status: "stopped", stopReason: "user_stopped", pause: null });
  refused(await call("POST", "/runs/run_one/resume"), 409, "run_not_active");
});

test("執行中重新啟動執行器：標為失敗與程式中斷，已完成的保留", async () => {
  await start({ decide: (body) => (body.attemptId === first ? happy(body) : body.turn === 1 ? LOOK : "hang") });
  let first = "";
  const created = (await call("POST", "/runs", request(1, 2))).json<RunView>();
  first = created.attempts[0]!.attemptId;
  await expect.poll(async () => (await view()).attempts.map((a) => a.scheduleStatus), { timeout: 10_000 }).toContain("running");
  await expect.poll(() => backend.seen.some((s) => "turn" in s.body && s.body.turn === 2)).toBe(true);
  await app.close();
  await start();
  const after = await view();
  expect(after).toMatchObject({ status: "failed", stopReason: "app_interrupted" });
  expect(after.attempts.map((a) => a.scheduleStatus)).not.toContain("running");
  expect(after.attempts.map((a) => a.scheduleStatus)).not.toContain("pending");
  expect((await call("GET", "/runs/run_one/result")).statusCode).toBe(200);
});

test("重送建立：內容相同回同一輪，不同就拒絕；同時只跑一輪", async () => {
  await start({ decide: ({ turn }) => (turn === 1 ? LOOK : "hang") });
  const [a, b] = await Promise.all([call("POST", "/runs", request()), call("POST", "/runs", request())]);
  expect(a.json<RunView>().attempts[0]!.attemptId).toBe(b.json<RunView>().attempts[0]!.attemptId);
  refused(await call("POST", "/runs", request(2)), 409, "run_conflict");
  refused(await call("POST", "/runs", request(1, 1, "run_two")), 409, "run_already_active");
  refused(await call("GET", "/runs/run_one/result"), 409, "run_not_finished");
  await call("POST", "/runs/run_one/stop");
  await until("stopped");
});

test("backend 中途重新啟動：用同一個 turn、同樣內容重送，不重複計費", async () => {
  let dropped = false;
  await start({ decide: (body) => { if (body.turn === 2 && !dropped) { dropped = true; return "drop"; } return happy(body); } });
  await call("POST", "/runs", request());
  await expect.poll(() => dropped).toBe(true);
  await backend.stop();
  await new Promise((done) => setTimeout(done, 600));
  await backend.restart();
  const done = await until("completed");
  expect(done.attempts[0]!.outcome).toBe("completed");
  const second = backend.seen.filter((s) => "turn" in s.body && s.body.turn === 2);
  expect(second.length).toBeGreaterThan(1);
  expect(new Set(second.map((s) => JSON.stringify(s.body))).size).toBe(1);
  expect(backend.charged).toBe(3);
}, 20_000);

test.each([
  ["unauthorized", 401, "failed", ["interrupted", "not_run"]],
  ["run_not_active", 409, "stopped", ["interrupted", "not_run"]],
])("backend 回 %s：不重試，整輪結束", async (code, status, ended, schedule) => {
  await start({ decide: () => ({ error: code as string, status: status as number }) });
  await call("POST", "/runs", request(1, 2));
  const done = await until(ended as RunView["status"]);
  expect(backend.seen).toHaveLength(1);
  if (ended === "failed") expect(done.error).toMatchObject({ code: "internal_error" });
  expect(done.attempts[1]!.scheduleStatus).toBe((schedule as string[])[1]);
});

test.each(["turn_conflict", "turn_out_of_order", "not_found"])("backend 回 %s：這個任務記為執行錯誤，實際代碼只寫進日誌", async (code) => {
  await start({ decide: (body) => (body.attemptId === backend.seen[0]!.body.attemptId ? { error: code, status: 409 } : happy(body)) });
  await call("POST", "/runs", request(1, 2));
  const done = await until("completed");
  expect(done.attempts.map((a) => [a.outcome, a.outcomeReason])).toEqual([["execution_error", "internal_error"], ["completed", "success_criteria_met"]]);
  expect(logs).toContain(`"code":"${code}"`);
  expect(JSON.stringify(done)).not.toContain(code);
});

test("等 backend 超過時限記為 model_timeout；一直連不上就結束整輪", async () => {
  await start({ decide: () => "hang" });
  const body = firstDecide as unknown as DecideRequest, signal = new AbortController().signal;
  await expect(createBackend({ url: backend.url, token: TOKENS.UXT_BACKEND_TOKEN, timeoutMs: 100 }).decide(body, signal)).rejects.toMatchObject({ reason: "model_timeout" });
  await backend.stop();
  await expect(createBackend({ url: backend.url, token: TOKENS.UXT_BACKEND_TOKEN, reconnectMs: 300 }).decide(body, signal)).rejects.toMatchObject({ reason: "internal_error", endsRun: true, code: "backend_unreachable" });
  await backend.restart();
});

test("拒絕：沒有 token、帶 Origin、產品自己的服務、範圍外的任務", async () => {
  await start({ decide: happy }, { UXT_BLOCKED_HOSTS: "api:8000,frontend", UXT_TARGET_HOSTS: "preview:4174,api,frontend" });
  refused(await call("POST", "/runs", request(), { "x-internal-token": "wrong" }), 401, "unauthorized");
  refused(await call("POST", "/runs", request(), { origin: "http://127.0.0.1:4310" }), 403, "unauthorized");
  refused(await call("GET", "/nothing"), 404, "not_found");
  const aimed = (origin: string) => { const r = structuredClone(request()) as unknown as { target: object; tasks: { startConditions: object; allowedScope: object }[] }; r.target = { network: "preview", startUrl: `${origin}/`, allowedOrigins: [origin], pathPrefix: "/" }; Object.assign(r.tasks[0]!.startConditions, { startUrl: `${origin}/` }); Object.assign(r.tasks[0]!.allowedScope, { origins: [origin] }); return r; };
  for (const origin of ["http://api:8000", "http://frontend:5173", backend.url, "https://example.com", "http://93.184.216.34", "http://10.0.0.5", "http://preview:4175", "http://localhost.example.com"]) {
    refused(await call("POST", "/runs", aimed(origin)), 422, "validation_failed");
    refused(await call("POST", "/observe", { target: aimed(origin).target, viewport: example.viewport }), 422, "validation_failed");
  }
  refused(await call("POST", "/runs", { ...request(), target: { network: "preview", startUrl: "http://127.0.0.1:4173/app/", allowedOrigins: ["http://127.0.0.1:4173"], pathPrefix: "/app/" } }), 422, "validation_failed");
  // 只能有一個來源，而且就是 startUrl 的來源。
  const own = "http://preview:4174", other = "http://demo-v2.localhost:4174";
  for (const allowedOrigins of [[own, other], [own, own], [other], []]) {
    const body = aimed(own), target = { ...body.target, allowedOrigins };
    refused(await call("POST", "/runs", { ...body, target }), 422, "validation_failed");
    refused(await call("POST", "/observe", { target, viewport: example.viewport }), 422, "validation_failed");
  }
  expect(backend.seen).toEqual([]);
  for (const origin of ["http://preview:4174", "http://demo-v2.localhost:4174"]) {
    const runId = `run_${new URL(origin).hostname.replaceAll(/\W/g, "-")}`;
    expect((await call("POST", "/runs", { ...aimed(origin), runId })).statusCode, origin).toBe(200);
    await until("completed", runId);
  }
  // /api/v1 的來源檢查不變：沒有 Origin 的寫入照舊拒絕。
  expect((await app.inject({ method: "POST", url: "/api/v1/runs", headers: { ...AUTH, host: "127.0.0.1:4310" }, payload: {} })).statusCode).toBe(403);
});

test("兩個 token 不會出現在檔案、回應與日誌", async () => {
  await start({ decide: ({ turn }) => (turn === 1 ? LOOK : { name: "finish_task", input: { claim: "completed", explanation: `看到 ${TOKENS.UXT_BACKEND_TOKEN}` } }) });
  await call("POST", "/runs", request());
  await until("completed");
  const root = join(dir, "data"), stored = (await Promise.all((await readdir(root, { recursive: true, withFileTypes: true })).filter((f) => f.isFile() && !f.name.endsWith(".lock")).map((f) => readFile(join(f.parentPath, f.name), "utf8").catch(() => "")))).join("\n");
  expect(stored).toContain("run_one");
  for (const text of [stored, logs, JSON.stringify(await result()), JSON.stringify(await view())]) for (const token of Object.values(TOKENS)) expect(text).not.toContain(token);
});

test("沒有內容但帶 JSON 標頭的停止與續跑照常處理；需要內容的端點仍拒絕", async () => {
  await start({ decide: () => ({ error: "budget_exceeded", status: 402 }) });
  await call("POST", "/runs", request());
  await until("paused");
  const empty = { "content-type": "application/json" };
  expect((await call("POST", "/runs/run_one/resume", undefined, empty)).json()).toMatchObject({ status: "running" });
  await until("paused");
  expect((await call("POST", "/runs/run_one/stop", undefined, empty)).json()).toMatchObject({ status: "stopped" });
  for (const path of ["/runs", "/observe"]) refused(await call("POST", path, undefined, empty), 422, "validation_failed");
  const broken = await app.inject({ method: "POST", url: "/internal/runs", headers: { ...AUTH, ...empty, host: "127.0.0.1:4310" }, payload: "{" });
  refused(broken, 422, "validation_failed");
});

test.each([["有", true], ["沒有", false]])("%s網頁檔時，不存在的 /internal 路徑與 403 都用內部錯誤格式", async (_, built) => {
  const web = join(dir, "web");
  await mkdir(web);
  if (built) await writeFile(join(web, "index.html"), "<!doctype html>");
  await start({ decide: happy }, {}, web);
  refused(await call("GET", "/nothing"), 404, "not_found");
  refused(await call("POST", "/nothing", {}), 403, "unauthorized"); // 沒有比對到路由的寫入，先被來源檢查擋下
  refused(await call("GET", "/nothing", undefined, { origin: "http://127.0.0.1:4310" }), 403, "unauthorized");
});

test.each([
  ["events.jsonl", "事件", 409], ["actions.jsonl", "操作", 200], ["attempts.json", "任務", 200],
] as const)("執行中關閉、%s 又壞掉：重新啟動後不會停在執行中，也不擋下一輪", async (name, _, stopStatus) => {
  await start({ decide: ({ turn }) => (turn === 1 ? LOOK : turn === 2 ? CLICK : "hang") });
  await call("POST", "/runs", request(1, 2));
  await expect.poll(() => backend.seen.some((s) => "turn" in s.body && s.body.turn === 3), { timeout: 10_000 }).toBe(true);
  await app.close();
  const file = join(dir, "data", "runs", "run_one", name);
  await (name === "attempts.json" ? writeFile(file, "{") : appendFile(file, "{壞掉\n{}\n"));
  await start({ decide: happy });
  const ended = { status: "failed", stopReason: "app_interrupted", error: { code: "app_interrupted" }, pause: null };
  const stopped = await call("POST", "/runs/run_one/stop");
  expect(stopped.statusCode).toBe(stopStatus);
  if (stopStatus === 200) expect(stopped.json()).toMatchObject(ended);
  const after = await view();
  expect(after).toMatchObject(ended);
  expect(after.startedAt).not.toBeNull();
  expect(after.attempts.map((a) => a.scheduleStatus)).toEqual(name === "attempts.json" ? [] : ["interrupted", "not_run"]);
  expect(JSON.parse(await readFile(join(dir, "data", "runs", "run_one", "test-run.json"), "utf8"))).toMatchObject(ended);
  refused(await call("POST", "/runs/run_one/resume"), 409, "run_not_active");
  if (name === "events.jsonl") expect((await result()).actions.map((a) => a.status)).not.toContain("in_progress");
  expect((await call("GET", "/runs/run_one/events")).statusCode).toBe(name === "events.jsonl" ? 500 : 200); // 事件連線會結束，不會一直等
  expect((await call("POST", "/runs", request(1, 1, "run_two"))).statusCode).toBe(200);
  await until("completed", "run_two");
});

test("啟動時剛好讀不到、其實是暫停中的一輪：維持暫停，續跑時每位人設都會測，停止會真的停止", async () => {
  let paid = false;
  const script: Script = { decide: (body) => (paid || body.turn === 1 ? happy(body) : { error: "budget_exceeded", status: 402 }) };
  const file = (runId: string) => join(dir, "data", "runs", runId, "test-run.json");
  await start(script);
  for (const runId of ["run_one", "run_two"]) { await call("POST", "/runs", request(2, 1, runId)); await until("paused", runId); }
  await app.close();
  const kept = await Promise.all(["run_one", "run_two"].map((id) => readFile(file(id), "utf8")));
  for (const id of ["run_one", "run_two"]) await writeFile(file(id), "{");
  await start();
  for (const [i, id] of ["run_one", "run_two"].entries()) await writeFile(file(id), kept[i]!);
  expect((await view()).attempts.map((a) => a.scheduleStatus)).toEqual(["interrupted", "pending"]);
  expect(await view()).toMatchObject({ status: "paused", stopReason: null });
  expect((await call("POST", "/runs/run_two/stop")).json()).toMatchObject({ status: "stopped", stopReason: "user_stopped" });
  expect(await view("run_two")).toMatchObject({ status: "stopped" });
  paid = true;
  expect((await call("POST", "/runs/run_one/resume")).statusCode).toBe(200);
  const done = await until("completed");
  expect(done.attempts.map((a) => [a.personaId, a.scheduleStatus])).toEqual([["per_01", "interrupted"], ["per_02", "finished"], ["per_01", "finished"]]);
});

test.each([["漏送", undefined], ["external", "external"], ["不認得的值", "internal"]])("target.network %s：建立與觀察都拒絕，不開瀏覽器", async (_, network) => {
  await start({ decide: happy });
  const target = { ...request().target, network };
  refused(await call("POST", "/runs", { ...request(), target }), 422, "validation_failed");
  refused(await call("POST", "/observe", { target, viewport: example.viewport }), 422, "validation_failed");
  refused(await call("GET", "/runs/run_one"), 404, "not_found");
  expect(opened).toEqual([]);
  expect((await call("POST", "/runs", request())).statusCode).toBe(200);
  await until("completed");
});

test("結果超過 40 MB：回 result_too_large，這一輪與單筆證據照常查得到", async () => {
  await start({ decide: happy });
  await call("POST", "/runs", request());
  await until("completed");
  const file = join(dir, "data", "runs", "run_one", "evidence.jsonl"), [line] = (await readFile(file, "utf8")).split("\n"), one = JSON.parse(line!) as { evidenceId: string; visibleText: string };
  // 中文一個字三個位元組；用字數量會少算，所以總字數刻意壓在 4000 萬以下。
  const copies = Array.from({ length: 1000 }, (_, i) => JSON.stringify({ ...one, evidenceId: `evd_big-${i}`, visibleText: "字".repeat(20_000) }));
  expect(copies.join("").length).toBeLessThan(40_000_000);
  await appendFile(file, `${copies.join("\n")}\n`);
  const response = await call("GET", "/runs/run_one/result");
  refused(response, 422, "result_too_large");
  expect(response.json()).toMatchObject({ error: { retryable: false } });
  expect((await view()).status).toBe("completed");
  expect((await call("GET", `/runs/run_one/evidence/${one.evidenceId}`)).statusCode).toBe(200);
}, 60_000);
