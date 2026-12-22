/** 錯誤正規化（docs/12_frontend_architecture.md §3.3、CORE 草案 §4）。
 *  後端錯誤格式：{ error: { type, code, message, param, request_id } }。 */
export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly param: string[];
  readonly requestId?: string;

  constructor(status: number, code: string, message: string, param: string[] = [], requestId?: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.param = param;
    this.requestId = requestId;
  }

  /** 他案或不存在：後端刻意回同一個 404（PLAN 草案 A9），畫面一律顯示「找不到或無權限」。 */
  get isNoAccess(): boolean {
    return this.status === 404 || this.status === 403 || this.code === "not_found";
  }

  get isConflict(): boolean {
    return this.status === 409;
  }
}

export async function toApiError(response: Response): Promise<ApiError> {
  let body: unknown = null;
  try {
    body = await response.clone().json();
  } catch {
    /* 非 JSON（例如代理錯誤）：用狀態碼描述 */
  }
  const err = (body as { error?: Record<string, unknown> } | null)?.error;
  if (err && typeof err === "object") {
    return new ApiError(
      response.status,
      String(err.code ?? "unknown"),
      String(err.message ?? "發生錯誤"),
      Array.isArray(err.param) ? err.param.map(String) : [],
      err.request_id ? String(err.request_id) : undefined,
    );
  }
  const message = response.status >= 500 ? "伺服器暫時無法處理" : `請求失敗（${response.status}）`;
  return new ApiError(response.status, response.status >= 500 ? "server_error" : "http_error", message);
}

/** 網路中斷（fetch 本身失敗）也轉成 ApiError，畫面只需處理一種錯誤。 */
export function networkError(cause: unknown): ApiError {
  const e = new ApiError(0, "network_error", "無法連線");
  (e as { cause?: unknown }).cause = cause;
  return e;
}
