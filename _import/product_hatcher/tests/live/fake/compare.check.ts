// 對照腳本的完整流程與守門。真的開示範站與瀏覽器，但只連本機假 Claude，不會產生費用。
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { expect, onTestFinished, test } from "vitest";
import { DEFAULTS, estimate, planText, runCompare } from "../compare.ts";
import { failed, ok, startFake, type Override } from "./claude.ts";

const KEY = "sk-ant-FAKE-COMPARE-0001", usage = { input_tokens: 10, cache_creation_input_tokens: 2000, cache_read_input_tokens: 5000, output_tokens: 120, inference_geo: "global" };

/** 搜尋書名 → 打開 → 回報完成；判定時引用最後一個畫面。 */
function reader(): Override {
  let turn = 0;
  const reason = "看到畫面";
  return ({ body }) => {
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
  const run = (env: Record<string, string> = {}) => runCompare({ setup: DEFAULTS, baseURL: fake.url, outDir, retryWaitMs: 1, print: (t) => printed.push(t), env: { ANTHROPIC_API_KEY: KEY, UXT_ALLOW_PAID: "1", UXT_MAX_USD: "5", ...env } });
  return { fake, outDir, printed, run };
}

test("跑完一項任務，留下可比較的紀錄", async () => {
  const { fake, outDir, printed, run } = await setup(reader()), r = await run();
  expect(r).toMatchObject({ engine: "node", budgetStop: null, error: null, outcome: "completed", modelTurns: 5, judgeCalls: 1, actionCount: 3, modelRetryCount: 0 });
  expect(r.turns.map((t) => t.tool)).toEqual(["wait_and_observe", "type_text", "click", "click", "finish_task"]);
  expect(r.costUsd).toBeCloseTo(6 * (10 * 0.1 + 2000 * 0.125 + 5000 * 0.01 + 120 * 0.5) / 1e6, 10);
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
  expect(planText(DEFAULTS)).toContain("建議 UXT_MAX_USD");
  expect(estimate(DEFAULTS).maxTurns).toBe(40);
});
