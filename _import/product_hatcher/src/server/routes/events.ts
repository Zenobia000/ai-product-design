// 進度事件的連線（SSE）；/api/v1 與 /internal 共用。
import type { FastifyReply, FastifyRequest } from "fastify";
import type { RunEvent } from "../../shared/generated/run-event.schema.d.ts";
import { ApiError } from "../errors.ts";
import { frame } from "../runs/index.ts";

/** 沒有新事件時也定期送出一行註解，連線才不會被當成閒置而中斷。 */
const HEARTBEAT_MS = 15_000;
type Follow = (after: number, deliver: (event: RunEvent) => void, onEnd: () => void) => Promise<() => void>;

function sequence(value: string): number {
  if (!/^\d{1,15}$/.test(value)) throw new ApiError("validation_failed", { details: [{ path: "/after", message: "必須是 0 以上的整數。" }] });
  return Number(value);
}

/** 對方斷線時取消：沒有人等結果了，就不留著瀏覽器。 */
export function whenGone(reply: FastifyReply): AbortSignal {
  const gone = new AbortController();
  reply.raw.on("close", () => { if (!reply.raw.writableFinished) gone.abort(); });
  return gone.signal;
}

export async function sendEvents(request: FastifyRequest, reply: FastifyReply, follow: Follow): Promise<FastifyReply | undefined> {
  const { raw } = reply, resume = request.headers["last-event-id"], after = sequence(String(resume || ((request.query as { after?: string | string[] }).after ?? "0")));
  let started = false, gone = false, waiting = "";
  const deliver = (event: RunEvent) => { if (started) raw.write(frame(event)); else waiting += frame(event); };
  const cancel = await follow(after, deliver, () => { gone = true; if (started) raw.end(); });
  if (raw.destroyed) { cancel(); return reply.hijack(); }
  reply.hijack();
  raw.writeHead(200, { "content-type": "text/event-stream; charset=utf-8", "cache-control": "no-store", "x-content-type-options": "nosniff", connection: "keep-alive" });
  raw.write(`:\n\n${waiting}`);
  started = true;
  // 已經結束的一輪：補送完就關閉。
  if (gone) { cancel(); raw.end(); return; }
  const timer = setInterval(() => raw.write(":\n\n"), HEARTBEAT_MS);
  raw.on("close", () => { clearInterval(timer); cancel(); });
  return;
}
