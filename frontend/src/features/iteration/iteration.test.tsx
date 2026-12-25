import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { expect, test } from "vitest";
import { renderApp } from "../../test/renderApp";
import { server } from "../../test/server";
import { flow } from "../testing/fixtures";
import { proposalSet, revision } from "./fixtures";

const PATH = "/projects/demo-upload/iteration";
const API = "/api/projects/:pid/iteration";

test("選方案要先再次確認，確認後送出並到改版中", async () => {
  let body: unknown;
  server.use(
    http.post(`${API}/proposals/:id/select`, async ({ request }) => { body = await request.json(); return HttpResponse.json(revision("running"), { status: 202 }); }),
    http.get(`${API}/revisions`, () => HttpResponse.json([revision("running")])),
  );
  const user = userEvent.setup();
  const { router } = renderApp(`${PATH}/proposals`);
  await user.click(await screen.findByRole("button", { name: /選這個.*方案 A/ }));
  expect(screen.getByRole("radio", { name: /方案 A/ })).toBeChecked();
  await user.click(screen.getByRole("button", { name: "照這個方案改" }));
  const dialog = within(screen.getByRole("dialog"));
  expect(dialog.getByText("真人是否看得到按鈕")).toBeInTheDocument();
  expect(body).toBeUndefined();
  await user.click(dialog.getByRole("button", { name: "開始修改" }));
  await waitFor(() => expect(router.state.location.pathname).toBe(`${PATH}/revising`));
  expect(body).toEqual({});
  expect(await screen.findByRole("heading", { level: 2, name: "正在修改" })).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: /停止/ })).not.toBeInTheDocument();
});

test("不能直接改時照樣顯示方案，改為上傳新版或結案", async () => {
  server.use(http.get(`${API}/proposals`, () => HttpResponse.json({ ...proposalSet, editable: false, reason: "你上傳的是編譯後的檔案" })));
  renderApp(`${PATH}/proposals`);
  expect(await screen.findByRole("button", { name: "上傳新版" })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "結案" })).toBeInTheDocument();
  expect(screen.getByRole("heading", { name: "方案 A：首頁直接預約" })).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: "照這個方案改" })).not.toBeInTheDocument();
});

test("改版失敗寫明原版沒有被改動", async () => {
  server.use(http.get(`${API}/revisions`, () => HttpResponse.json([revision("failed")])));
  renderApp(`${PATH}/revising`);
  expect(await screen.findByText("v1 沒有被改動。")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "再試一次" })).toBeInTheDocument();
});

test("還沒改完的版號導回改版中；改完預設再測一輪", async () => {
  let body: unknown;
  server.use(http.post(`${API}/next`, async ({ request }) => {
    body = await request.json();
    return HttpResponse.json({ action: "retest", phase: "testing", run: { id: "run_demo-running" } });
  }));
  const user = userEvent.setup();
  const { router } = renderApp(`${PATH}/revisions/9`);
  await waitFor(() => expect(router.state.location.pathname).toBe(`${PATH}/revising`));
  await router.navigate(`${PATH}/revisions/2`);
  const confirm = await screen.findByRole("button", { name: "確認" });
  await waitFor(() => expect(confirm).not.toHaveAttribute("aria-disabled", "true"));
  await user.click(confirm);
  await waitFor(() => expect(router.state.location.pathname).toBe("/projects/demo-upload/testing/runs/run_demo-running"));
  expect(body).toEqual({ action: "retest", budget_usd: 5, target_version: 2, device: "mobile" });
});

test("回到前面的步驟先看影響再確認", async () => {
  let body: unknown;
  server.use(
    http.get("/api/projects/:pid/flow", () => HttpResponse.json({ ...flow, phase: "iteration", actions: ["back"], back_targets: [{ step: "plan", label: "改測試計畫", needs_cost_ack: false }] })),
    http.get("/api/projects/:pid/impact", () => HttpResponse.json({ step: "plan", will_stale: [{ item: "report", label: "內測報告", version: 1 }], reruns: ["再跑一輪內測"], estimated_cost_usd: 2, blocked: null })),
    http.post(`${API}/next`, async ({ request }) => { body = await request.json(); return HttpResponse.json({ action: "back", phase: "testing", run: null }); }),
  );
  const user = userEvent.setup();
  const { router } = renderApp(`${PATH}/revisions/2`);
  await user.click(await screen.findByRole("radio", { name: "回到前面的步驟" }));
  await user.selectOptions(await screen.findByLabelText("回到哪一步"), "plan:");
  await user.click(screen.getByRole("button", { name: "確認" }));
  const dialog = within(screen.getByRole("dialog"));
  expect(await dialog.findByText("內測報告（v1）")).toBeInTheDocument();
  expect(body).toBeUndefined();
  await user.click(dialog.getByRole("button", { name: "確認重做" }));
  await waitFor(() => expect(router.state.location.pathname).toBe("/projects/demo-upload/testing/personas"));
  expect(await screen.findByRole("heading", { level: 2, name: "受測人設" })).toBeInTheDocument();
  expect(body).toEqual({ action: "back", step: "plan" });
});

test("上線成效沒填寫「還沒填」，儲存帶版本號", async () => {
  let body: { base_version: number; outcome: { metric: string } } | undefined;
  server.use(http.put(`${API}/closing-prd`, async ({ request }) => {
    body = (await request.json()) as typeof body;
    return HttpResponse.json({ detail: { code: "version_conflict", message: "版本舊了" } }, { status: 409 });
  }));
  const user = userEvent.setup();
  renderApp(`${PATH}/closing-prd`);
  const metric = await screen.findByLabelText("指標");
  expect(metric).toHaveAttribute("placeholder", "還沒填");
  expect(screen.getByText("AI 觀察")).toBeInTheDocument();
  await user.type(metric, "預約完成率");
  await user.click(screen.getByRole("button", { name: "儲存" }));
  expect(await screen.findByRole("button", { name: "載入最新內容" })).toBeInTheDocument();
  expect(body).toMatchObject({ base_version: 1, outcome: { metric: "預約完成率" } });
});

test("讀不到內測清單只擋「再測一輪」，結案仍可按", async () => {
  server.use(http.get("/api/projects/:pid/testing/runs", () => new HttpResponse(null, { status: 500 })));
  const user = userEvent.setup();
  renderApp("/projects/demo-upload/iteration/revisions/2");
  expect(await screen.findByRole("button", { name: "重新讀取上一輪" })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "確認" })).toBeDisabled();
  await user.click(screen.getByRole("radio", { name: /結案/ }));
  expect(screen.getByRole("button", { name: "確認" })).toBeEnabled();
});

test("上傳專案沒有預覽與下載網址時寫明", async () => {
  renderApp("/projects/demo-upload/iteration/revisions/2");
  expect(await screen.findByText("這一版還不能預覽")).toBeInTheDocument();
  expect(screen.getByText(/檔案也還不能下載/)).toBeInTheDocument();
  expect(screen.queryByTitle("v2 預覽")).not.toBeInTheDocument();
});

test("改版用的方案已不在目前這一組：寫先前的方案", async () => {
  server.use(http.get(`${API}/revisions`, () => HttpResponse.json([{ ...revision("running"), proposal_id: "prp_demo-old" }])));
  renderApp(`${PATH}/revising`);
  expect(await screen.findByText("照先前的方案・從 v1 改起")).toBeInTheDocument();
});

test("後端的錯誤原因照原文顯示，不寫成「發生錯誤」", async () => {
  server.use(
    http.get(`${API}/proposals`, () => HttpResponse.json({ ...proposalSet, status: "none", proposals: [] })),
    http.post(`${API}/proposals`, () => HttpResponse.json({ detail: { code: "no_issues", message: "這一輪沒有找到問題，不需要改版" } }, { status: 409 })),
  );
  const user = userEvent.setup();
  renderApp(`${PATH}/proposals?run=run_demo-completed`);
  await user.click(await screen.findByRole("button", { name: "產生方案" }));
  expect(await screen.findByText("這一輪沒有找到問題，不需要改版")).toBeInTheDocument();
});

test("方案清單讀不到時只寫從哪一版改起", async () => {
  server.use(
    http.get(`${API}/revisions`, () => HttpResponse.json([revision("running")])),
    http.get(`${API}/proposals`, () => new HttpResponse(null, { status: 500 })),
  );
  renderApp(`${PATH}/revising`);
  expect(await screen.findByText("從 v1 改起")).toBeInTheDocument();
});

test.each([["0→1", "demo-iteration", true], ["上傳", "demo-upload", false]])("%s 專案的「看目前的原型」", async (_, pid, shown) => {
  renderApp(`/projects/${pid}/iteration/revisions/2`);
  await screen.findByRole("heading", { level: 1, name: "改版完成：v2" });
  await screen.findByRole("heading", { level: 2, name: "接下來要做什麼？" });
  if (shown) expect(await screen.findByRole("link", { name: "看目前的原型" })).toHaveAttribute("href", `/projects/${pid}/discovery/prototype`);
  else expect(screen.queryByRole("link", { name: "看目前的原型" })).not.toBeInTheDocument();
});
