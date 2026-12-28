import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { expect, test } from "vitest";
import { renderApp } from "../../../test/renderApp";
import { server } from "../../../test/server";
import { testReport } from "../fixtures";

const PATH = "/projects/demo-upload/testing/runs/run_demo-completed/report";
const REPORT = "/api/projects/:pid/testing/runs/:rid/report";

test("標示 AI 觀察；問題寫嚴重度與幾位人設，不寫信心", async () => {
  renderApp(PATH);
  expect(await screen.findByText("AI 觀察・待真人確認")).toBeInTheDocument();
  expect(await screen.findByRole("button", { name: "1. 找不到預約入口" })).toBeInTheDocument();
  expect(screen.getAllByText("重大阻礙").length).toBeGreaterThan(0);
  expect(screen.getByText(/首頁・1／2 位人設/)).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "問題 1：找不到預約入口，1 位人設卡住" })).toHaveStyle({ left: "50%", top: "30%" });
  expect(screen.getByText("找到 1 個問題：1 個重大阻礙")).toBeInTheDocument();
  expect(await screen.findByText("第 2 輪・網頁・2／2 位人設跑完・完成 2")).toBeInTheDocument();
  expect(screen.getByRole("heading", { name: "建議先看" })).toBeInTheDocument();
  expect(screen.queryByText(/信心/)).not.toBeInTheDocument();
});

test("切到點擊圖；選人設後看得到操作步驟與 AI 自述", async () => {
  const user = userEvent.setup();
  const { router } = renderApp(PATH);
  await user.click(await screen.findByRole("link", { name: "點擊圖" }));
  expect(router.state.location.search).toBe("?view=clicks");
  expect(screen.getByText(/不代表真人會看哪裡/)).toBeInTheDocument();
  await user.selectOptions(screen.getByLabelText("只看哪位人設"), "per_demo-2");
  expect(screen.getByRole("heading", { name: "範例人設二 的操作步驟" })).toBeInTheDocument();
  expect(screen.getByText("AI 自述：首頁沒有看到預約，先往下找。")).toBeInTheDocument();
  expect(screen.getByText(/往下捲 600 px/)).toBeInTheDocument();
  expect(screen.getByText(/操作模型：claude-haiku-5-5/)).toBeInTheDocument();
});

test("改介面帶著這一輪的編號到方案頁", async () => {
  const user = userEvent.setup();
  const { router } = renderApp(PATH);
  await user.click(await screen.findByRole("button", { name: "依這份報告改介面" }));
  await waitFor(() => expect(router.state.location.pathname).toBe("/projects/demo-upload/iteration/proposals"));
  expect(router.state.location.search).toBe("?run_id=run_demo-completed");
});

test("部分結果有說明；沒有問題時不寫「沒有問題」", async () => {
  const report = testReport("run_demo-stopped");
  server.use(http.get(REPORT, () => HttpResponse.json({ ...report, analysis: { status: "completed", message: null }, issues: [] })));
  renderApp("/projects/demo-upload/testing/runs/run_demo-stopped/report");
  expect(await screen.findByText("這是部分結果：1／2 位跑完")).toBeInTheDocument();
  expect(screen.getByText("已跑完的部分沒有發現明顯卡點")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "調整後再測" })).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: "依這份報告改介面" })).not.toBeInTheDocument();
});

test("還沒結束的一輪導回進度", async () => {
  server.use(http.get(REPORT, () => HttpResponse.json({ detail: { code: "run_not_finished", message: "還在跑" } }, { status: 409 })));
  renderApp(PATH);
  expect(await screen.findByRole("link", { name: "查看進度" })).toBeInTheDocument();
});

test("手機尺寸的一輪不另放建議先看，座標照手機的 viewport", async () => {
  renderApp("/projects/demo-upload/testing/runs/run_demo-mobile/report");
  expect(await screen.findByText(/手機尺寸（不是真手機）・2／2 位人設跑完/)).toBeInTheDocument();
  expect(screen.queryByRole("heading", { name: "建議先看" })).not.toBeInTheDocument();
  expect(screen.getByRole("button", { name: /問題 1：找不到預約入口/ })).toHaveStyle({ left: "50%", top: "25%" });
});

test("在點擊圖點建議先看的問題，會切回卡點圖", async () => {
  const user = userEvent.setup();
  const { router } = renderApp(`${PATH}?view=clicks`);
  await user.click(await screen.findByRole("button", { name: /^1\. 找不到預約入口.*位人設/ }));
  expect(router.state.location.search).toBe("?view=stuck");
});

test("被擋下的連線說明是工具擋的，整輪合併；主機名稱只當文字", async () => {
  const report = testReport("run_demo-completed");
  const row = { host: "<img src=x>.example", port: 443, reason: "not_allowed", count: 2 };
  server.use(http.get(REPORT, () => HttpResponse.json({ ...report, results: report.results.map((r) => ({ ...r, blocked_connections: [row] })) })));
  renderApp(PATH);
  expect(await screen.findByRole("heading", { name: "部分外部內容被我們擋下" })).toBeInTheDocument();
  expect(screen.getByText("<img src=x>.example:443・不在可連線的範圍・4 次")).toBeInTheDocument();
  expect(screen.getAllByText("有外部內容被我們擋下")).toHaveLength(2);
});

test("沒有這個欄位或是空的就不顯示", async () => {
  const report = testReport("run_demo-completed");
  server.use(http.get(REPORT, () => HttpResponse.json({ ...report, results: report.results.map((r, i) => (i ? { ...r, blocked_connections: [] } : r)) })));
  renderApp(PATH);
  expect(await screen.findByRole("button", { name: "1. 找不到預約入口" })).toBeInTheDocument();
  expect(screen.queryByText(/被我們擋下/)).not.toBeInTheDocument();
  expect(screen.queryByText("這一輪內測沒有連 AI")).not.toBeInTheDocument();
});

test("有截圖沒有收進來時寫出張數；都收到就不提", async () => {
  const report = testReport("run_demo-completed");
  server.use(http.get(REPORT, () => HttpResponse.json({ ...report, evidence_missing: 12 })));
  const { unmount } = renderApp(PATH);
  expect(await screen.findByText("有 12 張截圖沒有收進來")).toBeInTheDocument();
  expect(screen.getByText("整理問題時也沒有看到這些畫面。")).toBeInTheDocument();
  unmount();
  server.use(http.get(REPORT, () => HttpResponse.json({ ...report, evidence_missing: 0 })));
  renderApp(PATH);
  expect(await screen.findByRole("button", { name: "1. 找不到預約入口" })).toBeInTheDocument();
  expect(screen.queryByText(/沒有收進來/)).not.toBeInTheDocument();
});

test("清單放不下時寫只列出幾個與還有沒列出的；不靠數量猜", async () => {
  const report = testReport("run_demo-completed");
  const row = { host: "fonts.example", port: 443, reason: "not_allowed", count: 1 };
  server.use(http.get(REPORT, () => HttpResponse.json({ ...report, results: report.results.map((r, i) => ({ ...r, blocked_connections: [row], blocked_connections_truncated: i === 0 })) })));
  renderApp(PATH);
  expect(await screen.findByText("擋下了哪些（只列出 1 個）")).toBeInTheDocument();
  expect(screen.getByText("還有其他連線被擋下，沒有列出")).toBeInTheDocument();
});

test("清單完整時維持原樣", async () => {
  const report = testReport("run_demo-completed");
  const row = { host: "fonts.example", port: 443, reason: "not_allowed", count: 1 };
  server.use(http.get(REPORT, () => HttpResponse.json({ ...report, results: report.results.map((r) => ({ ...r, blocked_connections: [row], blocked_connections_truncated: false })) })));
  renderApp(PATH);
  expect(await screen.findByText("擋下了哪些（1）")).toBeInTheDocument();
  expect(screen.queryByText("還有其他連線被擋下，沒有列出")).not.toBeInTheDocument();
});

test("清單是空的但不完整：不放展開鈕，只寫一行", async () => {
  const report = testReport("run_demo-completed");
  server.use(http.get(REPORT, () => HttpResponse.json({ ...report, results: report.results.map((r) => ({ ...r, blocked_connections: [], blocked_connections_truncated: true })) })));
  renderApp(PATH);
  expect(await screen.findByText("被擋下的連線沒有列出")).toBeInTheDocument();
  expect(screen.queryByText(/擋下了哪些/)).not.toBeInTheDocument();
  expect(screen.queryByText("還有其他連線被擋下，沒有列出")).not.toBeInTheDocument();
});

test("整份報告沒有任何卡點圈：不寫圈的說明，改指到問題清單", async () => {
  const report = testReport("run_demo-completed");
  server.use(http.get(REPORT, () => HttpResponse.json({ ...report, issues: report.issues.map((i) => ({ ...i, markers: [] })) })));
  renderApp(PATH);
  expect(await screen.findByText("這一輪的問題沒有對應的畫面位置，請看問題清單")).toBeInTheDocument();
  expect(screen.queryByText(/圈內是問題編號/)).not.toBeInTheDocument();
});

test("一個問題也沒有：圈的說明整句不寫", async () => {
  const report = testReport("run_demo-completed");
  server.use(http.get(REPORT, () => HttpResponse.json({ ...report, issues: [] })));
  renderApp(PATH);
  expect(await screen.findByRole("img", { name: /的截圖/ })).toBeInTheDocument();
  expect(screen.queryByText(/圈內是問題編號|沒有對應的畫面位置/)).not.toBeInTheDocument();
});

const DROPPED = "有 2 則觀察引用了不存在的畫面，沒有列為問題";

test("整理完成但有項目被拿掉：清單照列，並說明原因", async () => {
  const report = testReport("run_demo-completed");
  server.use(http.get(REPORT, () => HttpResponse.json({ ...report, analysis: { status: "completed", message: DROPPED } })));
  renderApp(PATH);
  expect(await screen.findByText("有些 AI 觀察沒有列為問題")).toBeInTheDocument();
  expect(screen.getByText(DROPPED)).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "1. 找不到預約入口" })).toBeInTheDocument();
});

test("全部被拿掉時不寫「沒有發現明顯卡點」，結案依據也照實寫", async () => {
  const user = userEvent.setup();
  const report = testReport("run_demo-completed");
  server.use(http.get(REPORT, () => HttpResponse.json({ ...report, analysis: { status: "completed", message: DROPPED }, issues: [] })));
  renderApp(PATH);
  expect(await screen.findByText("沒有可列出的問題")).toBeInTheDocument();
  expect(screen.getByText(/這不代表沒有卡點/)).toBeInTheDocument();
  expect(screen.queryByText(/沒有發現明顯卡點/)).not.toBeInTheDocument();
  await user.click(screen.getByRole("button", { name: "結案" }));
  expect(screen.getByText("這一輪沒有可列出的問題，有些 AI 觀察被拿掉")).toBeInTheDocument();
});

test("下載報告：按鈕旁提醒先看截圖，失敗時說出來", async () => {
  server.use(http.get("*/testing/runs/:rid/report.html", () => new HttpResponse(null, { status: 500 })));
  renderApp(PATH);
  await userEvent.click(await screen.findByRole("button", { name: "下載報告" }));
  expect(screen.getByText("分享前請先看過截圖，裡面可能有個人資料或內部內容")).toBeInTheDocument();
  expect(await screen.findByText("下載失敗，請再按一次")).toBeInTheDocument();
});

test("問題有測試環境提醒時，原文顯示在該問題下", async () => {
  const report = testReport("run_demo-completed");
  const note = "測試時有圖片被擋下，這個問題可能是測試環境造成的，請自己打開網站確認。";
  server.use(http.get(REPORT, () => HttpResponse.json({ ...report, issues: report.issues.map((i) => ({ ...i, environment_note: note })) })));
  renderApp(PATH);
  expect((await screen.findAllByText(note)).length).toBe(report.issues.length);
});

test.each(["not_completed", "blocked_precondition", "execution_error"] as const)("沒有問題但結果是 %s 時，寫出沒完成的次數，不寫「沒有發現明顯卡點」", async (outcome) => {
  const user = userEvent.setup();
  const report = testReport("run_demo-completed");
  server.use(http.get(REPORT, () => HttpResponse.json({ ...report, analysis: { status: "completed", message: null }, issues: [], results: report.results.map((r) => ({ ...r, outcome })) })));
  renderApp(PATH);
  const said = `沒有整理出問題，但有 ${report.results.length} 次任務沒有完成`;
  expect(await screen.findByText(said)).toBeInTheDocument();
  expect(screen.getByText(/這不代表沒有卡點/)).toBeInTheDocument();
  expect(screen.queryByText(/沒有發現明顯卡點/)).not.toBeInTheDocument();
  await user.click(screen.getByRole("button", { name: "結案" }));
  expect(screen.getAllByText(said).length).toBeGreaterThan(1);
});

test("受測頁面叫過 AI 才註明內測沒有連 AI", async () => {
  server.use(http.get(REPORT, () => HttpResponse.json({ ...testReport("run_demo-completed"), preview_ai_called: true })));
  renderApp(PATH);
  expect(await screen.findByRole("heading", { name: "這一輪內測沒有連 AI" })).toBeInTheDocument();
});

const claimed = (claims: ("completed" | "gave_up" | "blocked" | null | undefined)[]) => {
  const report = testReport("run_demo-completed");
  return { ...report, results: report.results.map((r, i) => ({ ...r, outcome: "completed" as const, persona_claim: claims[i], message: claims[i] === "gave_up" ? "人設認為自己沒有做完" : "所有成功條件都有畫面證據" })) };
};

test("條件符合但人設放棄或卡住時不寫「完成」，統計另外註明", async () => {
  server.use(http.get(REPORT, () => HttpResponse.json(claimed(["gave_up", "blocked"]))));
  renderApp(PATH);
  expect(await screen.findByText(/範例人設一・.*：條件符合，但人設說放棄/)).toBeInTheDocument();
  expect(screen.getByText("人設認為自己沒有做完")).toBeInTheDocument();
  expect(screen.getByText(/範例人設二・.*：條件符合，但人設說卡住了/)).toBeInTheDocument();
  expect(screen.queryByText(/：完成/)).not.toBeInTheDocument();
  expect(screen.getByText(/條件符合 2（其中 1 位說放棄、1 位說卡住了）/)).toBeInTheDocument();
});

test.each([undefined, null, "completed"] as const)("persona_claim 是 %s 時照原本顯示", async (claim) => {
  server.use(http.get(REPORT, () => HttpResponse.json(claimed([claim, claim]))));
  renderApp(PATH);
  expect(await screen.findByText(/範例人設一・.*：完成（所有成功條件都有畫面證據）/)).toBeInTheDocument();
  expect(screen.getByText(/位人設跑完・完成 2$/)).toBeInTheDocument();
  expect(screen.queryByText(/其中|人設說/)).not.toBeInTheDocument();
});

test("沒有問題但有人設說放棄時，不寫「沒有發現明顯卡點」", async () => {
  server.use(http.get(REPORT, () => HttpResponse.json({ ...claimed(["gave_up", "completed"]), analysis: { status: "completed", message: null }, issues: [] })));
  renderApp(PATH);
  expect(await screen.findByText("沒有整理出問題，但有 1 次任務人設說沒有做完")).toBeInTheDocument();
  expect(screen.queryByText(/沒有發現明顯卡點/)).not.toBeInTheDocument();
});

test.each([["model_output_invalid", true], ["site_unreachable", false], ["idle_turn_limit_reached", false], ["browser_crashed", false], ["model_context_exceeded", false]] as const)("執行錯誤 %s：只有工具原因才說不是網站的問題，其他寫無法確定，原因保留", async (reason_code, tool) => {
  const report = testReport("run_demo-completed");
  server.use(http.get(REPORT, () => HttpResponse.json({ ...report, results: report.results.map((r) => ({ ...r, outcome: "execution_error", reason_code, message: "原因文字" })) })));
  renderApp(PATH);
  expect((await screen.findAllByText(/：執行錯誤（原因文字）/)).length).toBe(2);
  expect(screen.queryAllByText("這是測試工具的問題，不是網站的問題")).toHaveLength(tool ? 2 : 0);
  expect(screen.queryAllByText("無法確定是網站還是測試工具造成")).toHaveLength(tool ? 0 : 2);
});
