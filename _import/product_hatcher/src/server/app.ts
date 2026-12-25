import { createHash, randomUUID, timingSafeEqual } from "node:crypto";
import { existsSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import fastifyStatic from "@fastify/static";
import Fastify, { LogController, type FastifyError, type FastifyInstance, type FastifyPluginAsync } from "fastify";
import { validator } from "../shared/contracts.ts";
import type { Config } from "./config.ts";
import { createModel, type Model } from "./model/index.ts";
import { createSecrets, type Secrets } from "./secrets/index.ts";
import { openStorage, recoverRuns, type Storage } from "./storage/index.ts";
import { ApiError, safeError, sendError } from "./errors.ts";
import { changeRoutes } from "./routes/changes.ts";
import { sendInternalError } from "./internal/errors.ts";
import { createInternal } from "./internal/index.ts";
import type { InternalRunsOptions } from "./internal/runs.ts";
import { internalFileRoutes } from "./routes/internal-files.ts";
import { internalRunRoutes } from "./routes/internal-runs.ts";
import { personaSetRoutes } from "./routes/persona-set.ts";
import { projectRoutes } from "./routes/projects.ts";
import { reportRoutes } from "./routes/reports.ts";
import { runRoutes } from "./routes/runs.ts";
import { settingsRoutes } from "./routes/settings.ts";
import { taskSpecRoutes } from "./routes/task-spec.ts";

const API = "/api/v1", HEALTH = "/health";
const WEB_ROOT = fileURLToPath(new URL("../../dist/web/", import.meta.url));

/** 每個路由檔都收到同一組服務。 */
export type RouteOptions = { config: Config; storage: Storage; secrets: Secrets; model: Model };
export type Routes = FastifyPluginAsync<RouteOptions>;

type AppOptions = { config: Config; logStream?: { write(line: string): void }; webRoot?: string; /** 只有測試會換成假的瀏覽器。 */ openBrowser?: InternalRunsOptions["openBrowser"] };

/** 鎖定資料夾、復原上次中斷的測試，再建立服務；app.close() 會寫完資料並放開鎖。 */
export async function buildApp(options: AppOptions): Promise<FastifyInstance> {
  const storage = await openStorage(options.config.dataDir);
  try { return await createApp(options, storage); } catch (error) { await storage.close(); throw error; }
}

async function createApp({ config, logStream, webRoot = WEB_ROOT, openBrowser }: AppOptions, storage: Storage): Promise<FastifyInstance> {
  const app = Fastify({
    // 日誌不記網址、標頭、內容或錯誤訊息，這些都可能含使用者資料。
    logger: logStream ? { level: "info", stream: logStream, serializers: { err: safeError } } : false,
    logController: new LogController({ disableRequestLogging: true, requestIdLogLabel: "requestId" }),
    genReqId: () => `req_${randomUUID()}`,
    forceCloseConnections: true, // 進度連線會一直開著，關閉產品時不等它
  });

  app.addHook("onClose", () => storage.close());
  const recovery = await recoverRuns(storage);
  if (recovery.recovered.length) app.log.info({ runIds: recovery.recovered }, "interrupted runs recovered");
  for (const { runId, error } of recovery.failed) app.log.error({ runId, err: error }, "run recovery failed");
  const secrets = createSecrets(config.secretsDir);
  const model = createModel({ modelId: config.modelId, baseURL: config.modelBaseUrl, secrets });

  // 路由的 schema 直接寫契約參照，例如 { body: { $ref: "api.schema.json#/$defs/setApiKeyRequest" } }；
  // 請求與回應都用同一份契約驗證，回應不符就視為內部錯誤，不送出。
  app.setValidatorCompiler<{ $ref: string }>(({ schema }) => validator(schema.$ref));
  app.setSerializerCompiler<{ $ref: string }>(({ schema }) => {
    const validate = validator(schema.$ref);
    return (data) => {
      if (!validate(data)) throw new Error("回應不符合契約");
      return JSON.stringify(data);
    };
  });

  // 有網頁檔時，不存在的 /internal 路徑會先被靜態檔路由接走，所以在這裡依路徑決定錯誤格式。
  app.setErrorHandler((error: FastifyError, request, reply) => (/^\/internal(\/|\?|$)/.test(request.url) ? sendInternalError : sendError)(error, request, reply));

  // 擋下其他網站借使用者的瀏覽器操作本工具（DNS rebinding、CSRF）。首頁與靜態檔也檢查 Host。
  const hosts = config.allowedHosts.map((name) => (name.includes(":") ? name : `${name}:${config.port}`));
  const digest = (text: string) => createHash("sha256").update(text).digest(), expected = digest(config.internalToken);
  app.addHook("onRequest", async (request, reply) => {
    const { host, origin } = request.headers;
    if (!host || !hosts.includes(host.toLowerCase())) throw new ApiError("request_not_allowed");
    if (request.routeOptions.url === HEALTH) return;
    // 標頭可以偽造，只有 token 能證明是誰在呼叫。先算雜湊再比對，時間不會透露長度或內容。
    const given = request.headers["x-internal-token"];
    if (typeof given !== "string" || !timingSafeEqual(digest(given), expected))
      return reply.status(401).type("application/json; charset=utf-8").serializer(JSON.stringify).send({ error: { code: "unauthorized", message: "缺少或不正確的 X-Internal-Token。", retryable: false } });
    // 內部 API 只給 backend 呼叫；帶 Origin 代表是從瀏覽器裡的網頁送來的。
    if (origin !== undefined && [request.url, request.routeOptions.url ?? ""].some((x) => /^\/internal(\/|\?|$)/.test(x))) throw new ApiError("request_not_allowed");
    // 內部 API 靠 token，呼叫端是 backend，沒有 Origin；看比對到的路由，其他路由不能靠網址寫法跳過下面的檢查。
    if (origin === undefined && request.routeOptions.url?.startsWith("/internal/")) return;
    if (request.method === "GET" || request.method === "HEAD") return;
    if (origin !== `http://${host}` || request.headers["x-uxt-request"] !== "1") throw new ApiError("request_not_allowed");
  });

  app.get(HEALTH, async () => ({ ok: true }));

  app.addHook("onResponse", async (request, reply) => {
    request.log.info({ method: request.method, route: request.routeOptions.url ?? null, statusCode: reply.statusCode }, "request");
  });

  await app.register(async (api) => {
    for (const routes of [settingsRoutes, projectRoutes, personaSetRoutes, taskSpecRoutes, runRoutes, reportRoutes, changeRoutes])
      await api.register(routes, { config, storage, secrets, model });
  }, { prefix: API });
  const services = createInternal({ config, storage, unrecovered: recovery.failed.map((f) => f.runId), ...(openBrowser && { openBrowser }), onError: (error, runId) => {
    // 實際的錯誤碼只寫在日誌；對外一律是 internal_error（契約 §3.3）。
    const code = error instanceof Error && "code" in error && typeof error.code === "string" ? error.code : null;
    app.log.error({ runId, code, err: safeError(error instanceof Error ? error : new Error("unknown")) }, "run problem");
  } });
  await app.register(internalRunRoutes, { prefix: "/internal", services });
  await app.register(internalFileRoutes, { prefix: "/internal", services });

  const hasWeb = existsSync(join(webRoot, "index.html"));
  if (hasWeb) await app.register(fastifyStatic, { root: webRoot });
  app.setNotFoundHandler((request, reply) => {
    // 重新整理前端頁面時一律回首頁；API 與檔案不存在則照實回錯誤。
    const path = request.url.split("?")[0] ?? "";
    if (hasWeb && request.method === "GET" && !/^\/(api|internal)(\/|$)/.test(path) && !path.includes(".")) return reply.sendFile("index.html");
    throw new ApiError("not_found");
  });
  return app;
}
