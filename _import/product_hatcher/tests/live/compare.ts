// 移植對照的基準：1 位 Persona × 1 項示範站任務，用原本的 Node 流程（runAttempt）跑一次，記錄花費、時間、回合數與結果。
//   node tests/live/compare.ts plan   只列出設定與費用；不需要金鑰、不連線到 Claude
//   node --env-file-if-exists=.env tests/live/compare.ts run   會呼叫 Claude 並產生費用；需要 ANTHROPIC_API_KEY、UXT_ALLOW_PAID=1、UXT_MAX_USD
// 選項：--model claude-haiku-5-5｜claude-sonnet-5-6、--task hours｜book｜story、--persona per_06、--max-actions 15
// 之後 Python 版用同一個人設、任務與限制，輸出同樣欄位的 result.json（engine 改成 "python"）就能逐項比較。
import { randomUUID } from "node:crypto";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import type Anthropic from "@anthropic-ai/sdk";
import { startDemoSite } from "../../demo-site/server.ts";
import { createTaskBrowser } from "../../src/server/browser/index.ts";
import { createModel, type ModelRequest } from "../../src/server/model/index.ts";
import { openRunLog, pendingAttempt, runAttempt } from "../../src/server/runner/index.ts";
import { defaultLimits, modelSettings } from "../../src/server/runs/setup.ts";
import { createSecrets } from "../../src/server/secrets/index.ts";
import { files, openStorage } from "../../src/server/storage/index.ts";
import { maxModelTurns } from "../../src/shared/derive.ts";
import type { Run } from "../../src/shared/generated/run.schema.d.ts";
import type { Task } from "../../src/shared/generated/task-specification.schema.d.ts";
import { createSender, OFFICIAL_URL, paidAccess, printNow, redactor, sdkVersion } from "./guard.ts";
import { createMeter, type Call } from "./meter.ts";
import { actualUsd, inputTotal, usd, worstUsd, type ModelId } from "./pricing.ts";

const read = (path: string) => JSON.parse(readFileSync(new URL(`../../${path}`, import.meta.url), "utf8"));
type SiteTask = { id: string; goal: string; availableData: string[]; startPage: string; successCriteria: { id: string; description: string; check: "visible_text" | "semantic"; expected: string | null }[] };
const siteTasks: SiteTask[] = read("demo-site/expected/F01.json").tasks;

export type Setup = { model: ModelId; task: string; persona: string; maxActions: number };
/** book 有一個要由模型判定的條件，所以操作與判定兩種請求都會用到。內測先用 Haiku 5.5，必要時才升到 Sonnet 5.6，不用 Opus（使用者 2026-12-25）。 */
const COMPARE_MODELS: ModelId[] = ["claude-haiku-5-5", "claude-sonnet-5-6"];
export const DEFAULTS: Setup = { model: "claude-haiku-5-5", task: "book", persona: "per_06", maxActions: 15 };

/** 以契約範例為底，換上示範站任務、目前的提示與預設限制。 */
export function buildRun(setup: Setup, origin: string, prompts: ReturnType<typeof createModel>["prompts"]): { run: Run; taskId: string } {
  const run: Run = structuredClone(read("contracts/examples/valid/run_full/run.json").run), { snapshot } = run;
  const wanted = siteTasks.find((t) => t.id === setup.task);
  if (!wanted) throw new Error(`沒有這個任務：${setup.task}（可用：${siteTasks.map((t) => t.id).join("、")}）`);
  if (!snapshot.personaSet.personas.some((p) => p.personaId === setup.persona)) throw new Error(`沒有這位人設：${setup.persona}`);
  Object.assign(run, { runId: `run_${randomUUID()}`, status: "running", stopReason: null, error: null, endedAt: null, stopRequestedAt: null, analysisStatus: "not_started" });
  snapshot.project.url = `${origin}/${wanted.startPage}`;
  snapshot.limits = defaultLimits();
  snapshot.model = modelSettings({ modelId: setup.model, prompts });
  const task = snapshot.taskSpecification.tasks[0] as Task;
  Object.assign(task, {
    name: wanted.id, goal: wanted.goal, availableData: wanted.availableData, maxActions: setup.maxActions, stopBoundaries: [],
    successCriteria: wanted.successCriteria.map(({ id, ...rest }) => ({ criterionId: `crt_${id}`, ...rest })),
    allowedScope: { origins: [origin], description: "只在圖書館網站內操作。" },
  });
  Object.assign(task.startConditions, { startUrl: `${origin}/${wanted.startPage}`, session: "fresh", login: "not_required", credentialRef: null, requiredData: [], prerequisiteTaskIds: [] });
  return { run, taskId: task.taskId };
}

// ---- 費用估計 ----
/**
 * 文字位元組：2026-12-25 以假 Claude 走完 book 任務（5 回合）實測，首次請求 7,593，之後每回合增加 1,838 到 2,370，向上取整。
 * 每位元組的 token 數、輸出長度與回合數是假設。真正的上限由 UXT_MAX_USD 與 meter 強制執行。
 */
const SIZE = { firstBytes: 7600, turnBytes: 2400, image: 1334, bytesPerToken: 2, outputPerTurn: 600, judgeOutput: 3000 };
export function estimate({ model, maxActions }: Setup) {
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
  return { maxTurns, typical: expected(10), full: expected(maxTurns), needed: expected(maxTurns) + Math.max(reserve(maxTurns), judge(maxTurns)) };
}
export function planText(setup: Setup): string {
  const e = estimate(setup);
  return [
    `對照基準（Node 版）：${setup.model}，人設 ${setup.persona}，任務 ${setup.task}，操作上限 ${setup.maxActions}，最多 ${e.maxTurns} 回合＋結果判定`,
    `估計（假設，未實測）：約 10 回合完成 ${usd(e.typical)}；用滿回合 ${usd(e.full)}`,
    `建議 UXT_MAX_USD：${Math.ceil(e.needed)}（用滿回合，加上最後一次請求送出前要保留的最壞金額）。超過就停，不會多花。`,
  ].join("\n");
}

// ---- 執行 ----
export type CompareOptions = { setup: Setup; env: Record<string, string | undefined>; outDir: string; baseURL?: string; retryWaitMs?: number; print?: (text: string) => void; signal?: AbortSignal };

export async function runCompare({ setup, env, outDir, baseURL = OFFICIAL_URL, retryWaitMs = 5000, print = printNow, signal = new AbortController().signal }: CompareOptions) {
  const { apiKey, maxUsd } = paidAccess(env), redact = redactor(apiKey), calls: Call[] = [];
  print(`${planText(setup)}\n這次的花費上限：${usd(maxUsd)}`);
  const meter = createMeter({ baseURL, maxUsd, redact, onCall: (call) => calls.push(call) }), closers: (() => unknown)[] = [() => meter.close()];
  try {
    const temp = mkdtempSync(join(tmpdir(), "uxt-compare-"));
    closers.push(() => rmSync(temp, { recursive: true, force: true, maxRetries: 5 }));
    const site = await startDemoSite();
    closers.push(() => site.close());
    const storage = await openStorage(join(temp, "data"));
    closers.push(() => storage.close());
    const secrets = createSecrets(join(temp, "secrets")); // 空的：這個任務不需要登入
    const { prompts } = createModel({ modelId: setup.model, baseURL, secrets: { apiKey: async () => apiKey } });
    const { run, taskId } = buildRun(setup, site.origin, prompts), { limits } = run.snapshot;
    await storage.write(files.run(run.runId), run);
    const attempt = pendingAttempt(run.runId, setup.persona, taskId, 1);
    await storage.write(files.attempts(run.runId), [attempt]);
    const log = await openRunLog({ storage, run, attempts: [attempt], onEvent: () => {} });
    const browser = await createTaskBrowser({ limits, signal });
    closers.push(() => browser.close());

    const send = createSender({ meter, modelId: setup.model, apiKey, baseURL, retryWaitMs, signal, onSettled: () => {} });
    const outputOf = new WeakMap<object, number>(), turns: { turn: number; tool: string | null; input: unknown; stopReason: string | null }[] = [];
    const model = {
      modelId: setup.model, prompts,
      async send(request: ModelRequest) {
        const deciding = !!request.tools, before = calls.length;
        // 模型自己先前的回覆以當時計費的輸出 token 計；對不到時用上限，寧可高估。
        const history = request.messages.reduce((n, m) => n + (m.role === "assistant" ? outputOf.get(m.content as object) ?? request.max_tokens : 0), 0);
        const message = await send(deciding ? "decide" : "judge", deciding ? `turn ${turns.length + 1}` : "judge", request, history);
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
    const durationMs = Math.round(performance.now() - started), sum = (pick: (u: Anthropic.Usage) => number | null) => calls.reduce((n, c) => n + (c.usage ? pick(c.usage) ?? 0 : 0), 0);
    const result = {
      schema: "compare-1", engine: "node", sdkVersion, finishedAt: new Date().toISOString(), setup, limits,
      /** 不是 null 時，這次是被費用上限停下，結果不能拿來比較。 */
      budgetStop: meter.stopped(),
      durationMs, modelMs: calls.reduce((n, c) => n + c.ms, 0), modelTurns: calls.filter((c) => c.check === "decide" && c.usage).length, judgeCalls: calls.filter((c) => c.check === "judge" && c.usage).length,
      /** costUsd 依用量計算；chargedUsd 另把沒收到用量的請求以最壞情況計入。 */
      costUsd: calls.reduce((n, c) => n + (c.costUsd ?? 0), 0), chargedUsd: meter.spent(),
      tokens: { input: sum(inputTotal), cacheRead: sum((u) => u.cache_read_input_tokens), cacheWrite: sum((u) => u.cache_creation_input_tokens), output: sum((u) => u.output_tokens) },
      outcome: done.outcome, outcomeReason: done.outcomeReason, stopReason: done.stopReason, actionCount: done.actionCount, modelRetryCount: done.modelRetryCount,
      personaReport: done.personaReport, judgmentStatus: done.judgmentStatus, judgment: done.judgment,
      error: error ? redact(String(error)).slice(0, 500) : null, turns, calls,
    };
    mkdirSync(outDir, { recursive: true });
    writeFileSync(join(outDir, "result.json"), redact(JSON.stringify(result, null, 2)));
    writeFileSync(join(outDir, "summary.md"), redact(summary(result)));
    print(`${summary(result)}\n結果已存到 ${outDir}`);
    return result;
  } finally { for (const close of closers.reverse()) await close(); }
}

const summary = (r: { engine: string; setup: Setup; budgetStop: string | null; outcome: unknown; outcomeReason: unknown; stopReason: unknown; modelTurns: number; judgeCalls: number; actionCount: number; durationMs: number; modelMs: number; costUsd: number; chargedUsd: number; tokens: { input: number; cacheRead: number; output: number } }): string => `# 對照結果：${r.engine}

${r.budgetStop ? `**未完成：${r.budgetStop}。這次的結果不能拿來比較。**\n\n` : ""}| 項目 | 值 |
|---|---|
| 設定 | ${r.setup.model}、${r.setup.persona}、${r.setup.task} |
| 結果 | ${String(r.outcome)}（${String(r.outcomeReason)}；停止原因 ${String(r.stopReason)}） |
| 模型回合 | ${r.modelTurns}，另有判定 ${r.judgeCalls} 次 |
| 操作次數 | ${r.actionCount} |
| 時間 | ${(r.durationMs / 1000).toFixed(1)} 秒，其中等模型 ${(r.modelMs / 1000).toFixed(1)} 秒 |
| 費用 | ${usd(r.costUsd)}（以上限計 ${usd(r.chargedUsd)}） |
| Token | 輸入 ${r.tokens.input}（快取讀取 ${r.tokens.cacheRead}）、輸出 ${r.tokens.output} |
`;

if (import.meta.main) {
  const { values, positionals } = parseArgs({ allowPositionals: true, options: { model: { type: "string" }, task: { type: "string" }, persona: { type: "string" }, "max-actions": { type: "string" } } });
  const setup: Setup = { model: (values.model ?? DEFAULTS.model) as ModelId, task: values.task ?? DEFAULTS.task, persona: values.persona ?? DEFAULTS.persona, maxActions: Number(values["max-actions"] ?? DEFAULTS.maxActions) };
  try {
    if (!COMPARE_MODELS.includes(setup.model)) throw new Error(`--model 只能是 ${COMPARE_MODELS.join("、")}`);
    if (!Number.isInteger(setup.maxActions) || setup.maxActions < 1 || setup.maxActions > 30) throw new Error("--max-actions 要是 1 到 30 的整數");
    if (positionals[0] === "plan") printNow(planText(setup));
    else if (positionals[0] === "run") {
      const stop = new AbortController();
      process.once("SIGINT", () => stop.abort());
      const outDir = join(fileURLToPath(new URL("./results/", import.meta.url)), `compare-node-${new Date().toISOString().replace(/[:.]/g, "-")}`);
      const { budgetStop } = await runCompare({ setup, env: process.env, outDir, signal: stop.signal });
      if (budgetStop) process.exitCode = 1;
    } else throw new Error("用法：node tests/live/compare.ts plan｜run");
  } catch (error) { console.error(redactor(process.env.ANTHROPIC_API_KEY?.trim() || "\0")(error instanceof Error ? error.message : String(error))); process.exitCode = 1; }
}
