/** 唯一的 HTTP 出口。錯誤格式：{"detail": ..., "code": "..."}（契約 §2）。 */
export class ApiFailure extends Error {
  readonly status: number;
  readonly code: string | undefined;
  /** 錯誤另附的欄位（例如 run_active 的專案與輪次）。 */
  readonly detail: Record<string, unknown>;
  constructor(status: number, code: string | undefined, message: string, detail: Record<string, unknown> = {}) {
    super(message);
    this.detail = detail;
    this.name = "ApiFailure";
    this.status = status;
    this.code = code;
  }
}

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const json = typeof init?.body === "string";
  const response = await fetch(`/api${path}`, { ...init, headers: { ...(json && { "content-type": "application/json" }), ...init?.headers } });
  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as { detail?: unknown; code?: string } | null;
    const detail = body?.detail as string | { code?: string; message?: string; [key: string]: unknown } | undefined;
    const code = body?.code ?? (typeof detail === "object" ? detail?.code : undefined);
    const message = typeof detail === "string" ? detail : (detail?.message ?? response.statusText);
    throw new ApiFailure(response.status, code, message, typeof detail === "object" ? detail : undefined);
  }
  return (response.status === 204 ? undefined : await response.json()) as T;
}

export const post = <T>(path: string, body?: unknown) => api<T>(path, { method: "POST", ...(body !== undefined && { body: JSON.stringify(body) }) });
export const put = <T>(path: string, body: unknown) => api<T>(path, { method: "PUT", body: JSON.stringify(body) });
