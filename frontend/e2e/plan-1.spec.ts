/** PLAN-1 旅程（feature 01「記錄完整的原型與測試計畫」；SRS PLAN-1 DoD）：
 *  alice 只用鍵盤填七欄並存成「完整」→ 同專案 bob 看到同一份 → 他案 carol 被擋。
 *  每個畫面跑 axe（WCAG 2.1 A／AA），違規必須為 0。
 *  暫行：種子中同專案成員都在的只有「專案甲」（0→1）；1→100 種子專案就緒後改用它（T39）。 */
import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Locator, type Page } from "@playwright/test";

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

const PLAN = {
  目標族群: "近 3 個月有購買的訂閱用戶",
  問題: "年繳方案的入口找不找得到",
  原型版本名稱: "proto-subscribe v3",
  原型連結: "https://prototype.example.test/subscribe/",
  任務1: "選擇年繳方案並完成訂閱",
  樣本條件: "5 位，近 3 個月有購買",
  成功條件: "30 秒內找到年繳入口並完成訂閱",
  複測門檻: "v2 完成數至少比 v1 多 2（假資料，Q-002）",
};

test("PLAN-1：登錄七欄存成完整、同專案成員可查閱、他案被擋", async ({ page, request }) => {
  // alice：專案清單
  await page.goto("/projects");
  await expect(page.getByRole("heading", { level: 1, name: "專案" })).toBeVisible();
  await expect(page.getByRole("main").getByText("專案甲", { exact: true })).toBeVisible();
  await expectNoAxeViolations(page, "S1 專案清單");

  // 進入 S6（還沒有計畫）→ S5
  await page.getByRole("link", { name: /測試計畫：專案甲/ }).click();
  await expect(page.getByText("這個專案還沒有測試計畫。")).toBeVisible();
  await expect(page.getByRole("heading", { level: 1 })).toBeFocused();
  await expectNoAxeViolations(page, "S6 空狀態");
  await page.getByRole("link", { name: "建立測試計畫" }).click();
  const h1 = page.getByRole("heading", { level: 1, name: /1→100 測試計畫：專案甲/ });
  await expect(h1).toBeFocused();
  await expectNoAxeViolations(page, "S5 空白表單");

  // 只用鍵盤填寫
  const fields: [Locator, string][] = [
    [page.getByLabel("目標族群"), PLAN.目標族群],
    [page.getByLabel("問題"), PLAN.問題],
    [page.getByLabel("原型版本名稱"), PLAN.原型版本名稱],
    [page.getByLabel("原型連結"), PLAN.原型連結],
    [page.getByLabel("核心任務 第 1 項"), PLAN.任務1],
    [page.getByLabel("樣本條件"), PLAN.樣本條件],
    [page.getByLabel("成功條件"), PLAN.成功條件],
    [page.getByLabel("複測門檻"), PLAN.複測門檻],
  ];
  for (const [loc, value] of fields) {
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
  await expect(page.getByText(/proto-subscribe v3 v1/)).toBeVisible();
  await expect(page.getByText(/建立者 alice/)).toBeVisible();
  await expectNoAxeViolations(page, "S6 完整");
  const planUrl = page.url();
  const projectId = new URL(planUrl).pathname.split("/")[2];

  const list = await request.get(`http://127.0.0.1:8010/api/v1/projects/${projectId}/test-plans`, {
    headers: { "X-Demo-User": "alice" },
  });
  expect((await list.json()).items).toHaveLength(1);

  // bob：同專案，看得到同一份
  await switchAccount(page, "bob");
  await page.getByRole("link", { name: /測試計畫：專案甲/ }).click();
  await expect(page.getByText(PLAN.目標族群, { exact: true })).toBeVisible();
  await expect(page.getByText(/建立者 alice/)).toBeVisible();
  await expect(page.getByText("完整", { exact: true })).toBeVisible();

  // carol：他案，直接開網址也被擋
  await switchAccount(page, "carol");
  await expect(page.getByRole("main").getByText("專案甲", { exact: true })).toHaveCount(0);
  await page.goto(planUrl);
  await expect(page.getByRole("alert")).toHaveText(/找不到這個專案，或你不是這個專案的成員。/);
  await expect(page.getByText(PLAN.目標族群)).toHaveCount(0);
  await expectNoAxeViolations(page, "無權限");
});
