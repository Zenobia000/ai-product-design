// 舊路徑：執行器自己呼叫 Claude。D 線接通、AI科學家的實測改用 Python 版之後，連同 talk、prompt 一起移除。
import type { Persona } from "../../shared/generated/persona-set.schema.d.ts";
import type { Run } from "../../shared/generated/run.schema.d.ts";
import type { TaskAttempt } from "../../shared/generated/task-attempt.schema.d.ts";
import type { Task } from "../../shared/generated/task-specification.schema.d.ts";
import { ModelError, type Model } from "../model/index.ts";
import type { Secrets } from "../secrets/index.ts";
import { runTask, type AttemptOptions, type AttemptResult } from "./attempt.ts";
import { judge } from "./judge.ts";
import { StepError, type Steps } from "./steps.ts";
import { createTalk, readDecision } from "./talk.ts";

type AskModel = Pick<Model, "send" | "prompts">;

export function modelSteps({ snapshot, persona, task, model }: { snapshot: Run["snapshot"]; persona: Persona; task: Task; model: AskModel }): Steps {
  const { limits } = snapshot, credentialRef = snapshot.target.kind === "revision" ? null : task.startConditions.credentialRef;
  let talk: ReturnType<typeof createTalk> | null = null, asked: Parameters<ReturnType<typeof createTalk>["add"]>[0] | null = null;
  return {
    async decide(previous, { signal, redact, turnsLeft }) {
      talk ??= createTalk({ prompt: model.prompts.get("action-decision")!, step: snapshot.model.steps["action-decision"], persona, task, credentialRef, redact });
      if (previous && asked) talk.add(asked, previous.result, previous.screenshot);
      let modelTurns = 0, retryCount = 0;
      for (let invalid = 0; modelTurns < turnsLeft;) {
        let content = null;
        try {
          const sent = await model.send(talk.request(), { signal, timeoutMs: limits.modelRequestTimeoutMs, maxRetries: limits.maxModelRetries });
          retryCount += sent.retryCount;
          modelTurns++;
          content = sent.message.content;
        } catch (cause) {
          if (!(cause instanceof ModelError)) throw cause;
          retryCount += cause.retryCount;
          if (cause.status === 200 || cause.reason === "model_output_invalid") modelTurns++; // 有回覆才算一個回合
          if (cause.reason !== "model_output_invalid") throw new StepError(cause.reason === "cancelled" ? "model_unavailable" : cause.reason, { retryCount, modelTurns, cause });
        }
        const decision = content && readDecision(content, credentialRef);
        if (content && decision) { asked = content; return { decision, modelTurns, retryCount }; }
        // 丟棄，不寫入歷史，原樣重送
        if (++invalid >= limits.maxInvalidModelOutputs) throw new StepError("model_output_invalid", { retryCount, modelTurns });
      }
      return { decision: null, modelTurns, retryCount };
    },
    judge: (record) => judge({ ...record, snapshot, model }),
  };
}

export type ModelAttemptOptions = Pick<AttemptOptions, "attemptId" | "log" | "browser" | "stop" | "startUrl"> & {
  run: Pick<Run, "runId" | "snapshot">;
  model: AskModel & Pick<Model, "modelId">;
  secrets: Pick<Secrets, "login" | "redactor">;
};
/** 執行到有結果或被停止為止。執行中的錯誤都寫進結果，不會丟出；只有呼叫方式不正確時才丟出。 */
export async function runAttempt({ run: { runId, snapshot }, model, secrets, ...rest }: ModelAttemptOptions): Promise<AttemptResult> {
  const pending: TaskAttempt | undefined = rest.log.attempts.find((a) => a.attemptId === rest.attemptId);
  const persona = snapshot.personaSet.personas.find((p) => p.personaId === pending?.personaId), task = snapshot.taskSpecification.tasks.find((t) => t.taskId === pending?.taskId);
  if (!persona || !task) throw new Error("這個任務不存在或已經執行過");
  for (const id of ["action-decision", "outcome-judgment"] as const) if (model.prompts.get(id)?.sha256 !== snapshot.model.steps[id].promptSha256) throw new Error(`${id} 的提示與這一輪記錄的版本不同`);
  if (model.modelId !== snapshot.model.modelId) throw new Error("模型與這一輪記錄的不同");
  return runTask({
    ...rest, plan: { runId, persona, task, limits: snapshot.limits, target: snapshot.target, siteUrl: snapshot.project.url },
    steps: modelSteps({ snapshot, persona, task, model }), login: secrets.login, redactor: secrets.redactor,
  });
}
