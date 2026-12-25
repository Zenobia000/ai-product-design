// 執行器送出的內容必須和 backend 由快照算出的完全相同，否則 backend 會拒絕正常的一輪。backend 的測試讀同一份樣本。
import { readFileSync } from "node:fs";
import { expect, test } from "vitest";
import { backendSteps, type Backend } from "../../../src/server/internal/backend.ts";
import { judgeInputs } from "../../../src/server/runner/judge.ts";
import { maxModelTurns } from "../../../src/shared/derive.ts";

const sample = JSON.parse(readFileSync(new URL("../../../contracts/examples/steps/step-inputs.json", import.meta.url), "utf8"));

test("decide 的六項輸入、judge 的任務與成功條件、回合上限和共用樣本相同", async () => {
  const sent: any[] = [];
  const backend = { decide: async (body: unknown) => { sent.push(body); return { toolCall: { name: "wait_and_observe", input: { reason: "看" } }, modelTurns: 1, retryCount: 0 }; } } as unknown as Backend;
  const steps = backendSteps({ backend, runId: "run_sample-1", attemptId: "att_sample-1", persona: sample.persona, task: sample.task, viewport: { width: 1280, height: 800 } });
  await steps.decide(null, { signal: new AbortController().signal, redact: (text) => text, turnsLeft: 9 });
  expect(sent).toEqual([{ runId: "run_sample-1", attemptId: "att_sample-1", turn: 1, input: sample.decideInput }]);

  const judged = judgeInputs({ task: sample.task, startCheck: { status: "met", message: "", unverified: [], evidenceIds: [] }, stopReason: "action_limit_reached", actions: [], evidence: [] });
  expect(judged.task_goal).toBe(sample.task.goal);
  expect(judged.success_criteria).toEqual(sample.judgeCriteria);
  expect(maxModelTurns(sample.task, sample.limits)).toBe(sample.maxTurns);
});
