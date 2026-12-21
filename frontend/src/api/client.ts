/** API client（docs/12_frontend_architecture.md §3.3）。
 *  一個 openapi-fetch 實例、同源（開發時 Vite proxy 轉給後端），三個中介層：
 *  1. 帳號：每個請求加 X-Demo-User。
 *  2. 冪等鍵：建立新物件的 POST 必須帶 Idempotency-Key。鍵由表單開啟時產生、存在表單狀態
 *     （useIdempotencyKey），重試沿用同一把；中介層只檢查有沒有帶，不自行產生——自行產生會讓
 *     重試變成兩筆。
 *  3. 錯誤正規化：非 2xx 轉成 ApiError 丟出，呼叫端只處理一種錯誤。 */
import createClient, { type Middleware } from "openapi-fetch";
import type { paths } from "./schema.gen";
import { ApiError, networkError, toApiError } from "./errors";

let currentAccount: string | null = null;

/** AccountProvider 切換帳號時呼叫。 */
export function setApiAccount(userId: string | null): void {
  currentAccount = userId;
}

/** 需要建立層冪等鍵的 POST（ADR-004 規則 6）。執行類（run、resume）不在此列。 */
const CREATE_PATHS = [
  /^\/api\/v1\/projects$/,
  /^\/api\/v1\/projects\/[^/]+\/objects$/,
  /^\/api\/v1\/projects\/[^/]+\/test-plans$/,
  /^\/api\/v1\/projects\/[^/]+\/evidence$/,
  /^\/api\/v1\/projects\/[^/]+\/issues\/[^/]+\/judgments$/,
  /^\/api\/v1\/projects\/[^/]+\/issues\/[^/]+\/proposals$/,
  /^\/api\/v1\/projects\/[^/]+\/proposals\/[^/]+\/approval$/,
];
// 連結證據（evidence-links）是寫既有物件的新版本，靠 expected_prev_version 防衝突，不帶冪等鍵（ADR-004 寫入層）。

export const accountMiddleware: Middleware = {
  onRequest({ request }) {
    if (currentAccount) request.headers.set("X-Demo-User", currentAccount);
    return request;
  },
};

export const idempotencyMiddleware: Middleware = {
  onRequest({ request }) {
    if (request.method !== "POST") return request;
    const path = new URL(request.url, "http://local").pathname;
    if (CREATE_PATHS.some((re) => re.test(path)) && !request.headers.get("Idempotency-Key")) {
      throw new ApiError(0, "client_missing_idempotency_key", "前端未帶 Idempotency-Key（程式錯誤）");
    }
    return request;
  },
};

export const errorMiddleware: Middleware = {
  async onResponse({ response }) {
    if (!response.ok) throw await toApiError(response);
    return response;
  },
  onError({ error }) {
    if (error instanceof ApiError) return error;
    return networkError(error);
  },
};

export function makeClient(baseUrl = typeof window !== "undefined" ? window.location.origin : "") {
  // fetch 於呼叫時才取 globalThis.fetch：測試的 MSW、瀏覽器擴充都在載入後才替換 fetch
  const c = createClient<paths>({ baseUrl, fetch: (req: Request) => globalThis.fetch(req) });
  c.use(accountMiddleware, idempotencyMiddleware, errorMiddleware);
  return c;
}

export const api = makeClient();

/** 尚未出現在 OpenAPI 的端點（例如提議中的 GET …/rounds）用這個呼叫；中介層相同。
 *  端點上線並重產型別後改回 api，刪掉呼叫處的 TODO(gen)。 */
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export const untypedApi = api as unknown as ReturnType<typeof createClient<any>>;

/** 產生一把冪等鍵。測試環境沒有 crypto.randomUUID 時退回亂數字串。 */
export function newIdempotencyKey(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) return crypto.randomUUID();
  return `k-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}
