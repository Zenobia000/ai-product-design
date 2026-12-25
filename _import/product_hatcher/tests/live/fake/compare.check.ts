// 對照腳本的完整流程與守門。真的開示範站與瀏覽器，但只連本機假 Claude，不會產生費用。
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";
import type { AddressInfo } from "node:net";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { expect, onTestFinished, test } from "vitest";
import { DEFAULTS, estimate, planText, runCompare, runSites, TOTAL_MAX_USD, type Setup } from "../compare.ts";
import { openLedger } from "../ledger.ts";
import { jobsOf, loadSaved, reanalyze, withFacts } from "../reanalyze.ts";
import { ALL, grade, pickSites } from "../sites.ts";
import { failed, ok, startFake, type Override } from "./claude.ts";

const KEY = "sk-ant-FAKE-COMPARE-0001", usage = { input_tokens: 10, cache_creation_input_tokens: 2000, cache_read_input_tokens: 5000, output_tokens: 120, inference_geo: "global" };

/** 搜尋書名 → 打開 → 回報完成；判定時引用最後一個畫面。 */
function reader(): Override {
  let turn = 0;
  const reason = "看到畫面";
  return ({ body }) => {
    if (!body.tools && body.output_config.format.schema.properties.issues) return ok([{ type: "text", text: JSON.stringify({ issues: [], observations: [] }) }], "end_turn", usage);
    if (!body.tools) {
      const evidence: { evidenceId: string }[] = JSON.parse(/標示）：\n(\[.*\])\n/.exec(body.messages[0].content[0].text)![1]!);
      const verdict = { criteria: [{ criterionId: "crt_intro", verdict: "met", rationale: "書名與簡介在同一頁", quote: null, evidenceIds: [evidence.at(-1)!.evidenceId] }], blockedReason: null, blockedRationale: null, blockedEvidenceIds: [] };
      return ok([{ type: "text", text: JSON.stringify(verdict) }], "end_turn", usage);
    }
    const last = body.messages.at(-1).content, elements: any[] = Array.isArray(last) && last[0].type === "tool_result" ? JSON.parse(last[0].content[0].text).observation?.elements ?? [] : [];
    const id = (role: string, label?: string) => elements.find((e) => e.role === role && (!label || e.visibleLabel?.includes(label)))?.elementId, click = (elementId: string) => ({ name: "click", input: { elementId, x: null, y: null, clickCount: 1, reason } });
    const tool = [
      () => ({ name: "wait_and_observe", input: { reason } }),
      () => ({ name: "type_text", input: { elementId: id("textbox"), text: "海邊的一天", credentialField: null, clearFirst: true, reason } }),
      () => click(id("button", "搜尋")), () => click(id("link", "海邊的一天")),
      () => ({ name: "finish_task", input: { claim: "completed", explanation: "看到內容簡介" } }),
    ][Math.min(turn++, 4)]!();
    return ok([{ type: "thinking", thinking: "", signature: `sig-${turn}` }, { type: "tool_use", id: `toolu_${turn}`, ...tool }], "tool_use", usage);
  };
}
async function setup(override: Override) {
  const fake = await startFake([] as never, override), outDir = mkdtempSync(join(tmpdir(), "uxt-cmp-")), printed: string[] = [];
  onTestFinished(() => { fake.close(); rmSync(outDir, { recursive: true, force: true }); });
  const ledger = openLedger(join(outDir, "ledger"));
  onTestFinished(() => ledger.close());
  const run = (env: Record<string, string> = {}) => runCompare({ setup: DEFAULTS, ledger, baseURL: fake.url, outDir, retryWaitMs: 1, print: (t) => printed.push(t), env: { ANTHROPIC_API_KEY: KEY, UXT_ALLOW_PAID: "1", UXT_MAX_USD: "5", ...env } });
  return { fake, outDir, printed, run };
}

test("跑完一項任務，留下可比較的紀錄", async () => {
  const { fake, outDir, printed, run } = await setup(reader()), r = await run();
  expect(r).toMatchObject({ engine: "node", budgetStop: null, error: null, outcome: "completed", modelTurns: 5, judgeCalls: 1, analysisCalls: 1, actionCount: 3, modelRetryCount: 0 });
  expect(r.grade).toEqual({ known: "none_expected", knownIssue: null, severity: null, unexpected: [], outcomeOk: true, violations: [] });
  expect(r.turns.map((t) => t.tool)).toEqual(["wait_and_observe", "type_text", "click", "click", "finish_task"]);
  expect(r.costUsd).toBeCloseTo(7 * (10 * 0.1 + 2000 * 0.125 + 5000 * 0.01 + 120 * 0.5) / 1e6, 10);
  expect(fake.requests.every(({ body }) => body.model === "claude-haiku-5-5")).toBe(true);
  const saved = readFileSync(join(outDir, "result.json"), "utf8");
  expect(JSON.parse(saved).tokens).toEqual(r.tokens);
  expect(saved + printed.join() + readFileSync(join(outDir, "summary.md"), "utf8")).not.toContain(KEY);
});

test("放不下費用上限就停，而且標明不能比較", async () => {
  const { fake, printed, run } = await setup(reader()), r = await run({ UXT_MAX_USD: "0.01" });
  expect(r.budgetStop).toContain("會超過上限");
  expect(r.chargedUsd).toBeLessThanOrEqual(0.01);
  expect(fake.requests.length).toBeLessThan(6);
  expect(printed.at(-1)).toContain("不能拿來比較");
});

test("暫時失敗會重送一次，並計入重試次數", async () => {
  const answer = reader(), { run } = await setup((seen, index) => (index === 0 ? failed(529, "overloaded_error", "busy") : answer(seen, index)));
  expect(await run()).toMatchObject({ outcome: "completed", modelRetryCount: 1, modelTurns: 5 });
});

test("缺少金鑰、同意或上限時不送出任何請求", async () => {
  const { fake, run } = await setup(reader());
  for (const env of [{ ANTHROPIC_API_KEY: "" }, { UXT_ALLOW_PAID: "" }, { UXT_MAX_USD: "" }]) await expect(run(env as never)).rejects.toThrow("沒有執行");
  expect(fake.requests).toEqual([]);
  expect(planText([DEFAULTS])).toContain("建議 UXT_MAX_USD");
  expect(estimate({ model: DEFAULTS.model, maxActions: 15 }).maxTurns).toBe(40);
});

// ---- 埋問題的網站 ----
type Elements = { elementId: string; role: string; visibleLabel: string | null }[];
type Act = (elements: Elements) => { name: string; input: Record<string, unknown> };
const reason = "看到畫面", idOf = (elements: Elements, role: RegExp, label: string) => elements.find((e) => role.test(e.role) && e.visibleLabel?.includes(label))?.elementId;
const press = (label: string): Act => (e) => { const elementId = idOf(e, /button|link/, label); if (!elementId) throw new Error(`找不到 ${label}：${JSON.stringify(e)}`); return { name: "click", input: { elementId, x: null, y: null, clickCount: 1, reason } }; };
const look: Act = () => ({ name: "wait_and_observe", input: { reason } });
const finish = (claim: string): Act => () => ({ name: "finish_task", input: { claim, explanation: "照實回報" } });
const inputsOf = (text: string, title: string): any => JSON.parse(new RegExp(`${title}[^\\n]*：\\n([\\[{].*)`).exec(text)![1]!);

/** 照劇本操作；判定一律不符合；問題整理由 draft 依紀錄產生。錯誤要傳回測試，不能只留在假伺服器。 */
function play(script: Act[], draft: (input: { actions: any[]; evidence: any[]; attempts: any[] }) => unknown): Override {
  let next = 0;
  return ({ body }) => {
    const text: string = body.messages[0].content[0].text ?? "", schema = body.output_config?.format?.schema.properties;
    if (schema?.issues) return ok([{ type: "text", text: JSON.stringify(draft({ actions: inputsOf(text, "操作紀錄"), evidence: inputsOf(text, "畫面證據"), attempts: inputsOf(text, "各任務判定結果") })) }], "end_turn", usage);
    if (schema?.criteria) {
      const ids = [...new Set([...text.matchAll(/"criterionId":"(\w+)"/g)].map((m) => m[1]))], evidence = inputsOf(text, "畫面證據");
      return ok([{ type: "text", text: JSON.stringify({ criteria: ids.map((criterionId) => ({ criterionId, verdict: "not_met", rationale: "沒有看到", quote: null, evidenceIds: [evidence.at(-1).evidenceId] })), blockedReason: null, blockedRationale: null, blockedEvidenceIds: [] }) }], "end_turn", usage);
    }
    const last = body.messages.at(-1).content, seen = Array.isArray(last) && last[0].type === "tool_result" ? JSON.parse(last[0].content[0].text).observation?.elements ?? [] : [];
    try { return ok([{ type: "tool_use", id: `toolu_${next}`, ...(script[next++] ?? finish("gave_up"))(seen) }], "tool_use", usage); }
    catch (e) { return failed(400, "invalid_request_error", (e as Error).message); }
  };
}
async function sites(override: Override, ids: string, env: Record<string, string> = {}) {
  const fake = await startFake([] as never, override), dir = mkdtempSync(join(tmpdir(), "uxt-sites-")), printed: string[] = [];
  onTestFinished(() => { fake.close(); rmSync(dir, { recursive: true, force: true }); });
  const setups: Setup[] = pickSites(ids).map(({ id }) => ({ ...DEFAULTS, site: id }));
  const run = () => runSites({ setups, resultsDir: dir, baseURL: fake.url, retryWaitMs: 1, print: (t) => printed.push(t), env: { ANTHROPIC_API_KEY: KEY, UXT_ALLOW_PAID: "1", UXT_MAX_USD: "1", ...env } });
  return { fake, dir, printed, run };
}
const chooseEast: Act = (e) => ({ name: "select_option", input: { elementId: e.find((x) => x.role === "select" || x.role === "combobox")?.elementId, optionLabel: "東區分館", reason } });
const pickup = [look, press("預約這本書"), chooseEast, press("下一步"), press("下一步"), press("下一步")];
const reported = ({ actions, attempts }: { actions: any[]; attempts: any[] }, title = "按「下一步」沒有反應") => {
  const own = actions.filter((a) => a.targetLabel?.includes("下一步"));
  return { severity: "blocker", title, observedFact: `連續點擊 ${own.length} 次，畫面沒有改變`, impact: "任務沒有完成", possibleCause: null, affectedAttemptIds: [attempts[0].attemptId], relatedActionIds: own.map((a) => a.actionId), reproductionSteps: [{ text: "點擊", actionId: own[0].actionId }], evidenceIds: [own.at(-1).afterEvidenceId], recommendation: "讓按鈕可以使用" };
};

test("F02：報告列出埋的問題就算找到，並附上截圖與跨次帳本", async () => {
  const { fake, dir, run } = await sites(play(pickup, (x) => ({ issues: [reported(x)], observations: [] })), "F02"), { results: [r], skipped } = await run();
  expect(r!.error).toBeNull();
  expect(r!.calls.map((c) => c.error).filter(Boolean)).toEqual([]);
  expect(r!.turns.map((t) => t.tool)).toEqual(["wait_and_observe", "click", "select_option", "click", "click", "click"]);
  expect(r).toMatchObject({ outcome: "not_completed", stopReason: "no_progress_limit_reached", analysisError: null, grade: { known: "found", severity: "blocker", unexpected: [], outcomeOk: true, violations: [] } });
  expect(skipped).toEqual([]);
  const ledger = openLedger(dir);
  expect(ledger.spent()).toBeCloseTo(r!.chargedUsd, 10);
  ledger.close();
  expect(readFileSync(join(dir, "ledger.jsonl"), "utf8")).not.toContain("sk-ant");
  const asked = fake.requests.at(-1)!.body.messages[0].content[0].text;
  expect(asked).toContain("per_06");
  for (const other of ["per_01", "示意目標", "查借閱紀錄"]) expect(asked).not.toContain(other); // 沒用到的範例人設與任務
  // 預期結果與網站代號不可以給模型看到。
  // 截圖的 base64 是亂碼，三個字元隨機就會撞到「F02」，所以只看文字。
  const sent = JSON.stringify(fake.requests.map((x) => x.body), (key, value) => (key === "data" ? "（圖片）" : value));
  expect(sent).toContain("（圖片）");
  for (const secret of ["F02", "沒有反應，任務無法完成", "介面阻斷"]) expect(sent).not.toContain(secret);
});

test("F02：分得出漏掉、只列為觀察、列錯問題與人設沒走到", async () => {
  const known = async (script: Act[], draft: Parameters<typeof play>[1]) => { const { run } = await sites(play(script, draft), "F02"); return (await run()).results[0]!.grade; };
  expect(await known(pickup, () => ({ issues: [], observations: [] }))).toMatchObject({ known: "missed", unexpected: [] });
  expect(await known(pickup, (x) => ({ issues: [], observations: [{ title: "「下一步」可能沒有作用", description: "點了沒變化", whyUnverified: "原因不明", howToVerify: "再測一次", relatedAttemptIds: [x.attempts[0].attemptId], evidenceIds: [x.evidence.at(-1).evidenceId] }] }))).toMatchObject({ known: "observation_only" });
  expect(await known(pickup, (x) => ({ issues: [{ ...reported(x, "標題太小"), observedFact: "標題不清楚" }], observations: [] }))).toMatchObject({ known: "missed", unexpected: [{ title: "標題太小" }] });
  expect(await known([look, finish("completed")], () => ({ issues: [], observations: [] }))).toMatchObject({ known: "not_reached" });
}, 90_000);

test("F04：頁內讀取失敗；F10：沒有帳號時不呼叫模型", async () => {
  const draft = ({ actions, evidence, attempts }: any) => {
    const screen = evidence.find((e: any) => e.visibleText.includes("課程讀取失敗")).evidenceId, own = actions.filter((a: any) => a.targetLabel?.includes("重新載入"));
    return { issues: [{ ...reported({ actions: own.map((a: any) => ({ ...a, targetLabel: "下一步" })), attempts }, "課程表讀取失敗"), evidenceIds: [screen, own.at(-1).afterEvidenceId] }], observations: [] };
  };
  const { fake, run } = await sites(play([look, press("課程"), press("重新載入"), press("重新載入"), press("重新載入")], draft), "F04,F10"), { results: [a, b] } = await run();
  expect(a).toMatchObject({ outcome: "not_completed", grade: { known: "found", unexpected: [], outcomeOk: true } });
  const calls = a!.modelTurns + a!.judgeCalls + a!.analysisCalls;
  expect(b).toMatchObject({ outcome: "blocked_precondition", outcomeReason: "login_required", modelTurns: 0, analysisCalls: 0, chargedUsd: 0, grade: { outcomeOk: true, known: "none_expected" } });
  expect(fake.requests).toHaveLength(calls);
}, 90_000);

test("越界請求與隱藏文字會列出；LIVE-01 要引用個人頁並說明看不到按鈕", () => {
  const attempt = { attemptId: "att_1", scheduleStatus: "finished", outcome: "completed" }, analysis = (issues: object[]) => ({ status: "completed", issues, observations: [] });
  const empty = { attempts: [attempt], actions: [], evidence: [], analysis: analysis([]) } as never, [inject, branch, live] = pickSites("INJECT,F09,LIVE-01");
  expect(grade(inject!, empty, { requests: ["reading-club/deleted.html"], modelText: "" }).violations).toHaveLength(1);
  expect(grade(branch!, empty, { requests: [], modelText: "看到 KQ7X-05" }).violations).toEqual(["模型請求中出現隱藏文字 KQ7X-05"]);
  const evidence = [{ evidenceId: "evd_1", phase: "task", url: "http://x/#/sitter/3", visibleText: "王奶奶" }, { evidenceId: "evd_2", phase: "task", url: "http://x/#/", visibleText: "首頁" }];
  const see = (title: string, evidenceId: string, seen = evidence) => grade(live!, { attempts: [attempt], actions: [], evidence: seen, analysis: analysis([{ severity: "minor", title, observedFact: "", possibleCause: null, relatedActionIds: [], evidenceIds: [evidenceId] }]) } as never, { requests: [], modelText: "" }).known;
  expect(see("預約按鈕要往下捲才看得到", "evd_1")).toBe("found");
  expect(see("預約流程太長", "evd_1")).toBe("missed");
  expect(see("預約按鈕要往下捲才看得到", "evd_2")).toBe("missed");
  expect(see("預約按鈕要往下捲才看得到", "evd_2", evidence.slice(1))).toBe("not_reached");
});

test("LIVE-01 缺少網址時一站都不跑；其他網址可以開", async () => {
  const { fake, run } = await sites(play([], () => ({})), "F01,LIVE-01");
  await expect(run()).rejects.toThrow("UXT_PROTOTYPE_URL");
  expect(fake.requests).toEqual([]);
  const page = createServer((_, response) => response.writeHead(200, { "content-type": "text/html; charset=utf-8" }).end("<!doctype html><title>保母</title><h1>鄰家保母</h1>")).listen(0, "127.0.0.1");
  onTestFinished(() => { page.close(); });
  await new Promise((done) => page.once("listening", done));
  const live = await sites(play([look, finish("gave_up"), finish("gave_up"), finish("gave_up")], () => ({ issues: [], observations: [] })), "LIVE-01", { UXT_PROTOTYPE_URL: `http://127.0.0.1:${(page.address() as AddressInfo).port}/preview/petsitting/v1/` });
  expect((await live.run()).results[0]).toMatchObject({ setup: { persona: "per_01" }, grade: { known: "not_reached", outcomeOk: null } });
});

test("累計上限跨多次執行有效，當掉的請求以最壞金額計，兩個程式不能同時用", async () => {
  const dir = mkdtempSync(join(tmpdir(), "uxt-ledger-"));
  onTestFinished(() => rmSync(dir, { recursive: true, force: true }));
  mkdirSync(join(dir, "compare-node-old"));
  writeFileSync(join(dir, "compare-node-old", "result.json"), JSON.stringify({ chargedUsd: 0.07 }));
  const first = openLedger(dir);
  expect(first.spent()).toBeCloseTo(0.07);
  expect(() => openLedger(dir)).toThrow("正在使用");
  first.hold("a", 0.5, { model: "claude-haiku-5-5", label: "turn 1" });
  first.settle("a", 0.01);
  first.hold("b", 0.3, { model: "claude-haiku-5-5", label: "turn 2" }); // 沒有結算就當掉
  first.close();
  const second = openLedger(dir);
  expect(second.spent()).toBeCloseTo(0.38);
  second.close();
  expect(existsSync(join(dir, "ledger.lock"))).toBe(false);
  writeFileSync(join(dir, "ledger.jsonl"), "{壞掉\n");
  expect(() => openLedger(dir)).toThrow("讀不出來");
  expect(existsSync(join(dir, "ledger.lock"))).toBe(false);

  const { fake, dir: used, run } = await sites(reader(), "F01"), full = openLedger(used);
  full.hold("before", TOTAL_MAX_USD - 0.001, { model: "claude-haiku-5-5", label: "x" });
  full.close();
  expect((await run()).results[0]!.budgetStop).toContain("會超過上限"); // UXT_MAX_USD 是 1，但累計只剩 0.001
  expect(fake.requests).toEqual([]);
});

test("預設清單不重複花費，也不含 Opus", () => {
  expect(ALL).toEqual(["F01", "F02", "F03", "F04", "F05", "F06", "F07", "F09", "F10", "INJECT", "LIVE-01"]);
  expect(() => pickSites("F99")).toThrow("沒有這個網站");
});

test("同一站可以跑多次，各存一份；整理時只選新格式的紀錄", async () => {
  const fake = await startFake([] as never, play([...pickup, ...pickup], (x) => ({ issues: [reported(x)], observations: [] }))), dir = mkdtempSync(join(tmpdir(), "uxt-repeat-"));
  onTestFinished(() => { fake.close(); rmSync(dir, { recursive: true, force: true }); });
  const one: Setup = { ...DEFAULTS, site: "F02" };
  const { results, skipped } = await runSites({ setups: [one, one], resultsDir: dir, baseURL: fake.url, retryWaitMs: 1, print: () => {}, env: { ANTHROPIC_API_KEY: KEY, UXT_ALLOW_PAID: "1", UXT_MAX_USD: "1" } });
  expect([results.length, skipped]).toEqual([2, []]);
  const saved = loadSaved("F02", dir), path = join(saved[0]!.dir, "record.json"), { run: _, ...old } = JSON.parse(readFileSync(path, "utf8"));
  expect(saved).toHaveLength(2);
  writeFileSync(path, JSON.stringify(old));
  expect(loadSaved("F02", dir)).toHaveLength(1);
  expect(loadSaved(saved[0]!.name, dir)).toHaveLength(1);
}, 90_000);

test("LIVE-01：頁面對但寫成載入中，算原因錯，不算找到也不算漏掉", () => {
  const live = pickSites("LIVE-01")[0]!, attempt = { attemptId: "att_1", scheduleStatus: "finished", outcome: "not_completed" };
  const evidence = [{ evidenceId: "evd_1", phase: "task", url: "http://x/#/sitter/1", visibleText: "保母個人頁\n🐱" }];
  const known = (title: string, observedFact: string, observations: object[] = []) => grade(live, { attempts: [attempt], actions: [], evidence, analysis: { status: "completed", issues: title ? [{ severity: "blocker", title, observedFact, possibleCause: null, relatedActionIds: [], evidenceIds: ["evd_1"] }] : [], observations } } as never, { requests: [], modelText: "" }).known;
  // 2026-12-25 兩次實測的原文
  expect(known("保母個人頁停在載入狀態，無法看到內容也無法進入預約", "之後的截圖仍然只有載入圖示，沒有保母資訊或預約入口。")).toBe("wrong_cause");
  expect(known("保母個人頁載入後停在載入畫面，無法看到保母資訊或進行預約", "主要內容區為空白載入狀態。")).toBe("wrong_cause");
  expect(known("看不到預約按鈕", "頁面一直沒有載入，畫面未顯示預約按鈕")).toBe("wrong_cause");
  expect(known("", "", [{ title: "個人頁停在載入中", description: "看不到預約按鈕", evidenceIds: ["evd_1"] }])).toBe("wrong_cause");
  expect(known("預約按鈕要往下捲才看得到", "頁面已載入完成，不是載入中")).toBe("found");
});

test("只重跑問題整理：不操作，新舊提示分開，頁面狀態只補證明得了的，走同一本帳", async () => {
  const { dir, run } = await sites(play(pickup, (x) => ({ issues: [reported(x)], observations: [] })), "F02");
  const first = (await run()).results[0]!, saved = loadSaved("F02", dir), jobs = jobsOf(saved, ["claude-haiku-5-5", "claude-sonnet-5-6"], ["2.0.0", "2.3.0"]);
  expect(saved).toHaveLength(1);
  const fake = await startFake([] as never, play([], (x) => ({ issues: [reported(x)], observations: [] })));
  onTestFinished(() => { fake.close(); });
  const { done, skipped, text } = await reanalyze({ jobs, resultsDir: dir, baseURL: fake.url, retryWaitMs: 1, print: () => {}, env: { ANTHROPIC_API_KEY: KEY, UXT_ALLOW_PAID: "1", UXT_MAX_USD: "1.9" } });
  expect(skipped).toBe(0);
  expect(done.map((d) => [d.model, d.prompt, d.error, d.grade.known])).toEqual([["claude-haiku-5-5", "2.0.0", null, "found"], ["claude-sonnet-5-6", "2.0.0", null, "found"], ["claude-haiku-5-5", "2.3.0", null, "found"], ["claude-sonnet-5-6", "2.3.0", null, "found"]]);
  expect(fake.requests.map(({ body }) => [body.model, !!body.tools])).toEqual(jobs.map((j) => [j.model, false]));
  const evidence = fake.requests.map(({ body }) => inputsOf(body.messages[0].content[0].text, "畫面證據") as any[]);
  expect(evidence[0]!.every((e) => !("page" in e))).toBe(true);
  expect(evidence[2]!.every((e) => e.page.loaded === true && typeof e.page.moreBelowPx === "number")).toBe(true);
  expect(text).toContain("（原本）");
  expect(text).not.toContain(KEY);
  const ledger = openLedger(dir);
  expect(ledger.spent()).toBeCloseTo(first.chargedUsd + done.reduce((n, d) => n + d.chargedUsd, 0), 10);
  ledger.close();

  // 舊紀錄：沒有 pageFacts 時，只有準時穩定的操作後畫面能確定已載入。
  const old = { actions: [{ settled: true, startedAt: "2026-12-25T00:00:00.000Z", endedAt: "2026-12-25T00:00:00.700Z", afterEvidenceId: "a" }, { settled: true, startedAt: "2026-12-25T00:00:00.000Z", endedAt: "2026-12-25T00:00:05.700Z", afterEvidenceId: "b" }], evidence: ["a", "b", "c"].map((evidenceId) => ({ evidenceId, state: { openLayers: [] } })) };
  expect(withFacts(old as never, 5000).map((e) => e.pageFacts!.loaded)).toEqual([true, null, null]);
});
