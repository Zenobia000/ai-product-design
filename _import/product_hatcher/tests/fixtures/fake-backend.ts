// 假的 backend：只有 /internal/agent-steps/*，並照契約 §3.3 處理重送、跳號、停止與花費上限。
import { createServer, type IncomingMessage, type ServerResponse } from "node:http";
import type { AddressInfo } from "node:net";
import { validator } from "../../src/shared/contracts.ts";
import type { DecideRequest, JudgeRequest } from "../../src/shared/generated/internal.schema.d.ts";
import { TOKENS } from "./tokens.ts";

type Tool = { name: string; input: object };
type Reply = Tool | { error: string; status?: number } | "drop" | "hang";
export type Script = {
  decide: (request: DecideRequest, calls: number) => Reply | Promise<Reply>;
  /** 不填：每個成功條件都判為達成。 */
  judge?: (request: JudgeRequest) => object;
};
const format = (name: string) => validator(`internal.schema.json#/$defs/${name}`);
const valid = { decide: format("decideRequest"), judge: format("judgeRequest") };

export async function fakeBackend(script: Script, port = 0) {
  const seen: { path: string; body: DecideRequest | JudgeRequest }[] = [], problems: string[] = [], answers = new Map<string, { body: string; reply: string }>(), closed: string[] = [];
  let charged = 0;
  async function answer(request: IncomingMessage, response: ServerResponse): Promise<void> {
    const chunks: Buffer[] = [];
    for await (const chunk of request) chunks.push(chunk as Buffer);
    const send = (status: number, value: object | string) => { response.writeHead(status, { "content-type": "application/json" }).end(typeof value === "string" ? value : JSON.stringify(value)); };
    const fail = (status: number, code: string) => send(status, { error: { code, message: "測試用的失敗。", retryable: false, modelTurns: 0, retryCount: 0 } });
    if (request.headers["x-internal-token"] !== TOKENS.UXT_BACKEND_TOKEN || request.headers.origin) return fail(401, "unauthorized");
    const path = (request.url ?? "").replace("/internal/agent-steps/", "") as "decide" | "judge", text = Buffer.concat(chunks).toString("utf8"), body = JSON.parse(text) as DecideRequest & JudgeRequest;
    seen.push({ path, body });
    if (!valid[path]?.(body)) { problems.push(`${path} 格式不符：${JSON.stringify(valid[path]?.errors?.slice(0, 3))}`); return fail(422, "validation_failed"); }
    const step = path === "decide" ? body.turn : body.round, key = `${path}:${body.attemptId}:${step}`, known = answers.get(key);
    if (known) return known.body === text ? send(200, known.reply) : fail(409, "turn_conflict");
    if (step > 1 && !answers.has(`${path}:${body.attemptId}:${step - 1}`)) return fail(409, "turn_out_of_order");
    if (path === "decide") {
      response.on("close", () => { if (!response.writableFinished) closed.push(key); });
      const reply = await script.decide(body, seen.length);
      if (reply === "hang") return;
      if (reply === "drop") { request.socket.destroy(); return; }
      if ("error" in reply) return fail(reply.status ?? 502, reply.error);
      charged++;
      const done = JSON.stringify({ toolCall: reply, modelTurns: 1, retryCount: 0 });
      answers.set(key, { body: text, reply: done });
      return send(200, done);
    }
    const evidenceIds = body.screenshots?.slice(-1).map((s) => s.evidenceId) ?? [];
    const judgment = script.judge?.(body) ?? { criteria: (body.input?.success_criteria ?? []).map((c) => ({ criterionId: c.criterionId, verdict: "met", rationale: "畫面上看得到。", quote: null, evidenceIds })), blockedReason: null, blockedRationale: null, blockedEvidenceIds: [] };
    const done = JSON.stringify({ judgment, retryCount: 0 });
    answers.set(key, { body: text, reply: done });
    return send(200, done);
  }
  const start = async (at: number) => {
    const server = createServer((request, response) => { answer(request, response).catch((error: unknown) => { problems.push(String(error)); response.destroy(); }); });
    await new Promise<void>((done, reject) => { server.once("error", reject).listen(at, "127.0.0.1", done); });
    return server;
  };
  let server = await start(port);
  const at = (server.address() as AddressInfo).port;
  const stop = () => new Promise<void>((done) => { server.close(() => done()); server.closeAllConnections(); });
  return {
    url: `http://127.0.0.1:${at}`, seen, problems, closed, get charged() { return charged; }, stop,
    /** 重新啟動；存好的答案還在，和真的 backend 一樣。 */
    async restart() { server = await start(at); },
  };
}
export type FakeBackend = Awaited<ReturnType<typeof fakeBackend>>;
