import { act, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { expect, test, vi } from "vitest";
import { renderApp } from "../../../test/renderApp";
import { server } from "../../../test/server";
import { testRun } from "../fixtures";

const path = (rid: string) => `/projects/demo-upload/testing/runs/${rid}`;
const RUN = "/api/projects/:pid/testing/runs/:rid";

test("執行中：逐位狀態、AI 自述有標示、可停止（先確認）", async () => {
  let stopped = false;
  server.use(http.post(`${RUN}/stop`, () => { stopped = true; return HttpResponse.json(testRun("run_demo-stopped"), { status: 202 }); }));
  const user = userEvent.setup();
  renderApp(path("run_demo-running"));
  expect(await screen.findByText("範例人設二 正在操作")).toBeInTheDocument();
  expect(screen.getByText("AI 自述：首頁沒有看到預約，先往下找。")).toBeInTheDocument();
  expect(screen.getByText("已完成 1／2")).toBeInTheDocument();
  await user.click(screen.getByRole("button", { name: "停止內測" }));
  expect(stopped).toBe(false);
  await user.click(screen.getAllByRole("button", { name: "停止內測" }).at(-1)!);
  expect(await screen.findByRole("heading", { level: 1, name: "已停止" })).toBeInTheDocument();
});

test("花費到上限是暫停：新上限要大於已花金額，調高後續跑", async () => {
  let body: unknown;
  server.use(http.post(`${RUN}/resume`, async ({ request }) => { body = await request.json(); return HttpResponse.json(testRun("run_demo-running"), { status: 202 }); }));
  const user = userEvent.setup();
  renderApp(path("run_demo-paused"));
  const limit = await screen.findByLabelText("新的上限（US$）");
  expect(screen.getByRole("heading", { level: 1, name: "已暫停" })).toBeInTheDocument();
  expect(screen.queryByText("內測失敗")).not.toBeInTheDocument();
  await user.click(screen.getByRole("button", { name: "調高上限並繼續" }));
  expect(screen.getByText("新上限要大於已花金額")).toBeInTheDocument();
  expect(body).toBeUndefined();
  await user.clear(limit);
  await user.type(limit, "8");
  await user.click(screen.getByRole("button", { name: "調高上限並繼續" }));
  await waitFor(() => expect(body).toEqual({ budget_usd: 8 }));
  expect(await screen.findByRole("button", { name: "停止內測" })).toBeInTheDocument();
});

test("看著它跑完會自動到報告", async () => {
  let done = false;
  server.use(
    http.get(RUN, () => HttpResponse.json({ ...testRun(done ? "run_demo-completed" : "run_demo-running"), id: "run_demo-running" })),
    http.post(`${RUN}/stop`, () => HttpResponse.json(testRun("run_demo-completed"), { status: 202 })),
  );
  const user = userEvent.setup();
  const { router } = renderApp(path("run_demo-running"));
  await user.click(await screen.findByRole("button", { name: "停止內測" }));
  done = true;
  await user.click(screen.getAllByRole("button", { name: "停止內測" }).at(-1)!);
  await waitFor(() => expect(router.state.location.pathname).toBe(`${path("run_demo-running")}/report`));
});

test("開一輪已經跑完的，不會跳走", async () => {
  const { router } = renderApp(path("run_demo-completed"));
  expect(await screen.findByRole("link", { name: "看內測報告" })).toBeInTheDocument();
  expect(router.state.location.pathname).toBe(path("run_demo-completed"));
});

test("停止後仍可看部分結果", async () => {
  renderApp(path("run_demo-stopped"));
  expect(await screen.findByRole("link", { name: "看目前結果" })).toHaveAttribute("href", `${path("run_demo-stopped")}/report`);
});

test("SSE 斷線期間狀態變了，重連後以 GET 的結果為準", async () => {
  let source: FakeEventSource | undefined;
  class FakeEventSource {
    onopen: (() => void) | null = null;
    onerror: (() => void) | null = null;
    constructor() { source = this; }
    addEventListener() {}
    close() {}
  }
  vi.stubGlobal("EventSource", FakeEventSource);
  let rid: "run_demo-running" | "run_demo-stopped" = "run_demo-running";
  server.use(http.get(RUN, () => HttpResponse.json({ ...testRun(rid), id: "run_demo-running" })));
  renderApp(path("run_demo-running"));
  expect(await screen.findByRole("button", { name: "停止內測" })).toBeInTheDocument();

  act(() => source!.onerror!());
  expect(screen.getByText("進度暫時無法更新，正在重新連線")).toBeInTheDocument();
  rid = "run_demo-stopped";
  expect(screen.getByRole("button", { name: "停止內測" })).toBeInTheDocument(); // 斷線中保留最後畫面

  act(() => source!.onopen!());
  expect(await screen.findByRole("heading", { level: 1, name: "已停止" })).toBeInTheDocument();
  expect(screen.queryByText("進度暫時無法更新，正在重新連線")).not.toBeInTheDocument();
  vi.unstubAllGlobals();
});
