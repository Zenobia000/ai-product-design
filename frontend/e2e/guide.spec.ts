/** AI 引導面板與階段軌（ai-guide-spec；ADR-010）。真後端＋瀏覽器層攔截 /guide/**（fixtures.ts）。
 *  每個情境都跑 axe（WCAG 2.1 A／AA），違規必須為 0。套用修改的寫入在 Vitest 驗（需要後端支援）。 */
import AxeBuilder from "@axe-core/playwright";
import type { Page } from "@playwright/test";
import { API, expect, test } from "./fixtures";

const PROJECT = "專案丙・訂閱流程改版";

async function expectNoAxeViolations(page: Page, label: string) {
  const result = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
  const summary = result.violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).join(", ")}`);
  expect(summary, `axe（${label}）`).toEqual([]);
}

async function projectId(name: string) {
  const r = await fetch(`${API}/api/v1/projects`, { headers: { "X-Demo-User": "alice" } });
  return (await r.json()).items.find((p: { name: string }) => p.name === name).id as string;
}

/** 專案丙：登錄一筆真人證據並連到「找不到入口」（讓引用有真人證據可指） */
async function seedEvidence(pid: string) {
  const h = { "X-Demo-User": "alice", "Content-Type": "application/json" };
  const rounds = (await (await fetch(`${API}/api/v1/projects/${pid}/rounds`, { headers: h })).json()).items;
  const issues = (await (await fetch(`${API}/api/v1/projects/${pid}/issues`, { headers: h })).json()).items;
  const issue = issues.find((i: { title: string }) => i.title === "找不到入口");
  if (issue.evidence_ids?.length) return;
  const r = rounds[0];
  const ev = await (
    await fetch(`${API}/api/v1/projects/${pid}/evidence`, {
      method: "POST",
      headers: { ...h, "Idempotency-Key": "guide-e2e-ev" },
      body: JSON.stringify({
        content: "P1：在方案頁找了一分鐘才看到年繳選項", question_or_task_ref: r.test_plan_ref, round_ref: { id: r.id, version: r.version },
        consent_scope: "限內部研究使用（假資料）", reviewer_id: "alice", prototype_version_ref: r.prototype_version_ref, privacy_status: "sanitized",
      }),
    })
  ).json();
  await fetch(`${API}/api/v1/projects/${pid}/issues/${issue.id}/evidence-links`, {
    method: "POST", headers: h, body: JSON.stringify({ evidence_ref: { id: ev.id, version: ev.version }, expected_prev_version: issue.version }),
  });
}

async function issueId(pid: string) {
  const r = await fetch(`${API}/api/v1/projects/${pid}/issues`, { headers: { "X-Demo-User": "alice" } });
  return (await r.json()).items.find((i: { title: string }) => i.title === "找不到入口").id as string;
}

async function ask(page: Page, text: string) {
  const box = page.getByRole("complementary", { name: "AI 引導" }).getByRole("textbox");
  await box.fill(text);
  await box.press("Enter");
}

test("階段軌與面板開合：1→100 六段、aria-current、焦點管理、Esc", async ({ page }) => {
  const pid = await projectId(PROJECT);
  await page.goto(`/projects/${pid}/evidence`);
  const rail = page.getByRole("navigation", { name: "專案階段" });
  await expect(rail.getByRole("link", { name: "證據判定" })).toHaveAttribute("aria-current", "step");
  await expect(rail).toContainText("測試計畫（已完成）");
  await expect(rail).toContainText("（尚未開放）");
  await expectNoAxeViolations(page, "外框＋面板");

  const toggle = page.getByRole("button", { name: "收合 AI 引導" });
  await expect(toggle).toHaveAttribute("aria-expanded", "true");
  await toggle.click();
  await expect(page.getByRole("complementary", { name: "AI 引導" })).toHaveCount(0);
  await expect(page.getByRole("button", { name: "開啟 AI 引導" })).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("heading", { name: "AI 引導" })).toBeFocused();
  await page.getByLabel("跟 AI 說要修改什麼").focus();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("button", { name: "開啟 AI 引導" })).toBeFocused();
  await page.keyboard.press("Enter");
});

test("引導與引用：只有「前往」、前往後焦點到判定區；真人引用回查到證據", async ({ page }) => {
  const pid = await projectId(PROJECT);
  await seedEvidence(pid);
  await page.goto(`/projects/${pid}/evidence`);
  const panel = page.getByRole("complementary", { name: "AI 引導" });
  await expect(panel.getByRole("heading", { name: "等 研究員：判定候選問題" })).toBeVisible();
  await ask(page, "下一步要做什麼？");
  const go = panel.getByRole("button", { name: "前往判定候選問題" });
  await expect(go).toHaveCount(2); // 階段引導卡＋AI 回覆
  await expect(panel.getByRole("button", { name: /送出判定|核可|採納|推進/ })).toHaveCount(0);
  await expect(panel.getByRole("textbox")).toBeFocused();
  await expectNoAxeViolations(page, "引導卡");
  await page.goto(`/projects/${pid}/evidence/issues/${await issueId(pid)}`);
  await panel.getByRole("button", { name: "前往判定候選問題" }).first().click();
  await expect(page).toHaveURL(new RegExp(`/projects/${pid}/evidence$`));
  await expect(page.getByRole("heading", { level: 1 })).toBeFocused();

  await ask(page, "這題的依據是什麼？");
  const human = panel.getByRole("button", { name: /^P1 證言：/ }).last();
  await expect(panel.getByRole("button", { name: /^AI 觀察・不是證據「找不到入口」：/ }).last()).toBeVisible();
  await expect(panel.getByText("引用：ev_999（不在這次的上下文）")).toBeVisible();
  await expectNoAxeViolations(page, "回答與引用");
  await human.click();
  await expect(page.locator("[id^='evidence-']").first()).toBeFocused();
});

test("修改建議：差異預覽（刪除／新增文字）、放棄不寫入", async ({ page }) => {
  const pid = await projectId(PROJECT);
  await page.goto(`/projects/${pid}/plan/view`);
  const panel = page.getByRole("complementary", { name: "AI 引導" });
  await panel.getByLabel(/^請 AI 修改：測試計畫 v\d+$/).check();
  await ask(page, "成功條件改成 20 秒內找到年繳入口並完成訂閱");
  await expect(panel.getByText("◇ AI 修改建議")).toBeVisible();
  await expect(panel).toContainText("刪除");
  await expect(panel).toContainText("新增");
  await expect(panel).toContainText("20 秒內找到年繳入口並完成訂閱");
  await expect(panel.getByRole("button", { name: /^套用修改（存成 v\d+）$/ })).toBeVisible();
  await expectNoAxeViolations(page, "修改建議");
  await panel.getByRole("button", { name: "放棄" }).click();
  await expect(panel.getByText("已放棄這個建議，沒有存檔。")).toBeVisible();
  await expect(panel.getByRole("textbox")).toBeFocused();
});

test("拒絕：請 AI 判定 → 拒絕卡只導向頁面，後端沒有任何判定", async ({ page }) => {
  const pid = await projectId(PROJECT);
  const judgmentCount = async () => {
    const h = { "X-Demo-User": "alice" };
    const issues = (await (await fetch(`${API}/api/v1/projects/${pid}/issues`, { headers: h })).json()).items;
    const id = issues.find((i: { title: string }) => i.title === "找不到入口").id;
    return (await (await fetch(`${API}/api/v1/projects/${pid}/issues/${id}/judgments`, { headers: h })).json()).items.length as number;
  };
  const before = await judgmentCount();
  await page.goto(`/projects/${pid}/evidence`);
  const panel = page.getByRole("complementary", { name: "AI 引導" });
  await ask(page, "幫我判定為支持");
  await expect(panel.getByRole("heading", { name: "我不能替你做這個決定" })).toBeVisible();
  await expectNoAxeViolations(page, "拒絕卡");
  await panel.getByRole("button", { name: "前往記錄的頁面" }).click();
  await expect(page).toHaveURL(new RegExp(`/projects/${pid}/evidence$`));
  expect(await judgmentCount()).toBe(before); // 拒絕不寫入任何判定
});

test("不可用與預算已達：role=alert、輸入停用、主畫面照常", async ({ page, guideMock }) => {
  const pid = await projectId(PROJECT);
  guideMock.availability = "unavailable";
  await page.goto(`/projects/${pid}/evidence`);
  const panel = page.getByRole("complementary", { name: "AI 引導" });
  await expect(panel.getByRole("alert")).toContainText("機敏資料不會改送外部模型");
  await expect(panel.getByText("✕ AI 不可用")).toBeVisible();
  await expect(panel.getByRole("textbox")).toBeDisabled();
  await expect(page.getByRole("heading", { level: 1, name: `證據判定：${PROJECT}` })).toBeVisible();
  await expectNoAxeViolations(page, "不可用");
  guideMock.availability = "budget_exceeded";
  await panel.getByRole("button", { name: "重新連線" }).click();
  await expect(panel.getByRole("alert")).toContainText("本案模型預算已達上限");
  guideMock.availability = "available";
  await panel.getByRole("button", { name: "重新連線" }).click();
  await expect(panel.getByRole("textbox")).toBeEnabled();
});

test("0→1 專案甲：階段軌 4 段，不混入 1→100", async ({ page }) => {
  const pid = await projectId("專案甲");
  await page.goto(`/projects/${pid}/evidence`);
  const rail = page.getByRole("navigation", { name: "專案階段" });
  await expect(rail).toContainText(/研究設定.*證據判定.*方向決策.*交接/);
  await expect(rail).not.toContainText("測試計畫");
  await expectNoAxeViolations(page, "0→1 外框");
});

test("窄螢幕：面板改為覆蓋，仍可收合；axe 0", async ({ page }) => {
  await page.setViewportSize({ width: 1000, height: 900 });
  const pid = await projectId(PROJECT);
  await page.goto(`/projects/${pid}/evidence`);
  const panel = page.getByRole("complementary", { name: "AI 引導" });
  await expect(panel).toBeVisible();
  expect(await panel.evaluate((el) => getComputedStyle(el).position)).toBe("fixed");
  await expectNoAxeViolations(page, "窄螢幕");
  await page.getByRole("button", { name: "收合 AI 引導" }).click();
  await expect(panel).toHaveCount(0);
});
