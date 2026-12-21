/** PLAN-1 旅程（feature 01「記錄完整的原型與測試計畫」；SRS PLAN-1 DoD）：
 *  alice 只用鍵盤填七欄並存成「完整」→ 同專案 bob 看到同一份 → 他案 carol 被擋。
 *  每個畫面跑 axe（WCAG 2.1 A／AA），違規必須為 0。
 *  用 1→100 種子專案「專案丙・訂閱流程改版」（依名稱找，id 每次不同）。種子已有一份計畫，本測試再建一份。 */
import AxeBuilder from "@axe-core/playwright";
import type { Locator, Page } from "@playwright/test";
import { expect, test } from "./fixtures";

async function expectNoAxeViolations(page: Page, label: string) {
  const result = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
  const summary = result.violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).join(", ")}`);
  expect(summary, `axe（${label}）`).toEqual([]);
}

/** 只用 Tab 移到目標；同時確認每個停留點都有可見的焦點框。 */
async function tabTo(page: Page, target: Locator, max = 40) {
  for (let i = 0; i < max; i++) {
    await page.keyboard.press("Tab");
    const ring = await page.evaluate(() => {
      const el = document.activeElement as HTMLElement | null;
      if (!el || el === document.body) return true;
      const cs = getComputedStyle(el);
      return cs.outlineStyle !== "none" && parseFloat(cs.outlineWidth) >= 2;
    });
    expect(ring, "焦點框可見").toBe(true);
    if (await target.evaluate((el) => el === document.activeElement)) return;
  }
  throw new Error(`Tab ${max} 次仍到不了目標`);
}

async function switchAccount(page: Page, user: string) {
  await page.getByRole("combobox", { name: /示範帳號/ }).selectOption(user);
  await expect(page).toHaveURL(/\/projects$/);
}

const PROJECT = "專案丙・訂閱流程改版";

const PLAN = {
  目標族群: "近 3 個月有購買的訂閱用戶",
  問題: "年繳方案的入口找不找得到",
  任務1: "選擇年繳方案並完成訂閱",
  樣本條件: "5 位，近 3 個月有購買",
  成功條件: "30 秒內找到年繳入口並完成訂閱",
  複測門檻: "複測輪完成率大於 70%（完成數 ÷ 有效嘗試數；剛好 70% 不算）",
};

test("PLAN-1：登錄七欄存成完整、同專案成員可查閱、他案被擋", async ({ page, request }) => {
  // alice：專案清單
  await page.goto("/projects");
  await expect(page.getByRole("heading", { level: 1, name: "專案" })).toBeVisible();
  await expect(page.getByRole("main").getByText(PROJECT, { exact: true })).toBeVisible();
  await expectNoAxeViolations(page, "S1 專案清單");

  // 進入 S6（種子計畫）→ S5
  await page.getByRole("link", { name: `測試計畫：${PROJECT}` }).click();
  await expect(page.getByRole("heading", { level: 1 })).toBeFocused();
  await expect(page.getByText("完整", { exact: true })).toBeVisible();
  await expectNoAxeViolations(page, "S6 種子計畫");
  await page.getByRole("link", { name: "建立新的測試計畫" }).click();
  const h1 = page.getByRole("heading", { level: 1, name: new RegExp(`1→100 測試計畫：${PROJECT}`) });
  await expect(h1).toBeFocused();
  await expectNoAxeViolations(page, "S5 空白表單");

  // 只用鍵盤填寫
  const fields: [Locator, string][] = [
    [page.getByLabel("目標族群"), PLAN.目標族群],
    [page.getByLabel("問題"), PLAN.問題],
    [page.getByLabel("核心任務 第 1 項"), PLAN.任務1],
    [page.getByLabel("樣本條件"), PLAN.樣本條件],
    [page.getByLabel("成功條件"), PLAN.成功條件],
    [page.getByLabel("複測門檻"), PLAN.複測門檻],
  ];
  for (const [loc, value] of fields.slice(0, 2)) {
    await tabTo(page, loc);
    await page.keyboard.insertText(value);
  }
  // 原型版本下拉：只用方向鍵選到 v3（初測版本）
  const proto = page.getByLabel("原型版本", { exact: true });
  await tabTo(page, proto);
  for (let i = 0; i < 8 && !(await proto.inputValue()).endsWith("@3"); i++) await page.keyboard.press("ArrowDown");
  expect(await proto.inputValue()).toMatch(/@3$/);
  for (const [loc, value] of fields.slice(2)) {
    await tabTo(page, loc);
    await page.keyboard.insertText(value);
  }
  const aside = page.getByRole("complementary", { name: "完成度" });
  await expect(aside.getByText("缺漏")).toHaveCount(0);
  await expectNoAxeViolations(page, "S5 填完");

  // 連按兩次 Enter 送出：只會產生一份計畫
  const save = page.getByRole("button", { name: "儲存" });
  await tabTo(page, save);
  await page.keyboard.press("Enter");
  await page.keyboard.press("Enter");

  // S6：完整，內容一致
  await expect(page.getByText("已儲存。測試計畫完整，團隊成員可以查閱。")).toBeVisible();
  await expect(page.getByText("完整", { exact: true })).toBeVisible();
  for (const v of [PLAN.目標族群, PLAN.問題, PLAN.任務1, PLAN.樣本條件, PLAN.成功條件, PLAN.複測門檻]) {
    await expect(page.getByText(v, { exact: true })).toBeVisible();
  }
  await expect(page.getByText(/訂閱流程原型 v3.* v3/)).toBeVisible();
  await expect(page.getByText(/建立者 alice/)).toBeVisible();
  await expectNoAxeViolations(page, "S6 完整");
  const planUrl = page.url();
  const projectId = new URL(planUrl).pathname.split("/")[2];

  const list = await request.get(`http://127.0.0.1:8010/api/v1/projects/${projectId}/test-plans`, {
    headers: { "X-Demo-User": "alice" },
  });
  expect((await list.json()).items).toHaveLength(2); // 種子 1 份＋本測試 1 份（連按兩次只多 1 份）

  // bob：同專案，看得到同一份
  await switchAccount(page, "bob");
  await page.goto(planUrl);
  await expect(page.getByText(PLAN.目標族群, { exact: true })).toBeVisible();
  await expect(page.getByText(/建立者 alice/)).toBeVisible();
  await expect(page.getByText("完整", { exact: true })).toBeVisible();

  // carol：他案，直接開網址也被擋
  await switchAccount(page, "carol");
  await expect(page.getByRole("main").getByText(PROJECT, { exact: true })).toHaveCount(0);
  await page.goto(planUrl);
  await expect(page.getByRole("alert")).toHaveText(/找不到這個專案，或你不是這個專案的成員。/);
  await expect(page.getByText(PLAN.目標族群)).toHaveCount(0);
  await expectNoAxeViolations(page, "無權限");
});

test("路徑不符就導回：0→1 的專案甲開測試計畫網址，導回專案清單並說明", async ({ page, request }) => {
  const res = await request.get("http://127.0.0.1:8010/api/v1/projects", { headers: { "X-Demo-User": "alice" } });
  const zero = (await res.json()).items.find((p: { name: string }) => p.name === "專案甲");
  await page.goto(`/projects/${zero.id}/plan`);
  await expect(page).toHaveURL(/\/projects$/);
  await expect(page.getByRole("status").filter({ hasText: "是 0→1 專案" })).toBeVisible();
  await expectNoAxeViolations(page, "導回後的專案清單");
});
