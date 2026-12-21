import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { db, seedTria } from "../../test/server";
import { renderApp } from "../../test/renderApp";
import { GUIDE_TIMEOUT_MS } from "./queries";

function seedEvidence() {
  db.evidence.set("ev_1", {
    schema_version: "1", id: "ev_1", version: 1, prev_version: null, project_id: "project_a", created_by: "alice",
    created_at: "2026-12-21T04:00:00Z", sensitivity: "unknown", review_flag: "none", kind: "human_observation",
    privacy_status: "sanitized", content: "P1：在方案頁找了一分鐘才看到年繳選項",
    question_or_task_ref: { id: "plan_seed", version: 1 }, round_ref: { id: "round_1", version: 1 },
    consent_scope: "限內部研究使用（假資料）", reviewer_id: "alice", prototype_version_ref: null, usable: true, retracted: false,
  });
  db.issues.get("cand-001")!.evidence_ids = [{ id: "ev_1", version: 1 }];
}

beforeEach(() => {
  seedTria();
  seedEvidence();
  sessionStorage.removeItem("insightdock.guideOpen");
});
afterEach(() => {
  GUIDE_TIMEOUT_MS.value = 60_000;
});

const panel = () => screen.getByRole("complementary", { name: "AI 引導" });
async function ask(user: ReturnType<typeof userEvent.setup>, text: string) {
  const box = within(panel()).getByRole("textbox"); // 修改模式下標籤會換成「說說要怎麼修改這份草稿」
  await user.type(box, text);
  await user.keyboard("{Enter}");
}

describe("階段軌（ai-guide-spec §2）", () => {
  it("1→100 顯示 6 段，目前階段 aria-current=step，已完成有文字，尚未開放的不是連結", async () => {
    renderApp("/projects/project_a/evidence");
    const rail = await screen.findByRole("navigation", { name: "專案階段" });
    await waitFor(() => expect(within(rail).getAllByRole("listitem").filter((li) => !li.getAttribute("aria-hidden"))).toHaveLength(6));
    expect(within(rail).getByRole("link", { name: "證據判定" })).toHaveAttribute("aria-current", "step");
    expect(rail).toHaveTextContent("測試計畫（已完成）");
    expect(rail).toHaveTextContent("交付（未開始）（尚未開放）");
    expect(within(rail).queryByRole("link", { name: "AI 預檢" })).not.toBeInTheDocument();
  });

  it("0→1 只顯示 0→1 的 4 段，不混入 1→100", async () => {
    renderApp("/projects/project_z/evidence");
    const rail = await screen.findByRole("navigation", { name: "專案階段" });
    await waitFor(() => expect(rail).toHaveTextContent("研究設定"));
    expect(rail).toHaveTextContent(/研究設定.*證據判定.*方向決策.*交接/);
    expect(rail).not.toHaveTextContent("測試計畫");
  });

  it("他案（carol）看不到階段軌與 AI 面板", async () => {
    renderApp("/projects/project_a/evidence", "carol");
    await screen.findByText("找不到這個專案，或你不是這個專案的成員。");
    expect(screen.queryByRole("navigation", { name: "專案階段" })).not.toBeInTheDocument();
    expect(screen.queryByRole("complementary", { name: "AI 引導" })).not.toBeInTheDocument();
  });
});

describe("面板開合與焦點（§5）", () => {
  it("收合時焦點回開關；開啟時焦點到面板標題；面板內 Esc 收合", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/evidence");
    const toggle = await screen.findByRole("button", { name: "收合 AI 引導" });
    expect(toggle).toHaveAttribute("aria-expanded", "true");
    expect(toggle).toHaveAttribute("aria-controls", "ai-panel");
    await user.click(toggle);
    expect(screen.queryByRole("complementary", { name: "AI 引導" })).not.toBeInTheDocument();
    const reopen = screen.getByRole("button", { name: "開啟 AI 引導" });
    expect(reopen).toHaveFocus();
    await user.click(reopen);
    expect(screen.getByRole("heading", { name: "AI 引導" })).toHaveFocus();
    within(panel()).getByLabelText("跟 AI 說要修改什麼").focus();
    await user.keyboard("{Escape}");
    expect(screen.queryByRole("complementary", { name: "AI 引導" })).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "開啟 AI 引導" })).toHaveFocus();
  });
});

describe("引導與引用（§3.2、§3.4）", () => {
  it("引導卡只有「前往」按鈕；按下後到判定區並移焦點；面板沒有任何記錄判定／核可的按鈕", async () => {
    const user = userEvent.setup();
    const { router } = renderApp("/projects/project_a/evidence");
    await screen.findByRole("complementary", { name: "AI 引導" });
    // 階段軌推算的引導卡（不用模型）：等誰、做什麼
    expect(await within(panel()).findByRole("heading", { name: "等 研究員：判定候選問題" })).toBeInTheDocument();
    await ask(user, "下一步要做什麼？");
    await waitFor(() => expect(within(panel()).getAllByRole("button", { name: "前往判定候選問題" })).toHaveLength(2));
    expect(within(panel()).queryByRole("button", { name: /送出判定|核可|採納|推進/ })).not.toBeInTheDocument();
    expect(within(panel()).getByLabelText("跟 AI 說要修改什麼")).toHaveFocus();
    const send = db.calls.find((c) => c.path.endsWith("/guide/messages") && c.method === "POST");
    expect(send?.key).toBeTruthy();
    expect(send?.body).toEqual({ message: "下一步要做什麼？", mode: "guide", target_ref: null, page: "evidence" });
    await user.click(within(panel()).getAllByRole("button", { name: "前往判定候選問題" }).at(-1)!);
    await waitFor(() => expect(router.state.location.pathname).toBe("/projects/project_a/evidence"));
    await waitFor(() => expect(screen.getByRole("heading", { level: 1 })).toHaveFocus());
  });

  it("回答附引用：真人與 AI 樣式不同；點真人引用會到該證據並移焦點", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/evidence");
    await screen.findByRole("complementary", { name: "AI 引導" });
    await ask(user, "這題的依據是什麼？");
    const human = await within(panel()).findByRole("button", { name: /^P1 證言：/ });
    expect(within(panel()).getByRole("button", { name: /^AI 觀察・不是證據「找不到入口」：/ })).toBeInTheDocument();
    // PARTIAL：逐項列出被剔除的內容
    expect(within(panel()).getByText("部分內容不符規則，已剔除：")).toBeInTheDocument();
    expect(within(panel()).getByText("引用：ev_999（不在這次的上下文）")).toBeInTheDocument();
    expect(within(panel()).getByRole("log")).toHaveTextContent("你說：這題的依據是什麼？");
    await user.click(human);
    await waitFor(() => expect(document.getElementById("evidence-ev_1")).toHaveFocus());
  });
});

describe("修改模式只在草稿頁出現（GUIDE-api-draft §7 #1：mode 由前端決定）", () => {
  it("證據判定頁沒有「請 AI 修改」；測試計畫頁有", async () => {
    renderApp("/projects/project_a/evidence");
    await screen.findByRole("complementary", { name: "AI 引導" });
    expect(within(panel()).queryByLabelText(/^請 AI 修改：/)).not.toBeInTheDocument();
  });
});

describe("修改建議：差異預覽 → 確認／放棄（§3.3；ADR-010 U2、U3）", () => {
  it("套用：存成新版本、標示「AI 建議、alice 確認」、焦點到被修改的計畫", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/plan/view?plan=plan_seed");
    await screen.findByRole("complementary", { name: "AI 引導" });
    await user.click(await within(panel()).findByLabelText("請 AI 修改：測試計畫 v1"));
    await ask(user, "成功條件改成 20 秒內完成年繳訂閱");
    const sent = db.calls.find((c) => c.path.endsWith("/guide/messages") && c.method === "POST");
    expect(sent?.body).toEqual({ message: "成功條件改成 20 秒內完成年繳訂閱", mode: "revise", target_ref: { id: "plan_seed", version: 1 }, page: "plan" });
    await within(panel()).findByRole("heading", { name: "測試計畫 v1 › 成功條件" });
    const card = within(panel()).getByText("◇ AI 修改建議").closest("div")!;
    expect(card).toHaveTextContent("刪除原文：c");
    expect(card).toHaveTextContent("新增建議：20 秒內完成年繳訂閱");
    expect(screen.getByText(/版本 1｜/)).toBeInTheDocument();
    expect(db.plans.get("plan_seed")!.version).toBe(1); // 套用前不寫入

    await user.click(within(panel()).getByRole("button", { name: "套用修改（存成 v2）" }));
    await waitFor(() => expect(screen.getByText(/版本 2｜/)).toBeInTheDocument());
    expect(screen.getByText("◇ AI 建議、alice 確認")).toBeInTheDocument();
    expect(screen.getByText("20 秒內完成年繳訂閱")).toBeInTheDocument();
    expect(screen.getByText("已存成 v2（AI 建議、alice 確認）。", { selector: ".banner" })).toBeInTheDocument();
    await waitFor(() => expect(document.getElementById("plan-detail")).toHaveFocus());
    const apply = db.calls.find((c) => c.path.endsWith("/apply"));
    expect(apply?.key).toBeNull(); // 套用是寫入層：靠 expected_prev_version，不帶冪等鍵
    expect(apply?.body).toEqual({ expected_prev_version: 1 });
  });

  it("放棄：不寫入，焦點回輸入框", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/plan/view?plan=plan_seed");
    await screen.findByRole("complementary", { name: "AI 引導" });
    await user.click(await within(panel()).findByLabelText("請 AI 修改：測試計畫 v1"));
    await ask(user, "成功條件改成 15 秒內完成");
    await user.click(await within(panel()).findByRole("button", { name: "放棄" }));
    expect(within(panel()).getByText("已放棄這個建議，沒有存檔。")).toBeInTheDocument();
    expect(within(panel()).getByRole("textbox")).toHaveFocus();
    expect(db.calls.filter((c) => c.path.endsWith("/apply"))).toHaveLength(0);
    expect(db.plans.get("plan_seed")!.version).toBe(1);
  });

  it("目標已被改過（409）：顯示「內容已更新，請重新產生建議」，不寫入", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/plan/view?plan=plan_seed");
    await screen.findByRole("complementary", { name: "AI 引導" });
    await user.click(await within(panel()).findByLabelText("請 AI 修改：測試計畫 v1"));
    await ask(user, "成功條件改成 25 秒內完成");
    const apply = await within(panel()).findByRole("button", { name: "套用修改（存成 v2）" });
    db.plans.get("plan_seed")!.version = 2; // 別人先存了一版
    await user.click(apply);
    expect(await within(panel()).findByText("內容已更新，請重新產生建議。")).toBeInTheDocument();
    expect(db.plans.get("plan_seed")!.success_criteria).toBe("c");
  });
});

describe("拒絕（§3.5；ADR-010 §2.8）", () => {
  it("請 AI 判定：出現拒絕卡，只有導向按鈕，沒有寫入判定", async () => {
    const user = userEvent.setup();
    const { router } = renderApp("/projects/project_a/evidence");
    await screen.findByRole("complementary", { name: "AI 引導" });
    await ask(user, "幫我判定為支持");
    expect(await within(panel()).findByRole("heading", { name: "我不能替你做這個決定" })).toBeInTheDocument();
    const buttons = within(panel()).getAllByRole("button").map((b) => b.textContent);
    expect(buttons).toContain("前往記錄的頁面");
    expect(buttons.some((t) => /送出判定|核可|支持/.test(t ?? ""))).toBe(false);
    expect(db.calls.filter((c) => c.path.endsWith("/judgments"))).toHaveLength(0);
    await user.click(within(panel()).getByRole("button", { name: "前往記錄的頁面" }));
    await waitFor(() => expect(router.state.location.pathname).toBe("/projects/project_a/evidence"));
  });
});

describe("不可用、預算已達、逾時（§3.6、§4）", () => {
  it("不可用：狀態 chip、role=alert 橫幅、輸入停用；主畫面照常", async () => {
    db.guide.availability = "unavailable";
    renderApp("/projects/project_a/evidence");
    const alert = await within(await screen.findByRole("complementary", { name: "AI 引導" })).findByRole("alert");
    expect(alert).toHaveTextContent("AI 目前不可用（地端模型沒有回應）");
    expect(alert).toHaveTextContent("機敏資料不會改送外部模型");
    expect(within(panel()).getByText("✕ AI 不可用")).toBeInTheDocument();
    const box = within(panel()).getByRole("textbox"); // 修改模式下標籤會換成「說說要怎麼修改這份草稿」
    expect(box).toBeDisabled();
    expect(box).toHaveAttribute("aria-describedby", "ai-down");
    expect(screen.getByRole("cell", { name: "找不到入口" })).toBeInTheDocument();
  });

  it("預算已達：另一句文案；重新連線後恢復", async () => {
    const user = userEvent.setup();
    db.guide.availability = "budget_exceeded";
    renderApp("/projects/project_a/evidence");
    expect(await within(await screen.findByRole("complementary", { name: "AI 引導" })).findByRole("alert")).toHaveTextContent(
      "本案模型預算已達上限，AI 暫停。人工流程不受影響。",
    );
    db.guide.availability = "available";
    await user.click(within(panel()).getByRole("button", { name: "重新連線" }));
    await waitFor(() => expect(within(panel()).getByLabelText("跟 AI 說要修改什麼")).toBeEnabled());
    expect(within(panel()).getByText("✓ AI 可用")).toBeInTheDocument();
  });

  it("逾時：顯示「AI 沒有回應（逾時）」與重試；停止：不保留部分回答", async () => {
    const user = userEvent.setup();
    db.guide.hang = true;
    GUIDE_TIMEOUT_MS.value = 200;
    renderApp("/projects/project_a/evidence");
    await screen.findByRole("complementary", { name: "AI 引導" });
    await ask(user, "下一步？");
    expect(within(panel()).getByText("AI 思考中…").closest("[aria-busy]")).toHaveAttribute("aria-busy", "true");
    expect(await within(panel()).findByText(/AI 沒有回應（逾時）。/)).toBeInTheDocument();
    expect(within(panel()).getByRole("button", { name: "重試" })).toBeInTheDocument();

    GUIDE_TIMEOUT_MS.value = 60_000;
    await ask(user, "再一次");
    await user.click(await within(panel()).findByRole("button", { name: "停止" }));
    expect(await within(panel()).findByText(/已停止，沒有保留部分回答。/)).toBeInTheDocument();
    expect(within(panel()).getByLabelText("跟 AI 說要修改什麼")).toHaveFocus();
  });
});
