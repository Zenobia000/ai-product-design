/** 送出重做／重新產生後，舊把關點的影響查詢不能再打（後端一律回 409）。 */
import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse, delay } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { renderApp } from "../../test/renderApp";
import { server } from "../../test/server";
import real from "./fixtures/real.json";

/** 後端在送出的回應回來前就會推事件，每個事件都讓整個專案的查詢重讀。 */
let emit = () => {};
class FakeEventSource {
  readyState = 1;
  onopen = null;
  onerror = null;
  private listeners: (() => void)[] = [];
  constructor() { emit = () => this.listeners.forEach((f) => f()); }
  addEventListener(type: string, f: () => void) { if (type === "checkpoint_reopened") this.listeners.push(f); }
  close() {}
}

/** 送出後才進來的影響查詢次數。 */
function backend(previewPath: string, writePath: string, body: object) {
  const seen = { sent: false, late: 0 };
  server.use(
    http.get(previewPath, () => {
      if (!seen.sent) return HttpResponse.json(body);
      seen.late++;
      return HttpResponse.json({ error: { code: "conflict", message: "x" } }, { status: 409 });
    }),
    http.post(writePath, async () => {
      seen.sent = true;
      emit();
      await delay(20);
      emit();
      await delay(20);
      return HttpResponse.json({}, { status: 202 });
    }),
  );
  return seen;
}

describe("重做之後", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("確認重做後不再查舊把關點的 reopen-preview", async () => {
    vi.stubGlobal("EventSource", FakeEventSource);
    const seen = backend("/api/projects/:pid/checkpoints/:cid/reopen-preview", "/api/projects/:pid/checkpoints/:cid/reopen",
      { rerun_stages: [], will_mark_stale: [], estimated_cost_usd: 0, budget: { remaining_usd: 5 }, blocked_reason: null });
    renderApp("/projects/real-select_mvp/discovery/debate");
    await userEvent.click(await screen.findByRole("button", { name: "重做這一步" }));
    const dialog = within(screen.getByRole("dialog"));
    await waitFor(() => expect(dialog.getByRole("button", { name: "確認重做" })).toBeEnabled());
    await userEvent.click(dialog.getByRole("button", { name: "確認重做" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
    emit();
    await delay(20);
    expect(seen.late).toBe(0);
  });

  it("重新產生送出後不再查舊把關點的 regenerate-preview", async () => {
    vi.stubGlobal("EventSource", FakeEventSource);
    const gate = real.gates.select_pain.checkpoints.find((c) => c.kind === "select_pain")!;
    server.use(http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json([{ ...gate, context: { ...gate.context, attempt: 1 } }])));
    const seen = backend("/api/projects/:pid/checkpoints/:cid/regenerate-preview", "/api/projects/:pid/checkpoints/:cid/regenerate",
      { estimated_cost_usd: null, remaining_usd: 5, will_mark_stale: [], blocked_reason: null });
    renderApp("/projects/real-select_pain/discovery/pains");
    await userEvent.click(await screen.findByRole("button", { name: "重新產生痛點" }));
    const dialog = within(screen.getByRole("dialog"));
    await userEvent.type(dialog.getByLabelText(/^要怎麼改？/), "多找學生的意見");
    await userEvent.click(dialog.getByRole("button", { name: "重新產生" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
    expect(seen.late).toBe(0);
  });
});
