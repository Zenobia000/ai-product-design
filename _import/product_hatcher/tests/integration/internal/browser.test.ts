// /internal 用真的 Chromium 與示範站走一遍；AI 由假的 backend 回答。排程規則在 server/internal-runs.test.ts。
import { afterAll, expect, onTestFinished, test, vi } from "vitest";
import mobile from "../../../contracts/examples/valid/internal/create-run-mobile.request.json" with { type: "json" };
import desktop from "../../../contracts/examples/valid/internal/create-run.request.json" with { type: "json" };
import { startDemoSite, type DemoSiteOptions } from "../../../demo-site/server.ts";
import { buildApp } from "../../../src/server/app.ts";
import { loadConfig } from "../../../src/server/config.ts";
import { sha256 } from "../../../src/shared/derive.ts";
import type { CreateRunRequest, DecideRequest, ObserveResponse, RunResult, RunView } from "../../../src/shared/generated/internal.schema.d.ts";
import { fakeBackend, type Script } from "../../fixtures/fake-backend.ts";
import { AUTH } from "../../fixtures/tokens.ts";
import { noBrowsersLeft, serve } from "../browser/support.ts";
import { tempDir } from "../server/helpers.ts";

const LONG = 240_000, LOOK = { name: "wait_and_observe", input: { reason: "先看畫面" } }, DONE = { name: "finish_task", input: { claim: "completed", explanation: "看到了課程時間" } };
const EXPECTED = "星期三 19:00　瑜伽伸展";
afterAll(noBrowsersLeft, 120_000);

const click = (body: DecideRequest, label: string) => {
  const found = body.toolResult?.observation?.elements.find((e) => e.visibleLabel === label);
  if (!found) throw new Error(`畫面上沒有「${label}」`);
  return { name: "click", input: { elementId: found.elementId, x: null, y: null, clickCount: 1, reason: `畫面上有「${label}」` } };
};
const findCourse = (body: DecideRequest) => (body.turn === 1 ? LOOK : body.turn === 2 ? click(body, "課程表") : DONE);

async function world(decide: Script["decide"], { site: options, from = desktop, tasks = 1 }: { site?: DemoSiteOptions; from?: object; tasks?: number } = {}) {
  const site = await startDemoSite(options), backend = await fakeBackend({ decide }), dir = tempDir();
  onTestFinished(async () => { await site.close(); await backend.stop(); });
  const app = await buildApp({ config: loadConfig({ ...process.env, UXT_DATA_DIR: `${dir}/data`, UXT_SECRETS_DIR: `${dir}/keys`, UXT_BACKEND_URL: backend.url }) });
  onTestFinished(() => app.close());
  const base = structuredClone(from) as unknown as Omit<CreateRunRequest, "tasks"> & { tasks: Record<string, any>[] }, startUrl = `${site.origin}/sports/index.html`;
  const target = { network: "preview", startUrl, allowedOrigins: [site.origin], pathPrefix: "/sports/" }, task = base.tasks[0]!;
  const request = { ...base, runId: "run_real", target, tasks: Array.from({ length: tasks }, (_, i) => ({
    ...task, taskId: `tsk_0${i + 1}`, goal: "找出星期三晚上的課程", startConditions: { ...task.startConditions, startUrl }, allowedScope: { ...task.allowedScope, origins: [site.origin] },
    successCriteria: [{ criterionId: `crt_0${i + 1}-1`, description: `看到「${EXPECTED}」`, check: "visible_text", expected: EXPECTED }],
  })) };
  const call = async <T>(method: "GET" | "POST", path: string, payload?: object) => {
    const response = await app.inject({ method, url: `/internal${path}`, headers: { ...AUTH, host: "127.0.0.1:4310" }, ...(payload && { payload }) });
    expect(response.statusCode, response.body.slice(0, 500)).toBe(200);
    return response.json<T>();
  };
  const until = async (status: RunView["status"]) => { await vi.waitFor(async () => expect((await call<RunView>("GET", "/runs/run_real")).status).toBe(status), { timeout: LONG, interval: 100 }); return call<RunView>("GET", "/runs/run_real"); };
  return { site, backend, app, request, target, call, until, visits: () => site.requests.filter((r) => r.path.endsWith("sports/courses.html")).length };
}

test.each([["電腦", desktop], ["手機", mobile]])("%s尺寸：真的開網站、按連結、判定完成，截圖與視窗一致", { timeout: 300_000 }, async (_, from) => {
  const t = await world(findCourse, { from });
  await t.call("POST", "/runs", t.request);
  const done = await t.until("completed"), { width, height } = from.viewport;
  expect(done.attempts.map((a) => [a.outcome, a.outcomeReason])).toEqual([["completed", "success_criteria_met"]]);
  expect(t.visits()).toBe(1);
  expect(t.backend.problems).toEqual([]);
  const { evidence, actions } = await t.call<RunResult>("GET", "/runs/run_real/result");
  expect(evidence.length).toBeGreaterThanOrEqual(2);
  expect(evidence.every((e) => e.viewport.width === width && e.viewport.height === height)).toBe(true);
  expect(actions.some((a) => a.kind === "click" && a.status === "succeeded")).toBe(true);
  const png = (await t.app.inject({ url: `/internal/runs/run_real/evidence/${evidence.at(-1)!.evidenceId}/image`, headers: { ...AUTH, host: "127.0.0.1:4310" } })).rawPayload;
  expect(sha256(png)).toBe(evidence.at(-1)!.sha256);
  expect([png.readUInt32BE(16), png.readUInt32BE(20)]).toEqual([evidence.at(-1)!.image.width, evidence.at(-1)!.image.height]);
});

test("停止時網站正在回應：等操作結束並保存，之後不再碰網站與 backend", { timeout: 300_000 }, async () => {
  const t = await world(findCourse, { site: { faults: ["page-slow"] }, tasks: 2 });
  await t.call("POST", "/runs", t.request);
  await vi.waitFor(() => expect(t.visits()).toBe(1), { timeout: LONG, interval: 20 });
  await t.call("POST", "/runs/run_real/stop");
  const done = await t.until("stopped");
  expect(done.attempts.map((a) => a.scheduleStatus)).toEqual(["interrupted", "not_run"]);
  const clicks = (await t.call<RunResult>("GET", "/runs/run_real/result")).actions.filter((a) => a.kind === "click");
  expect(new Set(clicks.map((a) => a.actionId)).size).toBe(1);
  const before = [t.site.requests.length, t.backend.seen.length];
  await new Promise((go) => setTimeout(go, 500));
  expect([t.site.requests.length, t.backend.seen.length]).toEqual(before);
});

test("花費到上限時關閉瀏覽器，續跑用新的瀏覽器從頭做", { timeout: 300_000 }, async () => {
  let budget = true;
  const t = await world((body) => (budget && body.turn === 3 ? { error: "budget_exceeded", status: 402 } : findCourse(body)));
  await t.call("POST", "/runs", t.request);
  expect((await t.until("paused")).attempts[0]).toMatchObject({ scheduleStatus: "interrupted", scheduleReason: "budget_paused" });
  await noBrowsersLeft();
  budget = false;
  await t.call("POST", "/runs/run_real/resume");
  expect((await t.until("completed")).attempts.map((a) => [a.order, a.scheduleStatus, a.outcome])).toEqual([[1, "interrupted", null], [2, "finished", "completed"]]);
  expect(t.visits()).toBe(2);
});

/** 受測網頁連 8 個主機、各 5 個埠。每個主機列 3 個位置，所以 20 個位置會用完。 */
async function noisy(t: Awaited<ReturnType<typeof world>>) {
  const site = await serve((req, res) => {
    res.setHeader("content-type", "text/html; charset=utf-8");
    res.end(req.url!.endsWith("/courses.html") ? `<p>${EXPECTED}</p>` : `<a href="courses.html">課程表</a><script>for (let h = 0; h < 8; h++) for (let p = 9001; p < 9006; p++) fetch("http://x" + h + ".example:" + p + "/", { mode: "no-cors" }).catch(() => {});</script>`);
  });
  onTestFinished(() => site.close());
  const text = JSON.stringify(t.request).replaceAll(new URL(t.target.startUrl).origin, site.origin);
  return JSON.parse(text) as typeof t.request;
}
const listed = (run: RunView) => run.attempts.map((a) => [a.scheduleStatus, a.blockedConnections?.length, a.blockedConnectionsTruncated]);

test("被擋清單不完整的標記：跑完、一般網站、中途停止", { timeout: 300_000 }, async () => {
  const quiet = await world(findCourse);
  await quiet.call("POST", "/runs", quiet.request);
  expect(listed(await quiet.until("completed"))).toEqual([["finished", 0, false]]);
  const full = await world(findCourse);
  await full.call("POST", "/runs", await noisy(full));
  expect(listed(await full.until("completed"))).toEqual([["finished", 20, true]]);
  const { attempts } = await full.call<RunResult>("GET", "/runs/run_real/result");
  expect(attempts[0]!.blockedConnectionsTruncated).toBe(true);
  const stopped = await world((body) => (body.turn === 2 ? "hang" : findCourse(body)));
  await stopped.call("POST", "/runs", await noisy(stopped));
  await vi.waitFor(() => expect(stopped.backend.seen.length).toBeGreaterThanOrEqual(2), { timeout: LONG, interval: 50 });
  await stopped.call("POST", "/runs/run_real/stop");
  expect(listed(await stopped.until("stopped"))).toEqual([["interrupted", 20, true]]);
});

test("被擋清單不完整的標記：暫停後仍在，續跑的那一次重新計算", { timeout: 300_000 }, async () => {
  let budget = true;
  const t = await world((body) => (budget && body.turn === 2 ? { error: "budget_exceeded", status: 402 } : findCourse(body)));
  await t.call("POST", "/runs", await noisy(t));
  expect(listed(await t.until("paused"))).toEqual([["interrupted", 20, true]]);
  budget = false;
  await t.call("POST", "/runs/run_real/resume");
  expect(listed(await t.until("completed"))).toEqual([["interrupted", 20, true], ["finished", 20, true]]);
});

test("observe：開一次起始頁，回標題、文字與截圖；打不開是 site_unreachable", { timeout: 300_000 }, async () => {
  const t = await world(findCourse), { target } = t;
  const seen = await t.call<ObserveResponse>("POST", "/observe", { target, viewport: desktop.viewport });
  expect(seen.access.status).toBe("reachable");
  expect(seen.pageTitle).toBeTruthy();
  expect(seen.observation.visibleText).toContain("動一動，心情也會好");
  expect(sha256(Buffer.from(seen.screenshot.data, "base64"))).toBe(seen.screenshot.sha256);
  expect(t.backend.seen).toEqual([]);
  await t.site.close();
  const gone = await t.app.inject({ method: "POST", url: "/internal/observe", headers: { ...AUTH, host: "127.0.0.1:4310" }, payload: { target, viewport: desktop.viewport } });
  expect([gone.statusCode, gone.json().error.code]).toEqual([502, "site_unreachable"]);
});
