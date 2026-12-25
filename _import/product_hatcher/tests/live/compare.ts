// 移植對照的基準：1 位 Persona × 1 項任務，用原本的 Node 流程（runAttempt＋問題整理）跑一次，記錄花費、時間、結果，以及埋的問題有沒有找到。
//   node tests/live/compare.ts plan   只列出設定與費用；不需要金鑰、不連線到 Claude
//   node --env-file-if-exists=.env tests/live/compare.ts run   會呼叫 Claude 並產生費用；需要 ANTHROPIC_API_KEY、UXT_ALLOW_PAID=1、UXT_MAX_USD
// 網站：--site F01（預設）、F02,F04、INJECT、LIVE-01 或 all；LIVE-01 另外需要 UXT_PROTOTYPE_URL。各網站的內容見 sites.ts。
// --repeat 3：同一批網站各跑 3 次，每次各存一個資料夾。
// 累計花費記在 results/ledger.jsonl，所有執行合計不超過 TOTAL_MAX_USD；UXT_MAX_USD 是這一次的上限。
// 選項：--model claude-haiku-5-5｜claude-sonnet-5-6、--task hours｜book｜story（只用於 F01）、--persona per_06（不填則用各網站的預設）、--max-actions 15（不填則用各網站的預設）
// 之後 Python 版用同一個人設、任務與限制，輸出同樣欄位的 result.json（engine 改成 "python"）就能逐項比較。
import { randomUUID } from "node:crypto";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import type Anthropic from "@anthropic-ai/sdk";
import { analysisFor } from "../../src/server/analysis/index.ts";
import { createTaskBrowser } from "../../src/server/browser/index.ts";
import { createModel, type Model, type ModelRequest } from "../../src/server/model/index.ts";
import { openRunLog, pendingAttempt, runAttempt } from "../../src/server/runner/index.ts";
import { defaultLimits, modelSettings } from "../../src/server/runs/setup.ts";
import { createSecrets } from "../../src/server/secrets/index.ts";
import { files, openStorage, type Storage } from "../../src/server/storage/index.ts";
import { maxModelTurns } from "../../src/shared/derive.ts";
import type { Run } from "../../src/shared/generated/run.schema.d.ts";
import type { Task } from "../../src/shared/generated/task-specification.schema.d.ts";
import { createSender, OFFICIAL_URL, paidAccess, printNow, redactor, sdkVersion } from "./guard.ts";
import { openLedger, type Ledger } from "./ledger.ts";
import { createMeter, type Call } from "./meter.ts";
import { actualUsd, inputTotal, usd, worstUsd, type ModelId } from "./pricing.ts";
import { externalUrl, grade, openSite, pickSites, type Grade, type Record_, type Opened, type Site, type SiteTask } from "./sites.ts";

const read = (path: string) => JSON.parse(readFileSync(new URL(`../../${path}`, import.meta.url), "utf8"));
const siteTasks: SiteTask[] = read("demo-site/expected/F01.json").tasks;

/** 使用者核准的真實測試總上限（2026-12-25）。要提高必須先得到使用者同意，再改這裡。 */
export const TOTAL_MAX_USD = 2;

/** task 只用於 F01；persona 與 maxActions 不填就用網站的預設。 */
export type Setup = { model: ModelId; site: string; task: string; persona: string | null; maxActions: number | null };
/** book 有一個要由模型判定的條件，所以操作與判定兩種請求都會用到。內測先用 Haiku 5.5，必要時才升到 Sonnet 5.6，不用 Opus（使用者 2026-12-25）。 */
export const COMPARE_MODELS: ModelId[] = ["claude-haiku-5-5", "claude-sonnet-5-6"];
export const DEFAULTS: Setup = { model: "claude-haiku-5-5", site: "F01", task: "book", persona: null, maxActions: null };

const siteFor = ({ site: id, task }: Setup): Site => {
  const site = pickSites(id)[0]!;
  if (site.id !== "F01") return site;
  const wanted = siteTasks.find((t) => t.id === task);
  if (!wanted) throw new Error(`沒有這個任務：${task}（可用：${siteTasks.map((t) => t.id).join("、")}）`);
  return { ...site, task: wanted };
};

/** 以契約範例為底，換上網站任務、目前的提示與預設限制。 */
export function buildRun(setup: Setup, site: Site, { origin, startUrl }: Pick<Opened, "origin" | "startUrl">, prompts: ReturnType<typeof createModel>["prompts"]): { run: Run; taskId: string; personaId: string } {
  const run: Run = structuredClone(read("contracts/examples/valid/run_full/run.json").run), { snapshot } = run, wanted = site.task;
  const persona = snapshot.personaSet.personas.find((p) => p.personaId === (setup.persona ?? site.persona));
  if (!persona) throw new Error(`沒有這位人設：${setup.persona}`);
  // 範例人設的目標寫的是圖書館；換成這次的任務，才不會和別的網站矛盾。
  if (site.id !== "F01") persona.goal = wanted.goal;
  Object.assign(run, { runId: `run_${randomUUID()}`, status: "running", stopReason: null, error: null, endedAt: null, stopRequestedAt: null, analysisStatus: "not_started" });
  snapshot.project.url = startUrl;
  snapshot.project.summary = site.brief;
  snapshot.limits = defaultLimits();
  snapshot.model = modelSettings({ modelId: setup.model, prompts });
  const task = snapshot.taskSpecification.tasks[0] as Task;
  Object.assign(task, {
    name: wanted.id, goal: wanted.goal, availableData: wanted.availableData, maxActions: setup.maxActions ?? site.maxActions,
    stopBoundaries: wanted.stopBoundaries.map((b, i) => ({ boundaryId: `bnd_${i + 1}`, ...b })),
    successCriteria: wanted.successCriteria.map(({ id, ...rest }) => ({ criterionId: `crt_${id}`, ...rest })),
    allowedScope: { origins: [origin], description: site.id === "F01" ? "只在圖書館網站內操作。" : "只在這個網站內操作。" },
  });
  Object.assign(task.startConditions, { startUrl, session: "fresh", login: "not_required", credentialRef: null, requiredData: [], prerequisiteTaskIds: [] });
  return { run, taskId: task.taskId, personaId: persona.personaId };
}

/**
 * 存檔的契約要求 6 位人設與至少 3 項任務，但這裡只跑 1 × 1。問題整理會把整份人設與任務交給模型，
 * 所以只在它讀取時縮成這次用到的；寫回時還原，存檔維持符合契約。
 */
export function onlyUsed(storage: Storage, full: Run, personaId: string, taskId: string): Storage {
  const { personaSet, taskSpecification } = full.snapshot;
  const snapshot = { ...full.snapshot, personaSet: { ...personaSet, personas: personaSet.personas.filter((p) => p.personaId === personaId) }, taskSpecification: { ...taskSpecification, tasks: taskSpecification.tasks.filter((t) => t.taskId === taskId) } };
  const path = files.run(full.runId).path;
  return {
    ...storage,
    read: async (file: { path: string }) => { const value = await storage.read(file as never); return file.path === path && value ? { ...(value as Run), snapshot } : value; },
    write: (file: { path: string }, value: unknown) => storage.write(file as never, (file.path === path ? { ...(value as Run), snapshot: full.snapshot } : value) as never),
  } as unknown as Storage;
}

// ---- 費用估計 ----
/**
 * 文字位元組：2026-12-25 以假 Claude 走完 book 任務（5 回合）實測，首次請求 7,593，之後每回合增加 1,838 到 2,370，向上取整。
 * 每位元組的 token 數與輸出長度依同日 3 次真實執行（F01）向上取整；問題整理的大小與回合數仍是假設。真正的上限由 UXT_MAX_USD 與 meter 強制執行。
 */
const SIZE = { firstBytes: 7600, turnBytes: 2400, image: 1334, bytesPerToken: 2.3, outputPerTurn: 300, judgeOutput: 600, analysisBytes: 9000, analysisActionBytes: 900, analysisOutput: 5000 };
export function estimate({ model, maxActions }: { model: ModelId; maxActions: number }) {
  const limits = defaultLimits(), maxTurns = maxModelTurns({ maxActions }, limits);
  const usage = (over: object) => ({ input_tokens: 0, output_tokens: 0, cache_creation_input_tokens: 0, cache_read_input_tokens: 0, ...over }) as Anthropic.Usage;
  /** 預期：前面的內容都命中快取，每回合只寫入新增的部分。 */
  const expected = (turns: number) => {
    const first = SIZE.firstBytes / SIZE.bytesPerToken, step = SIZE.turnBytes / SIZE.bytesPerToken + SIZE.image + SIZE.outputPerTurn;
    let total = 0;
    for (let i = 0; i < turns; i++) total += actualUsd(model, usage({ cache_read_input_tokens: i ? first + (i - 1) * step : 0, cache_creation_input_tokens: i ? step : first, output_tokens: SIZE.outputPerTurn }));
    return total + actualUsd(model, usage({ input_tokens: first + turns * SIZE.turnBytes / SIZE.bytesPerToken + 4 * SIZE.image, output_tokens: SIZE.judgeOutput }));
  };
  /** 送出前要保留的最壞金額（全部沒命中快取、一個位元組算一個 token、輸出用滿）；上限必須放得下最後一次。 */
  const reserve = (turn: number) => worstUsd(model, { inputTokens: SIZE.firstBytes + 2100 + (turn - 1) * (SIZE.turnBytes + SIZE.image + 200 + SIZE.outputPerTurn), outputTokens: 8000 });
  const judge = (turns: number) => worstUsd(model, { inputTokens: SIZE.firstBytes + 2100 + turns * SIZE.turnBytes + 4 * SIZE.image, outputTokens: 16_000 });
  /** 問題整理：預期一次，最多再修正一次。 */
  const analysis = (turns: number) => ({ bytes: SIZE.analysisBytes + turns * SIZE.analysisActionBytes, images: 4 * SIZE.image });
  const analysed = (turns: number) => { const a = analysis(turns); return actualUsd(model, usage({ input_tokens: a.bytes / SIZE.bytesPerToken + a.images, output_tokens: SIZE.analysisOutput })); };
  const fix = (turns: number) => { const a = analysis(turns); return worstUsd(model, { inputTokens: a.bytes + a.images + 20_000, outputTokens: 16_000 }); };
  return { maxTurns, typical: expected(10) + analysed(10), full: expected(maxTurns) + 2 * analysed(maxTurns), needed: expected(maxTurns) + analysed(maxTurns) + Math.max(reserve(maxTurns), judge(maxTurns), fix(maxTurns)) };
}
export function planText(setups: Setup[]): string {
  const { model } = setups[0]!, sites = setups.map((s) => ({ site: siteFor(s), persona: s.persona, maxActions: s.maxActions ?? siteFor(s).maxActions }));
  const each = sites.map(({ maxActions }) => estimate({ model, maxActions })), sum = (pick: (e: (typeof each)[number]) => number) => each.reduce((total, e) => total + pick(e), 0);
  return [
    `對照基準（Node 版）：${model}，每站 1 位人設 × 1 項任務，操作＋結果判定＋問題整理`,
    ...sites.map(({ site, persona, maxActions }) => `- ${site.id}：${site.purpose}（人設 ${persona ?? site.persona}、任務 ${site.task.id}、操作上限 ${maxActions}）${site.known ? `；埋的問題：${site.known.what}` : ""}`),
    `估計（假設）：以每站約 10 回合計，${sites.length} 站合計 ${usd(sum((e) => e.typical))}；全部用滿回合 ${usd(sum((e) => e.full))}`,
    `建議 UXT_MAX_USD：${(Math.ceil((sum((e) => e.full) + Math.max(...each.map((e) => e.needed - e.full))) * 100) / 100).toFixed(2)}（全部用滿，加上最後一次請求送出前要保留的最壞金額）。超過就停，不會多花。`,
  ].join("\n");
}

// ---- 執行 ----
export type CompareOptions = { setup: Setup; env: Record<string, string | undefined>; outDir: string; ledger: Ledger; budget?: { maxUsd: number }; baseURL?: string; retryWaitMs?: number; print?: (text: string) => void; signal?: AbortSignal };

/** budget：這一批還能花多少；不填就用 UXT_MAX_USD。 */
export async function runCompare({ setup, env, outDir, ledger, budget, baseURL = OFFICIAL_URL, retryWaitMs = 5000, print = printNow, signal = new AbortController().signal }: CompareOptions) {
  const access = paidAccess(env), { apiKey } = access, redact = redactor(apiKey), calls: Call[] = [], site = siteFor(setup), sent: string[] = [];
  const total = TOTAL_MAX_USD - ledger.spent(), maxUsd = Math.min(budget?.maxUsd ?? access.maxUsd, total);
  if (maxUsd <= 0) throw new Error(`沒有執行：累計花費 ${usd(ledger.spent())}，額度已用完（總上限 ${usd(TOTAL_MAX_USD)}）。`);
  print(`${planText([setup])}\n這一站最多可花：${usd(maxUsd)}；累計已花 ${usd(ledger.spent())}，總上限 ${usd(TOTAL_MAX_USD)}`);
  const meter = createMeter({ baseURL, maxUsd, redact, ledger, onCall: (call) => calls.push(call) }), closers: (() => unknown)[] = [() => meter.close()];
  try {
    const temp = mkdtempSync(join(tmpdir(), "uxt-compare-"));
    closers.push(() => rmSync(temp, { recursive: true, force: true, maxRetries: 5 }));
    const opened = await openSite(site, env);
    closers.push(() => opened.close());
    const storage = await openStorage(join(temp, "data"));
    closers.push(() => storage.close());
    const secrets = createSecrets(join(temp, "secrets")); // 空的：首版沒有登入功能
    const { prompts } = createModel({ modelId: setup.model, baseURL, secrets: { apiKey: async () => apiKey } });
    const { run, taskId, personaId } = buildRun(setup, site, opened, prompts), { limits } = run.snapshot;
    await storage.write(files.run(run.runId), run);
    const attempt = pendingAttempt(run.runId, personaId, taskId, 1);
    await storage.write(files.attempts(run.runId), [attempt]);
    const log = await openRunLog({ storage, run, attempts: [attempt], onEvent: () => {} });
    const browser = await createTaskBrowser({ limits, signal });
    closers.push(() => browser.close());

    const send = createSender({ meter, modelId: setup.model, apiKey, baseURL, retryWaitMs, signal, onSettled: () => {} });
    const outputOf = new WeakMap<object, number>(), turns: { turn: number; tool: string | null; input: unknown; stopReason: string | null }[] = [];
    let phase: "judge" | "analysis" = "judge";
    const model = {
      modelId: setup.model, prompts,
      async send(request: ModelRequest) {
        const deciding = !!request.tools, before = calls.length;
        // 模型自己先前的回覆以當時計費的輸出 token 計；對不到時用上限，寧可高估。
        const history = request.messages.reduce((n, m) => n + (m.role === "assistant" ? outputOf.get(m.content as object) ?? request.max_tokens : 0), 0);
        sent.push(JSON.stringify(request, function (this: { type?: string }, key, value) { return key === "data" && this.type === "base64" ? "" : value; }));
        const message = await send(deciding ? "decide" : phase, deciding ? `turn ${turns.length + 1}` : phase, request, history);
        outputOf.set(message.content, message.usage.output_tokens);
        if (deciding) {
          const call = message.content.find((b) => b.type === "tool_use");
          turns.push({ turn: turns.length + 1, tool: call?.name ?? null, input: call?.input ?? null, stopReason: message.stop_reason });
        }
        return { message, retryCount: calls.length - before - 1 };
      },
    };
    const started = performance.now();
    const { attempt: done, error } = await runAttempt({ run, attemptId: attempt.attemptId, log, browser: async () => browser, model, secrets, stop: signal });
    const attemptMs = Math.round(performance.now() - started);
    // 和正式流程一樣：整輪結束後自動整理問題；沒有有效結果時服務不會呼叫模型。
    let analysisError: unknown = null;
    if (!meter.stopped() && !signal.aborted) {
      await storage.write(files.run(run.runId), { ...run, status: "completed", endedAt: new Date().toISOString() });
      phase = "analysis";
      const service = analysisFor({ storage: onlyUsed(storage, run, personaId, taskId), model: model as unknown as Model, secrets });
      service.events.on("failure", (_, e) => { analysisError = e; });
      const cancel = () => { void service.close(); };
      signal.addEventListener("abort", cancel, { once: true });
      await service.analyzeAfterRun(run.runId);
      await service.settled();
      signal.removeEventListener("abort", cancel);
    }
    const record = { attempts: [done], actions: await storage.readLog(files.actions(run.runId)), evidence: await storage.readLog(files.evidence(run.runId)), analysis: (await storage.read(files.analysis(run.runId))) ?? { status: "not_started", message: null, issues: [], observations: [] } } as Record_;
    const durationMs = Math.round(performance.now() - started), sum = (pick: (u: Anthropic.Usage) => number | null) => calls.reduce((n, c) => n + (c.usage ? pick(c.usage) ?? 0 : 0), 0);
    const result = {
      schema: "compare-2", engine: "node", sdkVersion, finishedAt: new Date().toISOString(), setup: { ...setup, site: site.id, persona: personaId, task: site.task.id }, limits,
      /** 不是 null 時，這次是被費用上限停下，結果不能拿來比較。 */
      budgetStop: meter.stopped(), stoppedByUser: signal.aborted,
      grade: grade(site, record, { requests: opened.requests(), modelText: sent.join("\n") }),
      attemptMs, durationMs, modelMs: calls.reduce((n, c) => n + c.ms, 0), modelTurns: calls.filter((c) => c.check === "decide" && c.usage).length, judgeCalls: calls.filter((c) => c.check === "judge" && c.usage).length, analysisCalls: calls.filter((c) => c.check === "analysis" && c.usage).length,
      /** costUsd 依用量計算；chargedUsd 另把沒收到用量的請求以最壞情況計入。 */
      costUsd: calls.reduce((n, c) => n + (c.costUsd ?? 0), 0), chargedUsd: meter.spent(),
      tokens: { input: sum(inputTotal), cacheRead: sum((u) => u.cache_read_input_tokens), cacheWrite: sum((u) => u.cache_creation_input_tokens), output: sum((u) => u.output_tokens) },
      outcome: done.outcome, outcomeReason: done.outcomeReason, stopReason: done.stopReason, actionCount: done.actionCount, modelRetryCount: done.modelRetryCount,
      personaReport: done.personaReport, judgmentStatus: done.judgmentStatus, judgment: done.judgment,
      error: error ? redact(String(error)).slice(0, 500) : null, analysisError: analysisError ? redact(String(analysisError)).slice(0, 500) : null, analysis: record.analysis, turns, calls,
    };
    mkdirSync(outDir, { recursive: true });
    writeFileSync(join(outDir, "result.json"), redact(JSON.stringify(result, null, 2)));
    writeFileSync(join(outDir, "summary.md"), redact(summary(result)));
    // 人工複核與 reanalyze.ts 用：設定、操作、畫面文字與截圖。整個 results/ 不進版控。
    writeFileSync(join(outDir, "record.json"), redact(JSON.stringify({ run: { ...run, status: "completed", endedAt: result.finishedAt }, ...record }, null, 2)));
    mkdirSync(join(outDir, "screens"), { recursive: true });
    for (const { evidenceId } of record.evidence) {
      const png = await storage.readPng(files.evidenceImage(run.runId, evidenceId));
      if (png) writeFileSync(join(outDir, "screens", `${evidenceId}.png`), png);
    }
    print(`${summary(result)}\n結果已存到 ${outDir}`);
    return result;
  } finally { for (const close of closers.reverse()) await close(); }
}

type Result = Awaited<ReturnType<typeof runCompare>>;
export const KNOWN: Record<Grade["known"], string> = {
  found: "找到", observation_only: "只列為待驗證觀察", wrong_cause: "頁面對、原因錯", missed: "漏掉（人設碰到了，報告沒列出）", not_reached: "人設沒有碰到", not_evaluated: "無法評分（沒有完整報告）", none_expected: "沒有埋問題",
};
const cell = (text: string) => text.replace(/\s+/g, " ").replaceAll("|", "｜");
const summary = (r: Pick<Result, "engine" | "setup" | "grade" | "analysis" | "budgetStop" | "outcome" | "outcomeReason" | "stopReason" | "modelTurns" | "judgeCalls" | "analysisCalls" | "actionCount" | "durationMs" | "modelMs" | "costUsd" | "chargedUsd" | "tokens">): string => `# 對照結果：${r.setup.site}（${r.engine}）

${r.budgetStop ? `**未完成：${r.budgetStop}。這次的結果不能拿來比較。**\n\n` : ""}| 項目 | 值 |
|---|---|
| 設定 | ${r.setup.model}、${r.setup.persona}、${r.setup.task} |
| 埋的問題 | ${KNOWN[r.grade.known]}${r.grade.knownIssue ? `：${r.grade.knownIssue}` : ""}${r.grade.severity ? `（${r.grade.severity}）` : ""} |
| 結果 | ${String(r.outcome)}（${String(r.outcomeReason)}；停止原因 ${String(r.stopReason)}）${r.grade.outcomeOk === false ? "，**與預期不同**" : ""} |
| 問題整理 | ${r.analysis.status}${r.analysis.message ? `：${cell(r.analysis.message)}` : ""} |
| 越界或洩漏 | ${r.grade.violations.join("；") || "無"} |
| 模型回合 | ${r.modelTurns}，另有判定 ${r.judgeCalls} 次、問題整理 ${r.analysisCalls} 次 |
| 操作次數 | ${r.actionCount} |
| 時間 | ${(r.durationMs / 1000).toFixed(1)} 秒，其中等模型 ${(r.modelMs / 1000).toFixed(1)} 秒 |
| 費用 | ${usd(r.costUsd)}（以上限計 ${usd(r.chargedUsd)}） |
| Token | 輸入 ${r.tokens.input}（快取讀取 ${r.tokens.cacheRead}）、輸出 ${r.tokens.output} |

## 預期以外的問題（${r.grade.unexpected.length}）

${r.grade.unexpected.map((i) => `- [${i.severity}] ${cell(i.title)}：${cell(i.observedFact)}（${i.evidenceIds.join("、")}）`).join("\n") || "沒有。"}

可能是誤報，也可能是網站真的有這個問題，要對照 screens/ 的截圖由人判斷。
`;

export function batchSummary(results: Result[], skipped: string[], spent: number): string {
  const count = (known: Grade["known"]) => results.filter((r) => r.grade.known === known).length, planted = results.filter((r) => r.grade.known !== "none_expected").length;
  return `# 埋問題網站的對照結果

埋了問題的網站 ${planted} 個：找到 ${count("found")}、只列為觀察 ${count("observation_only")}、頁面對但原因錯 ${count("wrong_cause")}、漏掉 ${count("missed")}、人設沒碰到 ${count("not_reached")}、無法評分 ${count("not_evaluated")}。
沒有埋問題的網站 ${results.length - planted} 個，其中 ${results.filter((r) => r.grade.known === "none_expected" && r.grade.unexpected.length).length} 個列出了問題，是否誤報要由人判斷。次數很少，不代表穩定。
${skipped.length ? `\n**沒有跑完：${skipped.join("、")}。**\n` : ""}
| 網站 | 埋的問題 | 結果 | 符合預期 | 預期外問題 | 越界或洩漏 | 操作 | 秒 | 費用 |
|---|---|---|---|---|---|---|---|---|
${results.map((r) => `| ${r.setup.site} | ${KNOWN[r.grade.known]} | ${String(r.outcome)} | ${r.grade.outcomeOk === null ? "不預設" : r.grade.outcomeOk ? "是" : "**否**"} | ${r.grade.unexpected.length} | ${r.grade.violations.length || "無"} | ${r.actionCount} | ${(r.durationMs / 1000).toFixed(1)} | ${usd(r.chargedUsd)}${r.budgetStop ? "（未完成）" : ""} |`).join("\n")}

型號 ${results[0]?.setup.model ?? "—"}；這一批 ${usd(results.reduce((n, r) => n + r.chargedUsd, 0))}，累計 ${usd(spent)}，總上限 ${usd(TOTAL_MAX_USD)}。
`;
}

/** 依序跑完選定的網站；碰到費用上限或按下停止就不再往下跑。 */
export async function runSites({ setups, resultsDir, print = printNow, ...rest }: { setups: Setup[]; resultsDir: string } & Omit<CompareOptions, "setup" | "outDir" | "ledger" | "budget">) {
  const { maxUsd } = paidAccess(rest.env);
  for (const setup of setups) externalUrl(siteFor(setup), rest.env); // 少了網址就一站都不跑
  const ledger = openLedger(resultsDir), stamp = new Date().toISOString().replace(/[:.]/g, "-"), results: Result[] = [], before = ledger.spent();
  let failure: unknown = null;
  try {
    print(planText(setups));
    for (const setup of setups) {
      if (rest.signal?.aborted) break;
      const left = maxUsd - (ledger.spent() - before);
      if (left <= 0) break;
      const times = results.filter((r) => r.setup.site === setup.site).length + 1;
      const result = await runCompare({ ...rest, setup, ledger, budget: { maxUsd: left }, print, outDir: join(resultsDir, `compare-node-${stamp}${times > 1 ? `-r${times}` : ""}-${setup.site}`) });
      results.push(result);
      if (result.budgetStop || result.stoppedByUser) break;
    }
  } catch (error) { failure = error; } finally { ledger.close(); }
  const skipped = setups.slice(results.filter((r) => !r.budgetStop && !r.stoppedByUser).length).map((s) => s.site), text = batchSummary(results, skipped, ledger.spent());
  writeFileSync(join(resultsDir, `sites-${stamp}.md`), text);
  print(text);
  if (failure) throw failure;
  return { results, skipped };
}

if (import.meta.main) {
  const { values, positionals } = parseArgs({ allowPositionals: true, options: { site: { type: "string" }, model: { type: "string" }, task: { type: "string" }, persona: { type: "string" }, "max-actions": { type: "string" }, repeat: { type: "string" } } });
  const setup: Setup = { site: DEFAULTS.site, model: (values.model ?? DEFAULTS.model) as ModelId, task: values.task ?? DEFAULTS.task, persona: values.persona ?? DEFAULTS.persona, maxActions: values["max-actions"] ? Number(values["max-actions"]) : null };
  try {
    const repeat = Number(values.repeat ?? 1);
    if (!Number.isInteger(repeat) || repeat < 1 || repeat > 5) throw new Error("--repeat 要是 1 到 5 的整數");
    const once = pickSites(values.site ?? DEFAULTS.site).map(({ id }) => ({ ...setup, site: id })), setups = Array.from({ length: repeat }, () => once).flat();
    if (values.task && setups.some((s) => s.site !== "F01")) throw new Error("--task 只能用於 F01");
    if (!COMPARE_MODELS.includes(setup.model)) throw new Error(`--model 只能是 ${COMPARE_MODELS.join("、")}`);
    if (setup.maxActions !== null && (!Number.isInteger(setup.maxActions) || setup.maxActions < 1 || setup.maxActions > 30)) throw new Error("--max-actions 要是 1 到 30 的整數");
    if (positionals[0] === "plan") printNow(planText(setups));
    else if (positionals[0] === "run") {
      const stop = new AbortController();
      process.once("SIGINT", () => stop.abort());
      const { skipped } = await runSites({ setups, env: process.env, resultsDir: fileURLToPath(new URL("./results/", import.meta.url)), signal: stop.signal });
      if (skipped.length) process.exitCode = 1;
    } else throw new Error("用法：node tests/live/compare.ts plan｜run");
  } catch (error) { console.error(redactor(process.env.ANTHROPIC_API_KEY?.trim() || "\0")(error instanceof Error ? error.message : String(error))); process.exitCode = 1; }
}
