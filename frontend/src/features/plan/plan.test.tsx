import { describe, expect, it } from "vitest";
import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { db } from "../../test/server";
import { renderApp } from "../../test/renderApp";

const FULL = {
  目標族群: "近 3 個月有購買的訂閱用戶",
  問題: "年繳方案的入口找不找得到",
  樣本條件: "5 位，近 3 個月有購買",
  成功條件: "30 秒內找到年繳入口並完成訂閱",
  複測門檻: "v2 完成數至少比 v1 多 2（假資料，Q-002）",
};

async function fillAll(user: ReturnType<typeof userEvent.setup>) {
  for (const [label, v] of Object.entries(FULL)) {
    await user.type(screen.getByLabelText(label), v);
  }
  await user.selectOptions(screen.getByLabelText("原型版本"), "new");
  await user.type(screen.getByLabelText("原型版本名稱"), "proto-subscribe v3");
  await user.type(screen.getByLabelText("原型連結"), "https://prototype.example.test/subscribe/");
  await user.type(screen.getByLabelText("核心任務 第 1 項"), "選擇年繳方案並完成訂閱");
}

const planPosts = () => db.calls.filter((c) => c.method === "POST" && c.path.endsWith("/test-plans"));

describe("S5 測試計畫表單 → S6 查閱（PLAN-1）", () => {
  it("七欄齊備存成「完整」，S6 顯示同樣內容，並先在 CORE 登錄原型版本", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/plan");
    await screen.findByRole("heading", { level: 1, name: /專案丙/ });
    await fillAll(user);

    const aside = screen.getByRole("complementary", { name: "完成度" });
    expect(within(aside).queryAllByText("缺漏")).toHaveLength(0);

    await user.click(screen.getByRole("button", { name: "儲存" }));
    await screen.findByText("已儲存。測試計畫完整，團隊成員可以查閱。", { selector: ".banner" });
    expect(screen.getByText("完整", { selector: ".tag" })).toBeInTheDocument();
    expect(screen.getByText(FULL.目標族群)).toBeInTheDocument();
    expect(await screen.findByText(/proto-subscribe v3 v1/)).toBeInTheDocument();
    expect(screen.getByText("選擇年繳方案並完成訂閱")).toBeInTheDocument();

    const protoPost = db.calls.find((c) => c.path.endsWith("/objects"));
    expect(protoPost?.body).toMatchObject({ kind: "prototype_version" });
    expect(planPosts()[0].body).toMatchObject({
      core_tasks: ["選擇年繳方案並完成訂閱"],
      prototype_version_ref: { id: expect.any(String), version: 1 },
    });
  });

  it("缺欄位也能存成草稿，S6 標出缺漏的欄位", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/plan");
    await screen.findByRole("heading", { level: 1, name: /專案丙/ });
    await user.type(screen.getByLabelText("目標族群"), "訂閱用戶");
    await user.click(screen.getByRole("button", { name: "儲存" }));
    await screen.findByText("已存為草稿。還有 6 個欄位缺漏。", { selector: ".banner" });
    expect(screen.getByText("草稿", { selector: ".tag" })).toBeInTheDocument();
    expect(screen.getAllByText("缺漏")).toHaveLength(6);
  });

  it("連點兩下儲存只送出一次計畫", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/plan");
    await screen.findByRole("heading", { level: 1, name: /專案丙/ });
    await user.type(screen.getByLabelText("目標族群"), "x");
    const btn = screen.getByRole("button", { name: "儲存" });
    await user.dblClick(btn);
    await screen.findByText(/已存為草稿/, { selector: ".banner" });
    expect(planPosts()).toHaveLength(1);
  });

  it("儲存失敗時保留輸入，重試沿用同一把冪等鍵，最後只有一份計畫", async () => {
    const user = userEvent.setup();
    db.failNext = 1;
    renderApp("/projects/project_a/plan");
    await screen.findByRole("heading", { level: 1, name: /專案丙/ });
    await fillAll(user);
    await user.click(screen.getByRole("button", { name: "儲存" }));
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("儲存失敗：伺服器暫時無法處理");
    expect(screen.getByLabelText("目標族群")).toHaveValue(FULL.目標族群);

    await user.click(screen.getByRole("button", { name: "儲存" }));
    await screen.findByText("已儲存。測試計畫完整，團隊成員可以查閱。", { selector: ".banner" });
    const keys = planPosts().map((c) => c.key);
    expect(keys).toHaveLength(2);
    expect(keys[0]).toBe(keys[1]);
    expect(db.plans.size).toBe(1);
    // 原型版本也只登錄一次
    expect(db.objects.size).toBe(1);
  });

  it("原型版本下拉列出既有原型的所有版本，可選舊版 v3（不重新登錄）", async () => {
    const user = userEvent.setup();
    db.objects.set("proto_sub", {
      schema_version: "1", id: "proto_sub", version: 4, prev_version: 3, project_id: "project_a", created_by: "alice",
      created_at: "2026-12-21T04:00:00Z", sensitivity: "unknown", review_flag: "none",
      label: "訂閱流程原型 v4", url: "https://demo.example/subscribe/v4", allowed_domains: [],
    });
    renderApp("/projects/project_a/plan");
    await screen.findByRole("heading", { level: 1, name: /專案丙/ });
    const select = screen.getByLabelText("原型版本");
    await waitFor(() => expect(select.querySelectorAll("option")).toHaveLength(6)); // 請選擇＋v4~v1＋登錄新的
    await user.selectOptions(select, "proto_sub@3");
    expect(within(screen.getByRole("complementary", { name: "完成度" })).getAllByText("已填")).toHaveLength(1);
    await user.click(screen.getByRole("button", { name: "儲存" }));
    await screen.findByText(/已存為草稿/, { selector: ".banner" });
    expect(planPosts()[0].body).toMatchObject({ prototype_version_ref: { id: "proto_sub", version: 3 } });
    expect(db.calls.filter((c) => c.path.endsWith("/objects") && c.method === "POST")).toHaveLength(0);
  });

  it("0→1 專案開測試計畫網址時導回專案清單並說明原因", async () => {
    const { router } = renderApp("/projects/project_z/plan");
    await waitFor(() => expect(router.state.location.pathname).toBe("/projects"));
    expect(await screen.findByText(/「專案甲」是 0→1 專案，沒有測試計畫與改版方案/)).toBeInTheDocument();
  });

  it("原型版本只填一半時提示，不送出", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/plan");
    await screen.findByRole("heading", { level: 1, name: /專案丙/ });
    await user.selectOptions(screen.getByLabelText("原型版本"), "new");
    await user.type(screen.getByLabelText("原型版本名稱"), "v3");
    await user.click(screen.getByRole("button", { name: "儲存" }));
    expect(await screen.findByText("登錄新的原型版本時，名稱與連結都要填。")).toBeInTheDocument();
    expect(screen.getByLabelText("原型連結")).toHaveFocus();
    expect(planPosts()).toHaveLength(0);
  });

  it("核心任務可新增多筆，新增後焦點移到新的一筆", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/plan");
    await screen.findByRole("heading", { level: 1, name: /專案丙/ });
    await user.click(screen.getByRole("button", { name: "＋ 新增一項任務" }));
    await waitFor(() => expect(screen.getByLabelText("核心任務 第 2 項")).toHaveFocus());
  });
});

describe("S6 查閱權限（FR-PLAN-02）", () => {
  function seedPlan() {
    db.plans.set("test_plan_x", {
      schema_version: "1", id: "test_plan_x", version: 1, prev_version: null, project_id: "project_a",
      created_by: "alice", created_at: "2026-12-21T04:00:00Z", sensitivity: "unknown", review_flag: "none",
      target_segment: "訂閱用戶", research_question: "q", prototype_version_ref: null, core_tasks: ["t"],
      sample_criteria: "s", success_criteria: "c", retest_threshold: "r",
      completeness: "incomplete", missing_fields: ["prototype_version_ref"],
    });
  }

  it("同專案的 bob 看得到 alice 建的計畫", async () => {
    seedPlan();
    renderApp("/projects/project_a/plan/view", "bob");
    expect(await screen.findByText("訂閱用戶")).toBeInTheDocument();
    expect(screen.getByText(/建立者 alice/)).toBeInTheDocument();
  });

  it("他案的 carol 看到無權限，看不到內容", async () => {
    seedPlan();
    renderApp("/projects/project_a/plan/view", "carol");
    expect(await screen.findByRole("alert")).toHaveTextContent("找不到這個專案，或你不是這個專案的成員。");
    expect(screen.queryByText("訂閱用戶")).not.toBeInTheDocument();
  });
});
