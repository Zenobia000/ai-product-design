/** 真後端（假模型）的回應，用 e2e-real/capture.py＋bundle.py 產生。專案 id `real-<把關點種類>` 停在那個把關點。 */
import { http, HttpResponse, type JsonBodyType } from "msw";
import real from "./real.json";

export const REAL_GATES = Object.keys(real.gates) as (keyof typeof real.gates)[];
const gateOf = (pid: unknown) => real.gates[String(pid).replace(/^real-/, "") as keyof typeof real.gates];

/** 不是 real- 開頭就回 undefined，交給後面的手寫樣本。 */
const read = (path: string, pick: (g: NonNullable<ReturnType<typeof gateOf>>, pid: string) => unknown) =>
  http.get(`/api/projects/:pid${path}`, ({ params }) => {
    const pid = String(params.pid);
    const gate = pid.startsWith("real-") ? gateOf(pid) : undefined;
    return gate ? HttpResponse.json(pick(gate, pid) as JsonBodyType) : undefined;
  });

export const realHandlers = [
  read("", (g, id) => ({ ...g.snapshot, id })),
  read("/messages", (g) => g.messages),
  read("/checkpoints", (g) => g.checkpoints),
  read("/artifacts", (g) => g.artifacts),
  read("/usage", (g) => g.usage),
  read("/tasks", (g) => g.tasks),
  read("/concept", (g) => g.concept),
  read("/real-evidence", (g) => g.evidence),
  read("/poc/controls", (g) => g.controls),
  http.get("/api/projects/:pid/artifacts/:type", ({ params }) => {
    const artifact = String(params.pid).startsWith("real-") ? real.artifacts[String(params.type) as keyof typeof real.artifacts] : undefined;
    return artifact ? HttpResponse.json(artifact as JsonBodyType) : undefined;
  }),
];
