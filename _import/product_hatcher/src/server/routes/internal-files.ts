// 內部 API：上傳的網站能不能讓 AI 直接改、把修改套在副本（backend → tester，契約 §3.1）。
import type { FastifyPluginAsync } from "fastify";
import type { ApplyRequest, InspectRequest } from "../../shared/generated/internal.schema.d.ts";
import { withinLimit } from "../internal/apply.ts";
import { BODY_LIMIT, readArchive } from "../internal/archive.ts";
import { InternalError, sendInternalError } from "../internal/errors.ts";
import type { InternalServices } from "../internal/index.ts";
import { decodeText, isBundledOutput, isFrameworkSource, type SupportReason } from "../revision/inspect.ts";
import { whenGone } from "./events.ts";

const format = (name: string) => ({ $ref: `internal.schema.json#/$defs/${name}` });

export const internalFileRoutes: FastifyPluginAsync<{ services: InternalServices }> = async (app, { services }) => {
  app.setErrorHandler(sendInternalError);

  app.post<{ Body: InspectRequest }>("/files/inspect", {
    bodyLimit: BODY_LIMIT, schema: { body: format("inspectRequest"), response: { 200: format("inspectResponse") } },
  }, async (request) => {
    // 判斷只需要 HTML 與 JavaScript 的內容。
    const { paths, files } = readArchive(request.body.archive, (path) => /\.(html?|m?js)$/i.test(path)), { entryHtml } = request.body;
    if (!paths.includes(entryHtml)) throw new InternalError("validation_failed");
    const texts = new Map([...files].flatMap(([path, data]) => { const text = decodeText(data); return text === null ? [] : [[path, text] as const]; }));
    const reasons: SupportReason[] = paths.some(isFrameworkSource) ? ["framework_source"]
      : isBundledOutput(entryHtml, texts, new Set(paths)) ? ["bundled_output"] : [];
    return { support: { status: reasons.length ? "unsupported" : "supported", reasons } };
  });

  app.post<{ Body: ApplyRequest }>("/files/apply", {
    bodyLimit: BODY_LIMIT, schema: { body: format("applyRequest"), response: { 200: format("applyResponse") } },
  }, async (request, reply) => withinLimit(await services.apply(request.body, whenGone(reply)), BODY_LIMIT));
};
