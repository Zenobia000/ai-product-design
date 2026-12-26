import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { expect, test } from "vitest";
import { renderApp } from "../../test/renderApp";
import { server } from "../../test/server";
import { flow } from "../testing/fixtures";
import { toMarkdown } from "./ClosingPage";
import { closingPrd, proposalSet, revision, versions } from "./fixtures";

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
  let late = 0; // 送出後才進來的影響查詢
  let sent = false;
  server.use(
    http.get("/api/projects/:pid/flow", () => HttpResponse.json({ ...flow, phase: "iteration", actions: ["back"], back_targets: [{ step: "plan", label: "改測試計畫", needs_cost_ack: false }] })),
    http.get("/api/projects/:pid/impact", () => { if (sent) late++; return HttpResponse.json({ step: "plan", will_stale: [{ item: "report", label: "內測報告", version: 1 }], reruns: ["再跑一輪內測"], estimated_cost_usd: 2, blocked: null }); }),
    http.post(`${API}/next`, async ({ request }) => { body = await request.json(); sent = true; return HttpResponse.json({ action: "back", phase: "testing", run: null }); }),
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
  expect(late).toBe(0);
});

test("結案 PRD 是這個專案的內容：看得到來源，可以匯出，也能存成效", async () => {
  let saved: unknown;
  server.use(http.put(`${API}/closing-prd`, async ({ request }) => { saved = await request.json(); return HttpResponse.json(closingPrd); }));
  const user = userEvent.setup();
  renderApp(`${PATH}/closing-prd`);
  expect(await screen.findByText("依據：第 1 輪內測（第 1 版）的問題「找不到預約入口」")).toBeInTheDocument();
  expect(screen.getByText("來源：上傳時填的說明")).toBeInTheDocument();
  expect(screen.queryByText(/固定範例/)).not.toBeInTheDocument();
  expect(screen.getByRole("button", { name: "匯出 Markdown" })).toBeEnabled();
  await user.type(screen.getByLabelText("指標"), "預約完成率");
  await user.click(screen.getByRole("button", { name: "儲存" }));
  await waitFor(() => expect(saved).toMatchObject({ base_version: 1, outcome: { metric: "預約完成率" } }));
});
test("連存兩次成效都看得到「已儲存」，第二次不會版本衝突", async () => {
  let now = closingPrd;
  const sent: number[] = [];
  server.use(
    http.get(`${API}/closing-prd`, () => HttpResponse.json(now)),
    http.put(`${API}/closing-prd`, async ({ request }) => {
      const body = (await request.json()) as { base_version: number; outcome: NonNullable<typeof now.outcome> };
      sent.push(body.base_version);
      if (body.base_version !== now.version) return HttpResponse.json({ detail: { code: "version_conflict", message: "x" } }, { status: 409 });
      const version = now.version + 1;
      now = { ...now, version, outcome: body.outcome, editions: [{ ...now.editions![0]!, version }] };
      return HttpResponse.json(now);
    }),
  );
  const user = userEvent.setup();
  renderApp(`${PATH}/closing-prd`);
  await user.type(await screen.findByLabelText("指標"), "預約");
  await user.click(screen.getByRole("button", { name: "儲存" }));
  expect(await screen.findByText("已儲存")).toBeInTheDocument();
  await user.type(screen.getByLabelText("指標"), "完成率");
  expect(screen.queryByText("已儲存")).not.toBeInTheDocument();
  await user.click(screen.getByRole("button", { name: "儲存" }));
  expect(await screen.findByText("已儲存")).toBeInTheDocument();
  expect(sent).toEqual([1, 2]);
  expect(screen.getByLabelText("指標")).toHaveValue("預約完成率");
});
test("成效版本衝突時，載入最新內容會換掉輸入的值", async () => {
  let now = closingPrd;
  server.use(
    http.get(`${API}/closing-prd`, () => HttpResponse.json(now)),
    http.put(`${API}/closing-prd`, () => {
      now = { ...now, version: 2, editions: [{ ...now.editions![0]!, version: 2 }], outcome: { metric: "別處填的", period: "", before: "", after: "", notes: "", released_on: null } };
      return HttpResponse.json({ detail: { code: "version_conflict", message: "內容已經有新版本" } }, { status: 409 });
    }),
  );
  const user = userEvent.setup();
  renderApp(`${PATH}/closing-prd`);
  await user.type(await screen.findByLabelText("指標"), "我填的");
  await user.click(screen.getByRole("button", { name: "儲存" }));
  await user.click(await screen.findByRole("button", { name: "載入最新內容" }));
  await waitFor(() => expect(screen.getByLabelText("指標")).toHaveValue("別處填的"));
});
test("再結案一次：未驗證的事取最後一次完成的改版，不是失敗的那次", async () => {
  server.use(
    http.get("/api/projects/:pid/flow", () => HttpResponse.json({ ...flow, current_version: 2, actions: ["finish"] })),
    http.get(`${API}/revisions`, () => HttpResponse.json([{ ...revision(), not_done: [{ text: "加上通知信", reason: "x" }], lost_fixes: [{ version: 1, text: "入口不見了" }] }, { ...revision("failed"), id: "rev_demo-2", unverified: [] }])),
  );
  const user = userEvent.setup();
  renderApp(`${PATH}/closing-prd`);
  const again = await screen.findByRole("button", { name: "再結案一次" });
  await waitFor(() => expect(again).toBeEnabled());
  await user.click(again);
  const box = within(screen.getByRole("dialog"));
  expect(await box.findByText("沒做到：加上通知信")).toBeInTheDocument();
  expect(box.getByText(/入口不見了/)).toBeInTheDocument();
  expect(box.getByText("真人是否看得到按鈕")).toBeInTheDocument();
});
test("可以切換看舊的一份：標依舊版產生，成效只能看；填寫時間與當時的版本都寫出來", async () => {
  const outcome = { metric: "預約完成率", period: "", before: "", after: "", notes: "", released_on: null };
  const now = { ...closingPrd, version: 3, editions: [{ number: 1, version: 2, generated_at: "2026-12-20T04:00:00Z" }, { number: 2, version: 3, generated_at: "2026-12-26T04:00:00Z" }], outcome, outcome_filled_at: "2026-12-20T04:00:00Z", outcome_version: 1 };
  const old = { ...now, version: 2, title: "舊的一份", stale: true, stale_reasons: [{ code: "newer_version", message: "這是較早的一份，之後有新的一份" }] };
  server.use(http.get(`${API}/closing-prd`, ({ request }) => HttpResponse.json(new URL(request.url).searchParams.get("version") === "2" ? old : now)));
  const user = userEvent.setup();
  renderApp(`${PATH}/closing-prd`);
  expect(await screen.findByText("2026/12/20 填寫，當時是第 1 版")).toBeInTheDocument();
  await user.selectOptions(screen.getByRole("combobox", { name: "看哪一份 PRD" }), (await screen.findByRole("option", { name: /^第 1 份・2026\/12\/20 \d\d:\d\d$/ })) as HTMLOptionElement);
  expect(await screen.findByRole("heading", { name: "舊的一份" })).toBeInTheDocument();
  expect(screen.getByText("你在看第 1 份，不是最新的")).toBeInTheDocument();
  expect(screen.queryByText("依舊版產生")).not.toBeInTheDocument();
  expect(screen.queryByRole("button", { name: "儲存" })).not.toBeInTheDocument();
});
test("沒有產生完成時，再試一次會送出意見；到上限時顯示暫停卡", async () => {
  let body: unknown;
  let status: "failed" | "paused_budget" = "failed";
  server.use(
    http.get(`${API}/closing-prd`, () => HttpResponse.json({ ...closingPrd, status: "none", version: 0, job: { status, error: { code: "x", message: "重試後仍連不上 Claude" } } })),
    http.post(`${API}/next`, async ({ request }) => { body = await request.json(); status = "paused_budget"; return HttpResponse.json({ action: "finish", phase: "iteration" }, { status: 202 }); }),
  );
  const user = userEvent.setup();
  renderApp(`${PATH}/closing-prd`);
  await user.type(await screen.findByLabelText(/想加註的意見/), "寫短一點");
  await user.click(screen.getByRole("button", { name: "再試一次" }));
  await waitFor(() => expect(body).toEqual({ action: "finish", note: "寫短一點" }));
  expect(await screen.findByText(/已暫停/)).toBeInTheDocument();
});
test("結案時沒有產生 PRD 的舊專案，可以直接重新打開", async () => {
  server.use(http.get(`/api/projects/:pid/iteration/closing-prd`, () => HttpResponse.json({ ...closingPrd, status: "none", version: 0, editions: [], sections: [], requirements: [] })));
  const user = userEvent.setup();
  renderApp("/projects/demo-closed/iteration/closing-prd");
  expect(await screen.findByText("這個專案結案時還沒有產生 PRD")).toBeInTheDocument();
  await user.click(screen.getByRole("button", { name: "重新打開專案" }));
  expect(screen.getByRole("dialog")).toBeInTheDocument();
});
test("再結案一次送出失敗時，填好的意見還在", async () => {
  server.use(
    http.get("/api/projects/:pid/flow", () => HttpResponse.json({ ...flow, current_version: 3, actions: ["finish"] })),
    http.post(`${API}/next`, () => HttpResponse.json({ detail: { code: "run_active", message: "內測還在進行" } }, { status: 409 })),
  );
  const user = userEvent.setup();
  renderApp(`${PATH}/closing-prd`);
  await user.click(await screen.findByRole("button", { name: "再結案一次" }));
  const box = within(screen.getByRole("dialog"));
  expect(box.getByText(/產品第 3 版/)).toBeInTheDocument();
  await user.type(box.getByLabelText(/想加註的意見/), "寫短一點");
  await user.click(box.getByRole("button", { name: "結案" }));
  expect(await box.findByRole("alert")).toBeInTheDocument();
  expect(box.getByLabelText(/想加註的意見/)).toHaveValue("寫短一點");
});
test("放棄後的提示，再送出結案就拿掉；沒改到內容的版本不會讓未驗證清單變空", async () => {
  server.use(
    http.get("/api/projects/:pid/flow", () => HttpResponse.json({ ...flow, current_version: 3, actions: ["finish"] })),
    http.get(`${API}/revisions`, () => HttpResponse.json([revision(), { ...revision("no_change"), id: "rev_demo-2", base_version: 2, to_version: null, unverified: [], error: { code: "not_applied", message: "x" } }])),
    http.post(`${API}/next`, () => HttpResponse.json({ action: "finish", phase: "iteration" }, { status: 202 })),
  );
  const user = userEvent.setup();
  const { router } = renderApp(`${PATH}/closing-prd`);
  await screen.findByRole("button", { name: "再結案一次" });
  await router.navigate(`${PATH}/closing-prd`, { state: { notice: "已放棄這次結案，專案還沒結案" } });
  expect(await screen.findByText("已放棄這次結案，專案還沒結案")).toBeInTheDocument();
  await waitFor(() => expect(screen.getByRole("button", { name: "再結案一次" })).toBeEnabled());
  await user.click(screen.getByRole("button", { name: "再結案一次" }));
  const box = within(screen.getByRole("dialog"));
  expect(await box.findByText("真人是否看得到按鈕")).toBeInTheDocument();
  await user.click(box.getByRole("button", { name: "結案" }));
  await waitFor(() => expect(screen.queryByText("已放棄這次結案，專案還沒結案")).not.toBeInTheDocument());
});
test("到上限停下時可以放棄這次結案", async () => {
  let stopped = false;
  server.use(
    http.get(`${API}/closing-prd`, () => HttpResponse.json({ ...closingPrd, status: "none", version: 0, job: { status: stopped ? "idle" : "paused_budget" } })),
    http.post(`${API}/closing-prd/cancel`, () => { stopped = true; return HttpResponse.json({ ...closingPrd, status: "none", version: 0 }); }),
  );
  const user = userEvent.setup();
  const { router } = renderApp(`${PATH}/closing-prd`);
  expect(await screen.findByText("調高上限後會接著產生 PRD 並結案。")).toBeInTheDocument();
  await user.click(screen.getByRole("button", { name: "放棄這次結案" }));
  expect(await screen.findByText("已放棄這次結案，專案還沒結案")).toBeInTheDocument();
  await waitFor(() => expect(router.state.location.pathname).toBe(`${PATH}/revisions/2`));
});
test("匯出的內容帶著來源、依據與過期標示", () => {
  const text = toMarkdown({ ...closingPrd, stale: true, stale_reasons: [{ code: "project_reopened", message: "專案重新打開了" }] });
  expect(text).toContain("> 依舊版產生：專案重新打開了");
  expect(text).toContain("來源：上傳時填的說明");
  expect(text).toContain("依據：第 1 輪內測");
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

test("一項都沒改到：照實說，項目標成原本要改的", async () => {
  server.use(http.get(`${API}/revisions`, () => HttpResponse.json([{ ...revision("no_change"), error: { code: "edit_failed", message: "這次沒有改到" } }])));
  renderApp(`${PATH}/revising`);
  expect(await screen.findByText("這次沒有改到任何東西")).toBeInTheDocument();
  expect(screen.getByText("目前仍是 v1，沒有產生新版本。")).toBeInTheDocument();
  expect(screen.getByRole("heading", { name: "原本要改的項目（都沒有改）" })).toBeInTheDocument();
  expect(screen.queryByText(/改版完成/)).not.toBeInTheDocument();
});

test("部分沒做到：標題與提示都列出來，可以直接加註再改", async () => {
  const done = { ...revision(), not_done: [{ text: "加上通知信", reason: "原型不能寄信" }] };
  server.use(http.get(`${API}/revisions`, () => HttpResponse.json([done])));
  const user = userEvent.setup();
  renderApp(`${PATH}/revisions/2`);
  await screen.findByRole("heading", { level: 1, name: "改版完成，部分沒做到：v2" });
  expect(screen.getByText("產生了 v2，但有 1 項沒做到")).toBeInTheDocument();
  expect(screen.getByText("加上通知信：原型不能寄信")).toBeInTheDocument();
  expect(screen.getByRole("heading", { name: "其餘 1 項" })).toBeInTheDocument();
  expect(await screen.findByText("AI 沒有回報做不到。有沒有改好，請再測一輪確認")).toBeInTheDocument();
  await user.click(await screen.findByRole("button", { name: "加註意見再改" }));
  expect(screen.getByLabelText("意見")).toBeInTheDocument();
});

test("後端沒有給「沒做到」欄位時，不把要求改的清單說成改好了", async () => {
  renderApp(`${PATH}/revisions/2`);
  expect(await screen.findByRole("heading", { name: "這次要求改的 1 項" })).toBeInTheDocument();
  expect(await screen.findByText("有沒有改好，請再測一輪確認")).toBeInTheDocument();   // 上傳專案的範例沒有預覽
});

test("改版中收不到事件也會自己讀到完成", async () => {
  let done = false;
  server.use(http.get(`${API}/revisions`, () => HttpResponse.json([revision(done ? "completed" : "running")])));
  const { router } = renderApp(`${PATH}/revising`);
  await screen.findByRole("heading", { level: 2, name: "正在修改" });
  done = true;
  await waitFor(() => expect(router.state.location.pathname).toBe(`${PATH}/revisions/2`), { timeout: 8000 });
}, 15000);

test("再試一次遇到 409 時寫出原因", async () => {
  server.use(
    http.get(`${API}/revisions`, () => HttpResponse.json([revision("failed")])),
    http.post(`${API}/proposals/:id/select`, () => HttpResponse.json({ detail: { code: "made_up", message: "有一輪內測正在跑，先停止再試" } }, { status: 409 })),
  );
  const user = userEvent.setup();
  renderApp(`${PATH}/revising`);
  await user.click(await screen.findByRole("button", { name: "再試一次" }));
  expect(await screen.findByText("有一輪內測正在跑，先停止再試")).toBeInTheDocument();
});

test("專案和改版狀態都讀不到時只有一則提示", async () => {
  server.use(
    http.get("/api/projects/:pid", () => new HttpResponse(null, { status: 500 })),
    http.get(`${API}/revisions`, () => new HttpResponse(null, { status: 500 })),
  );
  renderApp(`${PATH}/revising`);
  expect(await screen.findByText("讀不到專案", {}, { timeout: 8000 })).toBeInTheDocument();
  await waitFor(() => expect(screen.queryByText("讀不到改版狀態")).not.toBeInTheDocument(), { timeout: 8000 });
}, 20000);

test("not_done 是空陣列時仍只說「要求改的」", async () => {
  server.use(http.get(`${API}/revisions`, () => HttpResponse.json([{ ...revision(), not_done: [] }])));
  renderApp(`${PATH}/revisions/2`);
  expect(await screen.findByRole("heading", { name: "這次要求改的 1 項" })).toBeInTheDocument();
  expect(screen.queryByText(/這次改了/)).not.toBeInTheDocument();
});

test("全部沒做到：不寫改版完成，也不列項目清單", async () => {
  server.use(http.get(`${API}/revisions`, () => HttpResponse.json([{ ...revision(), changes: [], not_done: [{ text: "加上通知信", reason: "原型不能寄信" }] }])));
  renderApp(`${PATH}/revisions/2`);
  expect(await screen.findByRole("heading", { level: 1, name: "要求改的項目都沒做到：v2" })).toBeInTheDocument();
  expect(screen.queryByText(/改版完成|其餘|這次要求改的/)).not.toBeInTheDocument();
});

test("no_change 且是 not_applied：說明版本清單會多一版", async () => {
  server.use(http.get(`${API}/revisions`, () => HttpResponse.json([{ ...revision("no_change"), error: { code: "not_applied", message: "內容和原版相同" } }])));
  renderApp(`${PATH}/revising`);
  expect(await screen.findByText("版本清單會多出一版，內容和 v1 相同。")).toBeInTheDocument();
  expect(screen.queryByText(/沒有產生新版本/)).not.toBeInTheDocument();
});

test("有預覽時請使用者看預覽確認", async () => {
  server.use(http.get("/api/projects/:pid/versions", () => HttpResponse.json(versions)));
  renderApp(`${PATH}/revisions/2`);
  expect(await screen.findByText("有沒有改好，請看預覽確認")).toBeInTheDocument();
});

test("已結案又沒有預覽時不叫人再測一輪", async () => {
  renderApp("/projects/demo-closed/iteration/revisions/2");
  expect(await screen.findByText("還沒有確認有沒有改好")).toBeInTheDocument();
  expect(screen.queryByText(/請再測一輪確認/)).not.toBeInTheDocument();
});
