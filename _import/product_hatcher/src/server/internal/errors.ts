// /internal 的錯誤格式：{error:{code,message,retryable}}，和 /api/v1 不同（MVP 契約 §3）。訊息不含網址、內容、金鑰或堆疊。
import type { FastifyError, FastifyReply, FastifyRequest } from "fastify";
import { ApiError, safeError } from "../errors.ts";
import { StorageDataError } from "../storage/index.ts";

const CODES = {
  unauthorized: [401, "不接受這個請求。"],
  validation_failed: [422, "請求內容不符合格式。"],
  not_found: [404, "找不到這筆資料。"],
  run_conflict: [409, "這個編號已經用在另一輪內容不同的測試。"],
  run_already_active: [409, "已有另一輪測試在執行。"],
  run_not_active: [409, "這一輪已經結束，或目前不能這樣操作。"],
  run_not_finished: [409, "這一輪還在執行。"],
  site_unreachable: [502, "無法開啟受測的頁面。"],
  browser_crashed: [502, "測試用的瀏覽器中途關閉。"],
  source_unsupported: [422, "不支援這種原始碼。"],
  result_too_large: [422, "修改後的網站太大，無法傳回結果。"],
  storage_failed: [500, "無法保存畫面或紀錄。"],
  internal_error: [500, "測試程式發生問題，請再試一次。"],
} as const satisfies Record<string, readonly [number, string]>;
export type InternalCode = keyof typeof CODES;
const RETRYABLE: readonly InternalCode[] = ["site_unreachable", "browser_crashed", "storage_failed"];

export class InternalError extends Error {
  readonly code: InternalCode;
  constructor(code: InternalCode, cause?: unknown) { super(code, { cause }); this.name = "InternalError"; this.code = code; }
}

function codeOf(error: FastifyError | ApiError | InternalError | Error): InternalCode {
  if (error instanceof InternalError) return error.code;
  if (error instanceof StorageDataError) return "storage_failed";
  if (error instanceof ApiError) return error.code === "request_not_allowed" ? "unauthorized" : error.code in CODES ? error.code as InternalCode : "internal_error";
  // 格式不符、JSON 壞掉、內容太大，都是請求本身的問題。
  return ("validation" in error && error.validation) || ("statusCode" in error && (error.statusCode ?? 500) < 500) ? "validation_failed" : "internal_error";
}

export function sendInternalError(error: FastifyError | ApiError | InternalError, request: FastifyRequest, reply: FastifyReply): FastifyReply {
  const code = codeOf(error), [known, message] = CODES[code], status = error instanceof ApiError && error.code === "request_not_allowed" ? 403 : known;
  if (status >= 500) request.log.error({ code, err: safeError(error) }, "request failed");
  else request.log.info({ code }, "request failed");
  return reply.status(status).type("application/json; charset=utf-8").serializer(JSON.stringify).send({ error: { code, message, retryable: RETRYABLE.includes(code) } });
}
