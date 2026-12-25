// 任務迴圈問 AI 的唯一接口。迴圈不知道答案來自哪裡，也不處理重送與格式錯誤。
import type { ExecutionErrorReason } from "../../shared/generated/common.schema.d.ts";
import type { ToolResult } from "../../shared/generated/observation.schema.d.ts";
import type { JudgeRecord, Judged } from "./judge.ts";
import type { Redact } from "./prompt.ts";
import type { Decision } from "./talk.ts";

/** 上一個決定的結果；第一次是 null。 */
export type Previous = { result: ToolResult; screenshot: Buffer | null } | null;
export type Answer = {
  /** null：turnsLeft 用完了仍沒有可用的回覆。 */
  decision: Decision | null;
  /** 這次用掉幾個模型回合，含被丟棄的回覆。 */
  modelTurns: number; retryCount: number;
};
export type Steps = {
  /** 失敗時丟出 StepError、BudgetReached 或 RunEnded；被 signal 中斷時丟什麼都可以。 */
  decide(previous: Previous, options: { signal: AbortSignal; redact: Redact; turnsLeft: number }): Promise<Answer>;
  /** 不丟出錯誤，寫在 judgmentError 與 error。 */
  judge(record: JudgeRecord & { redact: Redact; signal: AbortSignal }): Promise<Judged>;
};

/** 拿不到決定或判定。cause 是原始錯誤，只供本機日誌。 */
export class StepError extends Error {
  readonly reason: ExecutionErrorReason;
  readonly retryCount: number;
  readonly modelTurns: number;
  /** 不論原因碼，這一輪都不能繼續（例如 token 設定錯誤）。 */
  readonly endsRun: boolean;
  /** backend 回的錯誤碼；寫進日誌。 */
  readonly code: string | undefined;
  constructor(reason: ExecutionErrorReason, { retryCount = 0, modelTurns = 0, endsRun = false, code, cause }: { retryCount?: number; modelTurns?: number; endsRun?: boolean; code?: string; cause?: unknown } = {}) {
    super(reason, { cause });
    this.name = "StepError";
    this.reason = reason;
    this.retryCount = retryCount;
    this.modelTurns = modelTurns;
    this.endsRun = endsRun;
    this.code = code;
  }
}
/** 這一輪的花費已到上限：暫停，不算錯誤。 */
export class BudgetReached extends Error { constructor() { super("budget_exceeded"); this.name = "BudgetReached"; } }
/** backend 說這一輪已經停止或結束。 */
export class RunEnded extends Error { constructor() { super("run_not_active"); this.name = "RunEnded"; } }
