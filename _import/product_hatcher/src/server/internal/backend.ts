// 向 backend 要 AI 的結果（MVP 契約 §3.2、§3.3）。執行器不呼叫 Claude，也沒有金鑰。
import { request as httpRequest } from "node:http";
import { setTimeout as sleep } from "node:timers/promises";
import { validator } from "../../shared/contracts.ts";
import { sha256, strategyRuleTexts } from "../../shared/derive.ts";
import type { ExecutionErrorReason } from "../../shared/generated/common.schema.d.ts";
import type { DecideRequest, DecideResponse, Image, JudgeRequest, JudgeResponse } from "../../shared/generated/internal.schema.d.ts";
import type { Persona } from "../../shared/generated/persona-set.schema.d.ts";
import type { Task } from "../../shared/generated/task-specification.schema.d.ts";
import { isExecutionError, strategies } from "../runner/catalog.ts";
import { judgeBy, judgeInputs } from "../runner/judge.ts";
import { redacted, type Redact } from "../runner/prompt.ts";
import { BudgetReached, RunEnded, StepError, type Steps } from "../runner/steps.ts";
import { readDecision } from "../runner/talk.ts";

export type BackendOptions = {
  /** 只提供 /internal/agent-steps/* 的位址。 */
  url: string; token: string;
  /** backend 一次最多 300 秒，這裡多等一點。 */
  timeoutMs?: number;
  /** 連不上（例如 backend 重新啟動）時，用同一個請求重送多久。 */
  reconnectMs?: number;
};
export type Backend = ReturnType<typeof createBackend>;
type Failure = { code: string; modelTurns?: number; retryCount?: number };

const MAX_REPLY = 1_000_000, RETRY_MS = [250, 500, 1000, 2000];
const isDecision = validator<DecideResponse>("internal.schema.json#/$defs/decideResponse"), isJudgment = validator<JudgeResponse>("internal.schema.json#/$defs/judgeResponse");
const isFailure = validator<{ error: Failure }>("internal.schema.json#/$defs/error");
/** 連線沒有完成，不知道 backend 收到沒有；backend 認得同一個請求，所以可以放心重送。 */
class Disconnected extends Error {}

function failed({ code, modelTurns = 0, retryCount = 0 }: Failure): Error {
  if (code === "budget_exceeded") return new BudgetReached();
  if (code === "run_not_active") return new RunEnded();
  const reason: ExecutionErrorReason = isExecutionError(code) && (code.startsWith("model_") || code === "storage_failed") ? code : "internal_error";
  return new StepError(reason, { modelTurns, retryCount, code, endsRun: code === "unauthorized" });
}

export function createBackend({ url, token, timeoutMs = 330_000, reconnectMs = 60_000 }: BackendOptions) {
  /** 用 node:http：fetch 等回應標頭最多 300 秒，比契約的 330 秒短；這裡也不會用到系統的代理設定。 */
  const send = (path: string, body: string, signal: AbortSignal) => new Promise<unknown>((resolve, reject) => {
    const late = AbortSignal.timeout(timeoutMs);
    const request = httpRequest(new URL(`/internal/agent-steps/${path}`, url), {
      method: "POST", agent: false, signal: AbortSignal.any([signal, late]), headers: { "content-type": "application/json", "content-length": Buffer.byteLength(body), "x-internal-token": token },
    }, (response) => {
      const chunks: Buffer[] = [];
      let size = 0;
      response.on("data", (chunk: Buffer) => { chunks.push(chunk); if ((size += chunk.length) > MAX_REPLY) response.destroy(new StepError("internal_error", { code: "reply_too_large" })); });
      response.on("error", lost);
      response.on("end", () => { try { resolve(JSON.parse(Buffer.concat(chunks).toString("utf8"))); } catch { reject(new StepError("internal_error", { code: "bad_reply" })); } });
    });
    const lost = (error: Error) => reject(error instanceof StepError ? error : late.aborted && !signal.aborted ? new StepError("model_timeout", { code: "backend_timeout" }) : new Disconnected("disconnected", { cause: error }));
    request.on("error", lost).end(body);
  });

  async function ask<T>(path: string, content: object, valid: (value: unknown) => value is T, signal: AbortSignal): Promise<T> {
    const body = JSON.stringify(content);
    let reply: unknown;
    for (let tries = 0, lostAt = 0; ; tries++) {
      const began = Date.now();
      try { reply = await send(path, body, signal); break; } catch (error) {
        if (signal.aborted || !(error instanceof Disconnected)) throw error;
        // 等了很久才斷線的，那段時間不算；只計算連續連不上的時間。
        if (!lostAt || Date.now() - began > RETRY_MS.at(-1)!) lostAt = Date.now();
        // 不是 AI 服務的問題，而且之後的任務也問不到，所以整輪結束。
        if (Date.now() - lostAt >= reconnectMs) throw new StepError("internal_error", { code: "backend_unreachable", endsRun: true, cause: error });
        await sleep(RETRY_MS[Math.min(tries, RETRY_MS.length - 1)], undefined, { signal });
      }
    }
    if (valid(reply)) return reply;
    throw isFailure(reply) ? failed(reply.error) : new StepError("internal_error", { code: "bad_reply" });
  }
  return {
    decide: (content: DecideRequest, signal: AbortSignal) => ask("decide", content, isDecision, signal),
    judge: (content: JudgeRequest, signal: AbortSignal) => ask("judge", content, isJudgment, signal),
  };
}

const imageOf = (png: Buffer): Image => ({ mediaType: "image/png", sha256: sha256(png), data: png.toString("base64") });

/** 一個任務的 AI 步驟。成功條件、次數上限、網址與停止標籤都不送給 decide：模型不可看到。 */
export function backendSteps({ backend, runId, attemptId, persona, task, viewport }: { backend: Backend; runId: string; attemptId: string; persona: Persona; task: Task; viewport: { width: number; height: number } }): Steps {
  let turn = 0;
  const first = (redact: Redact) => {
    const { name, goal, productFamiliarity, operationExperience, explorationPatience } = persona;
    return redacted({
      persona_profile: { name, goal, productFamiliarity, operationExperience, explorationPatience }, strategy_rules: strategyRuleTexts(persona.strategy, strategies),
      task_goal: task.goal, available_data: task.availableData, allowed_scope: task.allowedScope.description, stop_boundaries: task.stopBoundaries.map((b) => b.description),
    }, redact);
  };
  return {
    async decide(previous, { signal, redact }) {
      const content = previous ? { toolResult: redacted(previous.result, redact), screenshot: previous.screenshot && imageOf(previous.screenshot) } : { input: first(redact) };
      const { toolCall: { name, input }, modelTurns, retryCount } = await backend.decide({ runId, attemptId, turn: ++turn, ...content } as DecideRequest, signal);
      // backend 已檢查過格式。這裡不合格代表兩邊版本不同，重送也只會拿到同一個答案。
      const decision = readDecision([{ type: "tool_use", name, input }], null), { x, y } = input as { x?: unknown; y?: unknown };
      if (!decision || (typeof x === "number" && x >= viewport.width) || (typeof y === "number" && y >= viewport.height)) throw new StepError("internal_error", { code: "bad_tool_call", modelTurns, retryCount });
      return { decision, modelTurns, retryCount };
    },
    judge: ({ redact, signal, ...record }) => judgeBy({ ...record, site: { target: { kind: "project_url" }, project: { url: task.startConditions.startUrl } }, signal }, async (round, problems) => {
      const content = round === 1 ? { input: redacted(judgeInputs(record), redact), screenshots: record.screenshots.map(({ evidenceId, png }) => ({ evidenceId, image: imageOf(png) })) } : { problems: problems.slice(0, 20) };
      const { judgment, retryCount } = await backend.judge({ runId, attemptId, round, ...content } as JudgeRequest, signal);
      return { draft: judgment, retryCount };
    }),
  };
}
