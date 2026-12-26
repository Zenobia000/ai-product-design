/** 循環與結案的完整路徑。 */
import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { expect, test } from "vitest";
import { renderApp } from "../../test/renderApp";
import { server } from "../../test/server";
import { proposalSet, revision } from "./fixtures";

const API = "/api/projects/:pid/iteration";

test("改版途中要決定：依把關點種類到對的頁，送出後回改版頁", async () => {
  let decided = false;
  server.use(
    http.get(`${API}/revisions`, () => HttpResponse.json([
      { ...revision(decided ? "running" : "needs_decision"), checkpoint_id: "cp_9f3a1c" },
    ])),
    http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json([
      { id: "cp_9f3a1c", kind: "select_mvp", status: decided ? "decided" : "pending", question: "要做哪些？", options: [{ id: "o1", label: "線上預約" }] },
    ])),
    http.post("/api/projects/:pid/checkpoints/:cid/decision", () => { decided = true; return HttpResponse.json({}, { status: 202 }); }),
  );
  const user = userEvent.setup();
  const { router } = renderApp("/projects/demo-upload/iteration/revising");
  await user.click(await screen.findByRole("button", { name: "前往決定" }));
  await waitFor(() => expect(router.state.location.pathname).toBe("/projects/demo-upload/discovery/concept"));
  // 打開報告彈窗再關掉，來源參數要還在
  await user.click(await screen.findByRole("button", { name: "開啟報告" }));
  expect(router.state.location.search).toContain("from=revising");
  await user.click(within(screen.getByRole("dialog")).getByRole("checkbox", { name: /線上預約/ }));
  await user.click(within(screen.getByRole("dialog")).getByRole("button", { name: "開始設計介面" }));
  await user.click(within(screen.getAllByRole("dialog").at(-1)!).getByRole("button", { name: "開始設計介面" }));
  await waitFor(() => expect(router.state.location.pathname).toBe("/projects/demo-upload/iteration/revising"));
  expect(await screen.findByRole("heading", { level: 2, name: "正在修改" })).toBeInTheDocument();
});

test("已結案：人設、計畫、報告、方案都沒有可改的動作，並指向結案 PRD", async () => {
  const { router } = renderApp("/projects/demo-closed/testing/personas");
  const gone = (names: RegExp) => expect(screen.queryByRole("button", { name: names })).not.toBeInTheDocument();
  expect(await screen.findByRole("link", { name: "看結案 PRD" })).toBeInTheDocument();
  expect(await screen.findByRole("heading", { name: "範例人設一" })).toBeInTheDocument();
  gone(/重新產生|^改|^刪除|新增|開始內測|確認/);

  await router.navigate("/projects/demo-closed/testing/runs/run_demo-completed/report");
  expect(await screen.findByRole("heading", { name: /問題清單/ })).toBeInTheDocument();
  expect(await screen.findByText("專案已結案，重新打開後才能修改")).toBeInTheDocument();
  gone(/依這份報告改介面|再測|結案$/);

  await router.navigate("/projects/demo-closed/iteration/proposals");
  expect(await screen.findByRole("heading", { name: "方案 A：首頁直接預約" })).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "看結案 PRD" })).toBeInTheDocument();
  gone(/重新產生|照這個方案改|選這個|上傳新版|再試一次/);

  await router.navigate("/projects/demo-closed/iteration/revisions/2");
  expect(await screen.findByRole("heading", { name: "改版完成：v2" })).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "看結案 PRD" })).toBeInTheDocument();
  gone(/^確認$/);
  expect(screen.queryByRole("radio")).not.toBeInTheDocument();
});

test("方案頁結案要再次確認，確認後到結案 PRD", async () => {
  let body: unknown;
  server.use(
    http.get(`${API}/proposals`, () => HttpResponse.json({ ...proposalSet, editable: false, reason: "不能直接改" })),
    http.post(`${API}/next`, async ({ request }) => { body = await request.json(); return HttpResponse.json({ action: "finish", phase: "closed", run: null }); }),
  );
  const user = userEvent.setup();
  const { router } = renderApp("/projects/demo-upload/iteration/proposals");
  await user.click(await screen.findByRole("button", { name: "結案" }));
  expect(body).toBeUndefined();
  await user.type(within(screen.getByRole("dialog")).getByLabelText(/想加註的意見/), "寫短一點");
  await user.click(within(screen.getByRole("dialog")).getByRole("button", { name: "結案" }));
  await waitFor(() => expect(router.state.location.pathname).toBe("/projects/demo-upload/iteration/closing-prd"));
  expect(body).toEqual({ action: "finish", note: "寫短一點" });
  expect(await screen.findByRole("heading", { name: "範例專案結案 PRD" })).toBeInTheDocument();
});

test.each([
  ["testing", [], "/projects/demo-closed/testing/runs/run_demo-mobile/report", /問題清單/],
  ["iteration", [], "/projects/demo-closed/testing/runs/run_demo-mobile/report", /問題清單/],
  ["iteration", [revision()], "/projects/demo-closed/iteration/revisions/2", /改版完成：v2/],
] as const)("重新打開（phase %s）後落在有內容的頁", async (phase, revisions, path, heading) => {
  server.use(
    http.post(`${API}/reopen`, () => HttpResponse.json({ action: "back", phase, run: null }, { status: 202 })),
    http.get(`${API}/revisions`, () => HttpResponse.json(revisions)),
  );
  const user = userEvent.setup();
  const { router } = renderApp("/projects/demo-closed/iteration/closing-prd");
  await user.click(await screen.findByRole("button", { name: "重新打開專案" }));
  await user.click(within(screen.getByRole("dialog")).getByRole("button", { name: "重新打開" }));
  await waitFor(() => expect(router.state.location.pathname).toBe(path));
  expect(await screen.findByRole("heading", { name: heading })).toBeInTheDocument();
});

test("匯入的專案不能重新打開：說明原因並收掉按鈕", async () => {
  server.use(http.post(`${API}/reopen`, () => HttpResponse.json({ detail: { code: "reopen_unavailable", message: "x" } }, { status: 409 })));
  const user = userEvent.setup();
  renderApp("/projects/demo-closed/iteration/closing-prd");
  await user.click(await screen.findByRole("button", { name: "重新打開專案" }));
  await user.click(within(screen.getByRole("dialog")).getByRole("button", { name: "重新打開" }));
  expect(await screen.findByText(/沒有當時的流程紀錄/)).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: "重新打開專案" })).not.toBeInTheDocument();
  expect(screen.getByRole("button", { name: "匯出 Markdown" })).toBeInTheDocument();
});

test("重新打開途中出錯：顯示後端說明，可以再按一次", async () => {
  server.use(http.post(`${API}/reopen`, () => HttpResponse.json({ detail: { code: "reopen_failed", message: "重新打開沒有完成，專案仍是結案狀態" } }, { status: 409 })));
  const user = userEvent.setup();
  renderApp("/projects/demo-closed/iteration/closing-prd");
  await user.click(await screen.findByRole("button", { name: "重新打開專案" }));
  await user.click(within(screen.getByRole("dialog")).getByRole("button", { name: "重新打開" }));
  expect(await screen.findByText("重新打開沒有完成，專案仍是結案狀態")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "重新打開專案" })).toBeInTheDocument();
});
