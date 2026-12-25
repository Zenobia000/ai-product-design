// 只重跑問題整理：讀 compare.ts 存下的 record.json 與截圖，不開瀏覽器、不重新操作。用同一份紀錄比較型號與提示版本。
//   node tests/live/reanalyze.ts plan   只列出內容與費用；不需要金鑰、不連線到 Claude
//   node --env-file-if-exists=.env tests/live/reanalyze.ts run   會呼叫 Claude 並產生費用；條件與 compare.ts 相同，也記在同一本帳
// 選項：--from LIVE-01（預設；該網站以 Haiku 操作、而且存有完整設定與頁面狀態的紀錄）或以逗號分隔的結果資料夾名稱（舊紀錄只能這樣指定）
//       --model claude-haiku-5-5,claude-sonnet-5-6（預設兩個都跑）、--prompt 2.3.0（預設）｜2.2.0｜2.1.0｜2.0.0，可用逗號列出多個
// 2.0.0 是改版前的提示，而且不附程式量到的頁面狀態。
import { mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import type Anthropic from "@anthropic-ai/sdk";
import { analysisFor } from "../../src/server/analysis/index.ts";
import { createModel, type Model, type ModelRequest, type Prompt } from "../../src/server/model/index.ts";
import { modelSettings } from "../../src/server/runs/setup.ts";
import { createSecrets } from "../../src/server/secrets/index.ts";
import { files, openStorage } from "../../src/server/storage/index.ts";
import { sha256 } from "../../src/shared/derive.ts";
import type { Evidence } from "../../src/shared/generated/evidence.schema.d.ts";
import type { Run } from "../../src/shared/generated/run.schema.d.ts";
import { buildRun, COMPARE_MODELS, KNOWN, onlyUsed, TOTAL_MAX_USD, type Setup } from "./compare.ts";
import { createSender, OFFICIAL_URL, paidAccess, printNow, redactor } from "./guard.ts";
import { openLedger } from "./ledger.ts";
import { createMeter, type Call } from "./meter.ts";
import { actualUsd, inputTotal, usd, worstUsd, type ModelId } from "./pricing.ts";
import { grade, pickSites, type Grade, type Record_ } from "./sites.ts";

const RESULTS = fileURLToPath(new URL("./results/", import.meta.url)), OLD = "2.0.0", NEW = "2.3.0", FILES: Record<string, string> = { [OLD]: "issue-analysis.v2.md", "2.1.0": "issue-analysis.v2.1.md", "2.2.0": "issue-analysis.v2.2.md" };
type SavedResult = { setup: Setup & { persona: string }; limits: { settleTimeoutMs: number }; grade: Grade; calls: Call[] };
export type Saved = { name: string; dir: string; result: SavedResult; record: Record_ & { run?: Run } };

export function loadSaved(from: string, dir = RESULTS): Saved[] {
  const bySite = /^[A-Z]+(-?\d+)?$/i.test(from), names = bySite ? readdirSync(dir).filter((n) => n.startsWith("compare-node-") && n.toUpperCase().endsWith(`-${from.toUpperCase()}`)) : from.split(",").map((n) => n.trim()).filter(Boolean);
  const saved = names.map((name): Saved => {
    if (!/^compare-node-[\w-]+$/.test(name)) throw new Error(`不是對照測試的結果資料夾：${name}`);
    const json = (file: string) => JSON.parse(readFileSync(join(dir, name, file), "utf8"));
    return { name, dir: join(dir, name), result: json("result.json"), record: json("record.json") };
  }).filter((s) => !bySite || (s.record.run && s.result.setup.model === "claude-haiku-5-5"));
  if (!saved.length) throw new Error(`找不到可以重跑的紀錄：${from}（舊紀錄要用資料夾名稱指定）`);
  return saved;
}

/**
 * 舊紀錄沒有 pageFacts，只補得出來的部分：操作後在上限之前就穩定（settled），執行器的條件是網頁與請求都已完成，所以 loaded 是 true。
 * 其他畫面與沒有存下的數值一律是 null，不猜。
 */
export function withFacts({ actions, evidence }: Pick<Record_, "actions" | "evidence">, settleTimeoutMs: number): Evidence[] {
  const loaded = new Set(actions.filter((a) => a.settled && a.endedAt && Date.parse(a.endedAt) - Date.parse(a.startedAt) < settleTimeoutMs).map((a) => a.afterEvidenceId));
  return evidence.map((e) => (e.pageFacts ? e : { ...e, pageFacts: { loaded: loaded.has(e.evidenceId) && !e.state.openLayers.some((x) => x.startsWith("對話框：")) ? true : null, moreBelowPx: null, controlsVisible: null, controlsBelow: null } }));
}
const withoutFacts = (evidence: Evidence[]): Evidence[] => evidence.map(({ pageFacts: _, ...rest }) => rest);

/** 紀錄沒有存設定時，用當時的人設與任務重建。LIVE-01 的日期後來改過，要用操作當時的 12/24。 */
function runOf({ result: { setup }, record }: Saved, prompts: Parameters<typeof buildRun>[3], model: ModelId): Run {
  const attempt = record.attempts[0]!, startUrl = record.evidence[0]!.url;
  let run = record.run;
  if (!run) {
    const site = structuredClone({ ...pickSites(setup.site)[0]!, known: null });
    if (site.id === "LIVE-01") site.task.availableData = site.task.availableData.map((x) => x.replace("2026-12-20", "2026-12-24"));
    if (site.id === "F01" && setup.task !== site.task.id) throw new Error(`沒有存下任務 ${setup.task} 的設定，不能重跑`);
    run = buildRun(setup, site, { origin: new URL(startUrl).origin, startUrl }, prompts).run;
  }
  return { ...run, runId: attempt.runId, status: "completed", endedAt: attempt.endedAt, analysisStatus: "not_started", snapshot: { ...run.snapshot, model: modelSettings({ modelId: model, prompts }) } } as Run;
}

const readPrompt = (version: string, prompts: ReadonlyMap<string, Prompt>): Prompt => {
  const current = prompts.get("issue-analysis")!;
  if (version === NEW && current.promptVersion === `issue-analysis-${NEW}`) return current;
  if (version !== OLD) throw new Error(`沒有這個提示版本：${version}（可用：${OLD}、${NEW}）`);
  const data = readFileSync(new URL(`../../prompts/${FILES[version]}`, import.meta.url));
  return { promptId: "issue-analysis", promptVersion: `issue-analysis-${version}`, sha256: sha256(data), text: data.toString("utf8") };
};

export type Job = { saved: Saved; model: ModelId; prompt: string };
export const jobsOf = (saved: Saved[], models: ModelId[], prompts: string[]): Job[] => saved.flatMap((s) => prompts.flatMap((prompt) => models.map((model) => ({ saved: s, model, prompt }))));

/** 依當時問題整理的實際用量估計。typical：一次就通過；high：程式要求修正一次；reserve：單一請求送出前要保留的最壞金額。 */
export function estimateJob({ saved, model }: Pick<Job, "saved" | "model">) {
  const first = saved.result.calls.find((c) => c.check === "analysis" && c.usage);
  const input = (first?.usage ? inputTotal(first.usage) : 12_000) + 1000, output = Math.max(8000, first?.usage?.output_tokens ?? 0); // 新提示與頁面狀態另加 1,000（假設）
  const cost = (inputTokens: number, outputTokens: number) => actualUsd(model, { input_tokens: inputTokens, output_tokens: outputTokens, cache_creation_input_tokens: 0, cache_read_input_tokens: 0 } as Anthropic.Usage);
  const typical = cost(input, output);
  return { typical, high: typical + cost(input + output + 1000, output), reserve: worstUsd(model, { inputTokens: (first?.bound.inputTokens ?? 45_000) + 25_000, outputTokens: 16_000 }) };
}
export function planText(jobs: Job[]): string {
  const each = jobs.map(estimateJob), sum = (key: "typical" | "high") => each.reduce((n, e) => n + e[key], 0);
  return [
    `只重跑問題整理，共 ${jobs.length} 次；不開瀏覽器、不重新操作。`,
    ...jobs.map((j, i) => `- ${j.saved.name}（操作：${j.saved.result.setup.model}）→ 整理：${j.model}、提示 ${j.prompt}，約 ${usd(each[i]!.typical)}，要修正時約 ${usd(each[i]!.high)}`),
    `估計（假設）：合計 ${usd(sum("typical"))}；每次都要修正時 ${usd(sum("high"))}`,
    `建議 UXT_MAX_USD：${(Math.ceil((sum("high") + Math.max(...each.map((e) => e.reserve))) * 100) / 100).toFixed(2)}（加上最後一次請求送出前要保留的最壞金額）。超過就停。`,
  ].join("\n");
}

type Done = { source: string; operatedBy: string; model: ModelId; prompt: string; budgetStop: string | null; status: string; message: string | null; error: string | null; grade: Grade; analysisCalls: number; chargedUsd: number; ms: number; analysis: Record_["analysis"] };
const list = (a: Record_["analysis"]) => [...a.issues.map((i) => `- 問題 [${i.severity}] ${i.title}：${i.observedFact}${i.possibleCause ? `（推測原因：${i.possibleCause}）` : ""}`), ...a.observations.map((o) => `- 觀察 ${o.title}：${o.description}`)].map((x) => x.replace(/\s+/g, " ")).join("\n") || "沒有列出任何項目。";
const table = (jobs: Job[], done: Done[], spent: number): string => `# 只重跑問題整理的對照

| 紀錄 | 整理的型號 | 提示 | 埋的問題 | 請求次數 | 秒 | 費用 |
|---|---|---|---|---|---|---|
${[...new Set(jobs.map((j) => j.saved))].flatMap(({ name, result, record }) => {
  const before = result.calls.filter((c) => c.check === "analysis"), again = grade(pickSites(result.setup.site)[0]!, record, { requests: [], modelText: "" }); // 用現在的評分規則重評原本的報告
  return [`| ${name} | ${result.setup.model}（原本） | 原本 | ${KNOWN[again.known]} | ${before.length} | ${(before.reduce((n, c) => n + c.ms, 0) / 1000).toFixed(1)} | ${usd(before.reduce((n, c) => n + (c.costUsd ?? c.worstUsd), 0))} |`,
    ...done.filter((d) => d.source === name).map((d) => `| ${name} | ${d.model} | ${d.prompt} | ${KNOWN[d.grade.known]}${d.budgetStop ? "（未完成）" : ""} | ${d.analysisCalls} | ${(d.ms / 1000).toFixed(1)} | ${usd(d.chargedUsd)} |`)];
}).join("\n")}

這一批 ${usd(done.reduce((n, d) => n + d.chargedUsd, 0))}，累計 ${usd(spent)}，總上限 ${usd(TOTAL_MAX_USD)}。每種組合只跑 1 次，不代表穩定；評分以關鍵字判斷，請對照下面的原文。

${done.map((d) => `## ${d.source}：${d.model}、提示 ${d.prompt}\n\n${d.error ? `沒有完成：${d.error}\n\n` : ""}${list(d.analysis)}`).join("\n\n")}
`;

export type ReanalyzeOptions = { jobs: Job[]; env: Record<string, string | undefined>; resultsDir?: string; baseURL?: string; retryWaitMs?: number; print?: (text: string) => void; signal?: AbortSignal };
export async function reanalyze({ jobs, env, resultsDir = RESULTS, baseURL = OFFICIAL_URL, retryWaitMs = 5000, print = printNow, signal = new AbortController().signal }: ReanalyzeOptions) {
  const { apiKey, maxUsd } = paidAccess(env), redact = redactor(apiKey), stamp = new Date().toISOString().replace(/[:.]/g, "-"), done: Done[] = [];
  const ledger = openLedger(resultsDir), closers: (() => unknown)[] = [() => ledger.close()];
  let failure: unknown = null, text = "";
  try {
    const left = Math.min(maxUsd, TOTAL_MAX_USD - ledger.spent());
    if (left <= 0) throw new Error(`沒有執行：累計花費 ${usd(ledger.spent())}，額度已用完（總上限 ${usd(TOTAL_MAX_USD)}）。`);
    print(`${planText(jobs)}\n這一批最多可花：${usd(left)}；累計已花 ${usd(ledger.spent())}，總上限 ${usd(TOTAL_MAX_USD)}`);
    const calls: Call[] = [], meter = createMeter({ baseURL, maxUsd: left, redact, ledger, onCall: (call) => calls.push(call) });
    closers.push(() => meter.close());
    try {
      for (const { saved, model: modelId, prompt: version } of jobs) {
        if (meter.stopped() || signal.aborted) break;
        const temp = mkdtempSync(join(tmpdir(), "uxt-reanalyze-")), before = calls.length, spentBefore = meter.spent(), started = performance.now(), sent: string[] = [];
        const storage = await openStorage(join(temp, "data"));
        try {
          const base = createModel({ modelId, baseURL, secrets: { apiKey: async () => apiKey } }).prompts, prompts = new Map(base).set("issue-analysis", readPrompt(version, base));
          const run = runOf(saved, prompts, modelId), { attempts, actions } = saved.record, attempt = attempts[0]!;
          const evidence = version === OLD ? withoutFacts(saved.record.evidence) : saved.record.run ? saved.record.evidence : withFacts(saved.record, saved.result.limits.settleTimeoutMs);
          for (const { evidenceId } of evidence) await storage.writePng(files.evidenceImage(run.runId, evidenceId), readFileSync(join(saved.dir, "screens", `${evidenceId}.png`)));
          await storage.write(files.run(run.runId), run);
          await storage.write(files.attempts(run.runId), attempts);
          for (const action of actions) await storage.append(files.actions(run.runId), action);
          for (const e of evidence) await storage.append(files.evidence(run.runId), e);

          const send = createSender({ meter, modelId, apiKey, baseURL, retryWaitMs, signal, onSettled: () => {} }), outputOf = new WeakMap<object, number>();
          const model = {
            modelId, prompts,
            async send(request: ModelRequest) {
              const from = calls.length, history = request.messages.reduce((n, m) => n + (m.role === "assistant" ? outputOf.get(m.content as object) ?? request.max_tokens : 0), 0);
              sent.push(JSON.stringify(request, function (this: { type?: string }, key, value) { return key === "data" && this.type === "base64" ? "" : value; }));
              const message = await send("analysis", "reanalysis", request, history);
              outputOf.set(message.content, message.usage.output_tokens);
              return { message, retryCount: calls.length - from - 1 };
            },
          };
          let error: unknown = null;
          const service = analysisFor({ storage: onlyUsed(storage, run, attempt.personaId, attempt.taskId), model: model as unknown as Model, secrets: createSecrets(join(temp, "secrets")) });
          service.events.on("failure", (_, e) => { error = e; });
          const cancel = () => { void service.close(); };
          signal.addEventListener("abort", cancel, { once: true });
          await service.analyzeAfterRun(run.runId);
          await service.settled();
          signal.removeEventListener("abort", cancel);
          const analysis = (await storage.read(files.analysis(run.runId))) as Record_["analysis"];
          const one: Done = {
            source: saved.name, operatedBy: saved.result.setup.model, model: modelId, prompt: version, budgetStop: meter.stopped(), status: analysis.status, message: analysis.message, error: error ? redact(String(error)).slice(0, 500) : null,
            grade: grade(pickSites(saved.result.setup.site)[0]!, { attempts, actions, evidence, analysis }, { requests: [], modelText: sent.join("\n") }),
            analysisCalls: calls.length - before, chargedUsd: meter.spent() - spentBefore, ms: Math.round(performance.now() - started), analysis,
          };
          done.push(one);
          const out = join(resultsDir, `reanalyze-${stamp}-${done.length}`);
          mkdirSync(out, { recursive: true });
          writeFileSync(join(out, "result.json"), redact(JSON.stringify({ schema: "reanalyze-1", finishedAt: new Date().toISOString(), ...one, calls: calls.slice(before) }, null, 2)));
        } finally { await storage.close(); rmSync(temp, { recursive: true, force: true, maxRetries: 5 }); }
      }
    } catch (error) { failure = error; }
    text = redact(table(jobs, done, ledger.spent()));
    writeFileSync(join(resultsDir, `reanalyze-${stamp}.md`), text);
    print(text);
  } finally { for (const close of closers.reverse()) await close(); }
  if (failure) throw failure;
  return { done, skipped: jobs.length - done.filter((d) => !d.budgetStop).length, text };
}

if (import.meta.main) {
  try {
    const { values, positionals } = parseArgs({ allowPositionals: true, options: { from: { type: "string" }, model: { type: "string" }, prompt: { type: "string" } } });
    const models = (values.model?.split(",") ?? COMPARE_MODELS) as ModelId[], prompts = values.prompt?.split(",") ?? [NEW];
    for (const m of models) if (!COMPARE_MODELS.includes(m)) throw new Error(`--model 只能是 ${COMPARE_MODELS.join("、")}`);
    for (const p of prompts) if (p !== NEW && !FILES[p]) throw new Error(`--prompt 只能是 ${[...Object.keys(FILES), NEW].join("、")}`);
    const jobs = jobsOf(loadSaved(values.from ?? "LIVE-01"), models, prompts);
    if (positionals[0] === "plan") printNow(planText(jobs));
    else if (positionals[0] === "run") {
      const stop = new AbortController();
      process.once("SIGINT", () => stop.abort());
      if ((await reanalyze({ jobs, env: process.env, signal: stop.signal })).skipped) process.exitCode = 1;
    } else throw new Error("用法：node tests/live/reanalyze.ts plan｜run");
  } catch (error) { console.error(redactor(process.env.ANTHROPIC_API_KEY?.trim() || "\0")(error instanceof Error ? error.message : String(error))); process.exitCode = 1; }
}
