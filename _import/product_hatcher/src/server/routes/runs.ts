// 測試的建立、停止、查詢與進度事件。
import type { CreateRunRequest } from "../../shared/generated/api.schema.d.ts";
import type { Routes } from "../app.ts";
import { safeError } from "../errors.ts";
import { runsFor } from "../runs/index.ts";
import { sendEvents } from "./events.ts";

const api = (name: string) => ({ $ref: `api.schema.json#/$defs/${name}` });
type Params = { runId: string };
export const runRoutes: Routes = async (app, options) => {
  const runs = runsFor(options, (error, runId) => app.log.error({ runId, err: safeError(error instanceof Error ? error : new Error("unknown")) }, "run problem"));
  app.addHook("preClose", () => runs.close()); // 早於其他模組：測試停下之後才關閉預覽、分析與儲存

  app.get<{ Params: { projectId: string } }>("/projects/:projectId/runs", { schema: { response: { 200: api("runList") } } }, (request) => runs.listRuns(request.params.projectId));
  app.post<{ Body: CreateRunRequest }>("/runs", { schema: { body: api("createRunRequest"), response: { 201: api("runView") } } }, async (request, reply) =>
    reply.status(201).send(await runs.createRun(request.body)));
  app.get<{ Params: Params }>("/runs/:runId", { schema: { response: { 200: api("runView") } } }, (request) => runs.getRun(request.params.runId));
  app.post<{ Params: Params }>("/runs/:runId/stop", { schema: { response: { 202: api("runView") } } }, async (request, reply) => reply.status(202).send(await runs.stopRun(request.params.runId)));

  app.get<{ Params: Params }>("/runs/:runId/events", { exposeHeadRoute: false }, (request, reply) => sendEvents(request, reply, (...args) => runs.follow(request.params.runId, ...args)));
};
