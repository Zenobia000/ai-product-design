// 內部 API：測試的建立、查詢、停止、續跑、證據，以及開一次起始頁（backend → tester，契約 §3.1）。
import type { FastifyPluginAsync } from "fastify";
import type { CreateRunRequest, ObserveRequest } from "../../shared/generated/internal.schema.d.ts";
import { fits } from "../internal/archive.ts";
import { InternalError, sendInternalError } from "../internal/errors.ts";
import type { InternalServices } from "../internal/index.ts";
import { sendEvents, whenGone } from "./events.ts";

const format = (name: string) => ({ $ref: `internal.schema.json#/$defs/${name}` });
type Run = { Params: { runId: string } };
type Item = { Params: { runId: string; evidenceId: string } };

export const internalRunRoutes: FastifyPluginAsync<{ services: InternalServices }> = async (app, { services: { runs, observe } }) => {
  app.setErrorHandler(sendInternalError);
  app.addHook("preClose", () => runs.close());
  // backend 對沒有內容的請求（停止、續跑）也帶 JSON 標頭；預設會當成壞掉的 JSON。需要內容的端點仍由格式檢查擋下。
  const parse = app.getDefaultJsonParser("error", "error");
  app.removeContentTypeParser("application/json");
  app.addContentTypeParser("application/json", { parseAs: "string" }, (request, body, done) => { if (body === "") done(null, undefined); else void parse(request, body as string, done); });
  const view = { schema: { response: { 200: format("runView") } } };

  app.post<{ Body: CreateRunRequest }>("/runs", { schema: { body: format("createRunRequest"), response: { 200: format("runView") } } }, (request) => runs.create(request.body));
  app.get<Run>("/runs/:runId", view, (request) => runs.get(request.params.runId));
  app.post<Run>("/runs/:runId/stop", view, (request) => runs.stop(request.params.runId));
  app.post<Run>("/runs/:runId/resume", view, (request) => runs.resume(request.params.runId));
  app.get<Run>("/runs/:runId/result", { schema: { response: { 200: format("runResult") } } }, async (request) => {
    const result = await runs.result(request.params.runId);
    if (!fits(result)) throw new InternalError("result_too_large");
    return result;
  });
  app.get<Run>("/runs/:runId/events", { exposeHeadRoute: false }, (request, reply) => sendEvents(request, reply, (...args) => runs.follow(request.params.runId, ...args)));
  app.get<Item>("/runs/:runId/evidence/:evidenceId", { schema: { response: { 200: { $ref: "evidence.schema.json" } } } }, (request) => runs.evidence(request.params.runId, request.params.evidenceId));
  app.get<Item>("/runs/:runId/evidence/:evidenceId/image", async (request, reply) => reply.type("image/png").header("x-content-type-options", "nosniff").send(await runs.image(request.params.runId, request.params.evidenceId)));

  app.post<{ Body: ObserveRequest }>("/observe", { schema: { body: format("observeRequest"), response: { 200: format("observeResponse") } } }, (request, reply) => observe(request.body, whenGone(reply)));
};
