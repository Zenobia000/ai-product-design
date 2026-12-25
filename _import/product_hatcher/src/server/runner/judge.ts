// 依本任務已保存的畫面核對成功條件。程式能檢查的由程式檢查，其餘交給獨立的模型請求；引用一律再由程式複核。
import type Anthropic from "@anthropic-ai/sdk";
import { validator } from "../../shared/contracts.ts";
import { judgeStopReason, quoteFound, siteUrl } from "../../shared/derive.ts";
import type { ActionEvent } from "../../shared/generated/action-event.schema.d.ts";
import type { ExecutionErrorReason, StopReason } from "../../shared/generated/common.schema.d.ts";
import type { Evidence } from "../../shared/generated/evidence.schema.d.ts";
import type { SuccessJudgment } from "../../shared/generated/model-outputs.schema.d.ts";
import type { Run } from "../../shared/generated/run.schema.d.ts";
import type { TaskAttempt } from "../../shared/generated/task-attempt.schema.d.ts";
import type { Task } from "../../shared/generated/task-specification.schema.d.ts";
import { ModelError, type Model } from "../model/index.ts";
import { isExecutionError, labelOf } from "./catalog.ts";
import { image, renderPrompt, type Redact } from "./prompt.ts";
import { BudgetReached, RunEnded, StepError } from "./steps.ts";

export type Judgment = NonNullable<TaskAttempt["judgment"]>;
type Criterion = Judgment["criteria"][number];
/** 核對時看的紀錄。 */
export type JudgeRecord = {
  task: Task; startCheck: TaskAttempt["startConditionCheck"]; stopReason: StopReason;
  /** 本任務 phase=task 的全部操作與已存檔的畫面，依時間順序。 */
  actions: readonly ActionEvent[]; evidence: readonly Evidence[];
  /** 起始與最後幾張截圖。 */
  screenshots: readonly { evidenceId: string; png: Buffer }[];
};
export type JudgeInput = JudgeRecord & { snapshot: Run["snapshot"]; model: Pick<Model, "send" | "prompts">; redact: Redact; signal: AbortSignal };
export type Judged = {
  judgmentStatus: TaskAttempt["judgmentStatus"]; judgment: Judgment | null; judgmentError: ExecutionErrorReason | null;
  /** 引用複核兩次都不通過。 */
  citationFailed: boolean; retryCount: number; error: unknown;
};

const isJudgment = validator<SuccessJudgment>("model-outputs.schema.json#/$defs/successJudgment");
/** Claude、磁碟或測試程式本身已經出問題，不再送出判定請求。 */
const NO_REQUEST: readonly StopReason[] = ["model_auth_failed", "model_quota_exceeded", "model_unavailable", "model_timeout", "storage_failed", "internal_error"];
const cut = (text: string) => text.slice(0, 4000);

type Site = { target: Run["snapshot"]["target"]; project: { url: string } };
/** visible_text 與 url_contains：檢查所有已保存的畫面，不只最後一張。 */
export function checkByProgram(task: Task, evidence: readonly Evidence[], { target, project }: Site): Criterion[] {
  return task.successCriteria.flatMap(({ criterionId, check, expected }): Criterion[] => {
    if (check === "semantic" || expected === null) return [];
    const text = check === "visible_text";
    const hit = evidence.findLast((e) => (text ? quoteFound(expected, [e]) : siteUrl(e.url, target, project.url).includes(expected))), shown = hit ?? evidence.at(-1);
    const what = text ? `畫面文字「${expected}」` : `網址中的「${expected}」`;
    return [{
      criterionId, verdict: hit ? "met" : "not_met", judgedBy: "executor", rationale: cut(hit ? `已保存的畫面中有${what}。` : `所有已保存的畫面都沒有${what}。`),
      quote: hit && text ? expected : null, evidenceIds: shown ? [shown.evidenceId] : [],
    }];
  });
}

/** 核對模型引用的證據與文字。problems 為空才可採用；不符的條件已改為 uncertain。 */
export function reviewJudgment(draft: SuccessJudgment, semantic: readonly string[], evidence: readonly Evidence[]): { judgment: Judgment; problems: string[] } {
  const byId = new Map(evidence.map((e) => [e.evidenceId as string, e])), problems: string[] = [];
  const own = (ids: readonly string[]) => [...new Set(ids)].filter((id) => byId.has(id)).slice(0, 20);
  const badIds = (ids: readonly string[]) => new Set(ids).size > 20 || ids.some((id) => !byId.has(id));
  const criteria = semantic.map((criterionId): Criterion => {
    const found = draft.criteria.filter((c) => c.criterionId === criterionId), c = found[0];
    if (!c || found.length > 1) {
      problems.push(`${criterionId}：必須恰好核對一次`);
      return { criterionId, verdict: "uncertain", judgedBy: "model", rationale: "判定沒有清楚回答這一條。", quote: null, evidenceIds: [] };
    }
    const quote = c.quote?.trim() ? c.quote : null, evidenceIds = own(c.evidenceIds);
    const problem = badIds(c.evidenceIds) ? "引用了不屬於本任務的證據"
      : c.verdict === "met" && !evidenceIds.length ? "沒有列出證據"
      : quote && (quote.length > 4000 || !quoteFound(quote, evidenceIds.map((id) => byId.get(id)!))) ? "引用的文字不在所列證據的可見文字中"
      : !c.rationale.trim() ? "沒有說明畫面上看到什麼" : null;
    if (problem) problems.push(`${criterionId}：${problem}`);
    return { criterionId, verdict: problem ? "uncertain" : c.verdict, judgedBy: "model", rationale: cut(c.rationale.trim() ? c.rationale : "判定沒有附上說明。"), quote: problem ? null : quote, evidenceIds } as Criterion;
  });
  let blocked: Pick<Judgment, "blockedReason" | "blockedRationale" | "blockedEvidenceIds"> = { blockedReason: null, blockedRationale: null, blockedEvidenceIds: [] };
  if (draft.blockedReason) {
    if (draft.blockedRationale?.trim() && draft.blockedEvidenceIds.length && !badIds(draft.blockedEvidenceIds)) blocked = { blockedReason: draft.blockedReason, blockedRationale: cut(draft.blockedRationale), blockedEvidenceIds: own(draft.blockedEvidenceIds) };
    else problems.push("blockedReason：必須說明依據，並列出本任務的證據");
  }
  return { judgment: { criteria: criteria as Judgment["criteria"], ...blocked }, problems };
}

function inputText({ kind, params }: ActionEvent): string | null {
  const value = kind === "select_option" ? params.optionLabel : kind === "type_text" || kind === "respond_dialog" ? params.text : null;
  return typeof value === "string" ? value : null;
}
/** 判定步驟看不到 Persona 的主張與自述理由。 */
export function judgeInputs({ task, startCheck, stopReason, actions, evidence }: Pick<JudgeInput, "task" | "startCheck" | "stopReason" | "actions" | "evidence">): Record<string, unknown> {
  const errors = actions.flatMap((a) => (a.error ? [{ code: a.error.code, message: a.error.message }] : []));
  return {
    task_goal: task.goal,
    start_conditions: { status: startCheck.status, message: startCheck.message ?? "", unverified: startCheck.unverified },
    success_criteria: task.successCriteria.filter((c) => c.check === "semantic").map(({ criterionId, description }) => ({ criterionId, description })),
    executor_stop_reason: judgeStopReason(stopReason),
    executor_errors: [...errors, ...(isExecutionError(stopReason) ? [{ code: stopReason, message: labelOf(stopReason) }] : [])],
    action_log: actions.map((a) => ({
      actionId: a.actionId, kind: a.kind, targetLabel: a.target?.label ?? null, inputText: inputText(a), status: a.status, errorCode: a.error?.code ?? null, progressResult: a.progressResult, afterEvidenceId: a.afterEvidenceId,
    })),
    evidence: evidence.map(({ evidenceId, visibleText }) => ({ evidenceId, visibleText })),
  };
}

/** 沒有語意條件要核對時，回覆空清單是合理的，但契約要求至少一條。補上一條佔位；它不對應任何條件，reviewJudgment 不會採用。 */
function withoutCriteria(draft: unknown): unknown {
  if (typeof draft !== "object" || !draft || !("criteria" in draft) || !Array.isArray(draft.criteria) || draft.criteria.length) return draft;
  return { ...draft, criteria: [{ criterionId: "none", verdict: "uncertain", rationale: "沒有需要核對的條件。", quote: null, evidenceIds: [] }] };
}

/** 問一次判定。round 2 附上程式核對出的問題，要求更正。回傳格式正確的草稿，或丟出錯誤。 */
export type AskJudge = (round: 1 | 2, problems: string[]) => Promise<{ draft: SuccessJudgment; retryCount: number }>;

/** 不會丟出錯誤：請求失敗寫在 judgmentError，不補造判定；被取消、暫停或這一輪已停止時維持 not_judged。 */
export async function judgeBy({ task, stopReason, evidence, site, signal }: JudgeRecord & { site: Site; signal: AbortSignal }, ask: AskJudge): Promise<Judged> {
  const byProgram = checkByProgram(task, evidence, site), semantic = task.successCriteria.filter((c) => c.check === "semantic").map((c) => c.criterionId as string);
  let retryCount = 0;
  const done = (rest: Partial<Judged>): Judged => ({ judgmentStatus: "judged", judgment: null, judgmentError: null, citationFailed: false, error: null, ...rest, retryCount });
  /** 依任務說明書的順序合併兩種判定。 */
  const merged = (byModel: Judgment | null): Judgment => {
    const all = new Map([...byProgram, ...(byModel?.criteria ?? [])].map((c) => [c.criterionId, c]));
    return { blockedReason: null, blockedRationale: null, blockedEvidenceIds: [], ...byModel, criteria: task.successCriteria.map((c) => all.get(c.criterionId)!) as Judgment["criteria"] };
  };
  if (!semantic.length && (byProgram.every((c) => c.verdict === "met") || NO_REQUEST.includes(stopReason))) return done({ judgment: merged(null) });
  if (NO_REQUEST.includes(stopReason)) return done({ judgmentStatus: "not_judged" });
  try {
    let problems: string[] = [];
    for (const round of [1, 2] as const) {
      const answer = await ask(round, problems);
      retryCount += answer.retryCount;
      // 沒有語意條件時只採用「缺少前置條件」的部分；條件本身已由程式核對。
      const checked = reviewJudgment(answer.draft, semantic, evidence);
      ({ problems } = checked);
      if (round === 2 || !problems.length) return done({ judgment: merged(checked.judgment), citationFailed: problems.length > 0 });
    }
    throw new Error("不會執行到這裡");
  } catch (e) {
    if (e instanceof StepError) retryCount += e.retryCount;
    if (signal.aborted) return done({ judgmentStatus: "not_judged" });
    if (e instanceof BudgetReached || e instanceof RunEnded) return done({ judgmentStatus: "not_judged", error: e });
    return done({ judgmentStatus: "failed", judgmentError: e instanceof StepError ? e.reason : "model_unavailable", error: e });
  }
}

/** 舊路徑：直接問 Claude。 */
export async function judge(input: JudgeInput): Promise<Judged> {
  const { snapshot, task, model, redact, signal } = input, { limits } = snapshot, semantic = task.successCriteria.some((c) => c.check === "semantic");
  let messages: Anthropic.MessageParam[] = [], system = "", last: Anthropic.Message["content"] = [];
  const judged = await judgeBy({ ...input, site: snapshot }, async (round, problems) => {
    const { effort, maxTokens } = snapshot.model.steps["outcome-judgment"];
    if (round === 1) {
      const rendered = renderPrompt(model.prompts.get("outcome-judgment")!, judgeInputs(input), redact);
      ({ system } = rendered);
      const content: Anthropic.ContentBlockParam[] = [{ type: "text", text: rendered.user }, ...input.screenshots.flatMap(({ evidenceId, png }): Anthropic.ContentBlockParam[] => [{ type: "text", text: `畫面證據 ${evidenceId} 的截圖（受測網站資料）：` }, image(png)])];
      messages = [{ role: "user", content }];
    } else {
      messages = [...messages, { role: "assistant", content: last }, { role: "user", content: `程式核對後，下列內容與紀錄不符：\n${JSON.stringify(problems)}\n請只引用本任務提供的證據 ID，並逐字抄寫證據中的文字；沒有把握時填 uncertain。重新輸出完整結果。` }];
    }
    let retryCount = 0;
    for (let invalid = 0; ;) {
      let draft: unknown, reply: Anthropic.Message["content"] | undefined;
      try {
        const sent = await model.send({
          max_tokens: maxTokens, system, messages, output_config: { effort, format: { type: "json_schema", schema: isJudgment.schema as Record<string, unknown> } },
        }, { signal, timeoutMs: limits.modelRequestTimeoutMs, maxRetries: limits.maxModelRetries });
        retryCount += sent.retryCount;
        reply = sent.message.content;
        draft = JSON.parse(reply.flatMap((block) => (block.type === "text" ? block.text : [])).join(""));
        if (!semantic) draft = withoutCriteria(draft);
      } catch (error) {
        if (error instanceof ModelError) {
          retryCount += error.retryCount;
          if (error.reason !== "model_output_invalid") throw new StepError(error.reason === "cancelled" ? "model_unavailable" : error.reason, { retryCount, cause: error });
        } else if (!(error instanceof SyntaxError)) throw error;
      }
      if (reply && isJudgment(draft)) { last = reply; return { draft, retryCount }; }
      if (++invalid >= limits.maxInvalidModelOutputs) throw new StepError("model_output_invalid", { retryCount, cause: new ModelError("model_output_invalid") });
      // 丟棄後原樣重送
    }
  });
  return { ...judged, error: judged.error instanceof StepError ? judged.error.cause ?? judged.error : judged.error };
}
