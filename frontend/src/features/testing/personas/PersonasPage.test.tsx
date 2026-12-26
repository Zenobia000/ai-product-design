import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { expect, test } from "vitest";
import { renderApp } from "../../../test/renderApp";
import { server } from "../../../test/server";
import { closingPrd } from "../../iteration/fixtures";
import { flow, personaSet, testPlan } from "../fixtures";

const PATH = "/projects/demo-upload/testing/personas";
const API = "/api/projects/:pid/testing";

test("先問人設，確認後才問計畫", async () => {
  server.use(http.get(`${API}/personas`, () => HttpResponse.json(personaSet("draft"))));
  server.use(http.get(`${API}/plan`, () => HttpResponse.json(testPlan("none"))));
  const user = userEvent.setup();
  renderApp(PATH);
  await user.click(await screen.findByRole("button", { name: "確認並產生計畫" }));
  expect(await screen.findByText("正在產生計畫", { selector: "h2" })).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: "開始內測" })).not.toBeInTheDocument();
});

test("開始內測會先確認計畫、帶花費上限，再到執行頁", async () => {
  let body: unknown;
  server.use(http.get(`${API}/plan`, () => HttpResponse.json(testPlan("draft"))));
  server.use(http.post(`${API}/runs`, async ({ request }) => { body = await request.json(); return HttpResponse.json({ id: "run_demo-running" }, { status: 202 }); }));
  const user = userEvent.setup();
  const { router } = renderApp(PATH);
  expect(await screen.findByText(/本輪花費上限 US\$5\.00/)).toBeInTheDocument();
  await user.click(screen.getByRole("button", { name: "開始內測" }));
  await waitFor(() => expect(router.state.location.pathname).toBe("/projects/demo-upload/testing/runs/run_demo-running"));
  expect(body).toEqual({ persona_version: 1, plan_version: 1, device: "mobile", budget_usd: 5 });
});

test("已有一輪在跑時，不再給開始，只給查看進度", async () => {
  server.use(http.get("/api/projects/:pid/flow", () => HttpResponse.json({ ...flow, active_run_id: "run_demo-running" })));
  renderApp(PATH);
  expect(await screen.findByRole("link", { name: "查看進度" })).toHaveAttribute("href", "/projects/demo-upload/testing/runs/run_demo-running");
  expect(screen.queryByRole("button", { name: "開始內測" })).not.toBeInTheDocument();
});

test("剩 1 位不能刪", async () => {
  const set = personaSet("confirmed");
  server.use(http.get(`${API}/personas`, () => HttpResponse.json({ ...set, personas: set.personas!.slice(0, 1) })));
  renderApp(PATH);
  expect(await screen.findByRole("button", { name: /刪除.*範例人設一/ })).toBeDisabled();
});

test("新增人設整份送出並帶版本；版本衝突時寫出原因", async () => {
  let body: { base_version: number; personas: unknown[] } | undefined;
  server.use(http.put(`${API}/personas`, async ({ request }) => {
    body = (await request.json()) as typeof body;
    return HttpResponse.json({ detail: { code: "version_conflict", message: "版本舊了" } }, { status: 409 });
  }));
  const user = userEvent.setup();
  renderApp(PATH);
  await user.click(await screen.findByRole("button", { name: "新增人設" }));
  const dialog = within(screen.getByRole("dialog"));
  await user.click(dialog.getByRole("button", { name: "儲存" }));
  expect(dialog.getAllByText("必填")).toHaveLength(3);
  expect(body).toBeUndefined();
  await user.type(dialog.getByLabelText("稱呼"), "新人設");
  await user.type(dialog.getByLabelText("想完成什麼"), "借書");
  await user.type(dialog.getByLabelText("做事方式摘要"), "先看選單");
  await user.click(dialog.getByRole("button", { name: "儲存" }));
  expect(await dialog.findByRole("alert")).toHaveTextContent("這份人設在其他地方改過了");
  expect(body!.base_version).toBe(1);
  expect(body!.personas).toHaveLength(3);
});

test("產生失敗保留舊內容並可再試", async () => {
  server.use(http.get(`${API}/personas`, () =>
    HttpResponse.json({ ...personaSet("confirmed"), job: { status: "failed", error: { code: "model_unavailable", message: "重試後仍連不上 Claude" } } })));
  renderApp(PATH);
  expect(await screen.findByText("重試後仍連不上 Claude")).toBeInTheDocument();
  expect(screen.getByRole("heading", { name: "範例人設一" })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "再試一次" })).toBeInTheDocument();
});

test("隨時可以重新產生，意見帶在 note", async () => {
  let body: unknown;
  server.use(http.post(`${API}/personas/generate`, async ({ request }) => {
    body = await request.json();
    return HttpResponse.json({ ...personaSet("confirmed"), job: { status: "running" } }, { status: 202 });
  }));
  const user = userEvent.setup();
  renderApp(PATH);
  await user.click(await screen.findByRole("button", { name: /重新產生.*人設/ }));
  const dialog = within(screen.getByRole("dialog"));
  expect(dialog.getByText("舊版本會保留，畫面上目前還不能查看。")).toBeInTheDocument();
  await user.type(dialog.getByLabelText("希望這次怎麼改（選填）"), "多一位長者");
  await user.click(dialog.getByRole("button", { name: "重新產生" }));
  await waitFor(() => expect(body).toEqual({ note: "多一位長者" }));
});

test("產生時到上限顯示已暫停，不給產生按鈕", async () => {
  server.use(
    http.get(`${API}/personas`, () => HttpResponse.json({ ...personaSet("none"), job: { status: "paused_budget" } })),
    http.get("/api/projects/:pid", () => HttpResponse.json({
      id: "demo-upload", title: "範例專案乙", mode: "1to100", phase: "testing", stages: [], updated_at: "2026-12-24T09:00:00Z",
      paused: { reason: "budget_exceeded", limit_usd: 3, spent_usd: 3.1 },
    })),
  );
  renderApp(PATH);
  expect(await screen.findByLabelText("新的上限（US$）")).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: "產生人設" })).not.toBeInTheDocument();
});

test("停在上限的是結案時：寫明調高後會結案，並且可以放棄", async () => {
  let cancelled = false;
  server.use(
    http.get(`${API}/personas`, () => HttpResponse.json({ ...personaSet("draft"), job: { status: "paused_budget" } })),
    http.get("/api/projects/:pid", () => HttpResponse.json({
      id: "demo-upload", title: "範例專案乙", mode: "1to100", phase: "testing", stages: [], updated_at: "2026-12-24T09:00:00Z",
      paused: { reason: "budget_exceeded", limit_usd: 3, spent_usd: 3.1 },
    })),
    http.get("/api/projects/:pid/iteration/closing-prd", () => HttpResponse.json({ ...closingPrd, status: "none", version: 0, job: { status: cancelled ? "idle" : "paused_budget" } })),
    http.post("/api/projects/:pid/iteration/closing-prd/cancel", () => { cancelled = true; return HttpResponse.json({ ...closingPrd, status: "none", version: 0 }); }),
  );
  const user = userEvent.setup();
  renderApp(PATH);
  expect(await screen.findByText("調高上限後會接著產生 PRD 並結案。")).toBeInTheDocument();
  await user.click(screen.getByRole("button", { name: "放棄這次結案" }));
  await waitFor(() => expect(screen.queryByText("調高上限後會接著產生 PRD 並結案。")).not.toBeInTheDocument());
  expect(cancelled).toBe(true);
});

test("計畫過期時按鈕寫明是沿用", async () => {
  server.use(http.get(`${API}/plan`, () => HttpResponse.json({ ...testPlan("confirmed"), stale: true })));
  renderApp(PATH);
  expect(await screen.findByRole("button", { name: "沿用這份計畫並開始內測" })).toBeInTheDocument();
  expect(screen.getByText("這份計畫是依舊版人設寫的。")).toBeInTheDocument();
});

test("彈窗內版本衝突可以載入最新內容", async () => {
  server.use(http.put(`${API}/personas`, () => HttpResponse.json({ detail: { code: "version_conflict", message: "版本舊了" } }, { status: 409 })));
  const user = userEvent.setup();
  renderApp(PATH);
  await user.click(await screen.findByRole("button", { name: /改.*範例人設一/ }));
  const dialog = within(screen.getByRole("dialog"));
  await user.click(dialog.getByRole("button", { name: "儲存" }));
  expect(await dialog.findByText("載入後，目前輸入的內容會被取代。")).toBeInTheDocument();
  await user.click(dialog.getByRole("button", { name: "載入最新內容" }));
  expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
});

test("開始內測可選手機尺寸，預設網頁", async () => {
  let body: { device?: string } | undefined;
  server.use(
    http.get(`${API}/plan`, () => HttpResponse.json(testPlan("confirmed"))),
    http.get(`${API}/runs`, () => HttpResponse.json([])),
    http.post(`${API}/runs`, async ({ request }) => { body = (await request.json()) as { device: string }; return HttpResponse.json({ id: "run_demo-running" }, { status: 202 }); }),
  );
  const user = userEvent.setup();
  renderApp(PATH);
  expect(await screen.findByRole("radio", { name: /網頁/ })).toBeChecked();
  await user.click(screen.getByRole("radio", { name: /手機尺寸/ }));
  await user.click(screen.getByRole("button", { name: "開始內測" }));
  await waitFor(() => expect(body?.device).toBe("mobile"));
});

test("上一輪是手機尺寸就沿用", async () => {
  server.use(http.get(`${API}/plan`, () => HttpResponse.json(testPlan("confirmed"))));
  renderApp(PATH);
  await waitFor(() => expect(screen.getByRole("radio", { name: /手機尺寸/ })).toBeChecked());
});

test.each([
  ["附了專案與輪次", { project_id: "demo-reported", run_id: "run_demo-running" }, true],
  ["名稱由後端附上", { project_id: "demo-none", run_id: "run_demo-running", project_title: "範例專案庚" }, true],
  ["沒有附", {}, false],
  ["找不到那個專案", { project_id: "demo-none", run_id: "run_demo-running" }, false],
])("run_active %s", async (_, extra, linked) => {
  server.use(
    http.get(`${API}/plan`, () => HttpResponse.json(testPlan("confirmed"))),
    http.post(`${API}/runs`, () => HttpResponse.json({ detail: { code: "run_active", message: "已經有一輪內測在執行", ...extra } }, { status: 409 })),
  );
  const user = userEvent.setup();
  renderApp(PATH);
  await user.click(await screen.findByRole("button", { name: "開始內測" }));
  expect(await screen.findByText("已有一輪內測在跑")).toBeInTheDocument();
  if (linked) expect(await screen.findByRole("link", { name: "看「範例專案庚」正在跑的那一輪" })).toHaveAttribute("href", `/projects/${(extra as { project_id?: string }).project_id}/testing/runs/run_demo-running`);
  else expect(screen.queryByRole("link", { name: /正在跑的那一輪/ })).not.toBeInTheDocument();
});

test("原型還沒做好：產生按鈕一開始就停用，寫原因並可回原型頁", async () => {
  const message = "原型還沒準備好，不能開始內測";
  server.use(
    http.get("/api/projects/:pid/flow", () => HttpResponse.json({ ...flow, blockers: [{ code: "prototype_not_ready", message }] })),
    http.get(`${API}/personas`, () => HttpResponse.json(personaSet("none"))),
    http.get(`${API}/plan`, () => HttpResponse.json(testPlan("none"))),
  );
  renderApp(PATH);
  expect(await screen.findByRole("link", { name: "回原型頁" })).toHaveAttribute("href", "/projects/demo-upload/discovery/prototype");
  expect(screen.getByRole("main")).toContainElement(screen.getByText(message));
  expect(screen.getByRole("button", { name: "產生人設" })).toBeDisabled();
});
