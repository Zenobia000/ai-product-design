/** 右欄決定卡的主要按鈕：不捲動就要看得到（含放大的寬螢幕與矮視窗）。 */
import { expect, test } from "@playwright/test";

const PAGES = [["pains", "real-select_pain", /^採納/], ["debate", "real-debate_decide", /用問卷驗證/], ["concept", "real-select_mvp", /開始設計介面/]] as const;
const SIZES = [{ width: 1440, height: 900 }, { width: 1920, height: 900 }, { width: 1920, height: 700 }, { width: 1024, height: 768 }];

for (const size of SIZES) {
  for (const [step, pid, name] of PAGES) {
    test(`${step} ${size.width}×${size.height}：主要按鈕在第一個畫面內`, async ({ page }, info) => {
      await page.setViewportSize(size);
      await page.goto(`/projects/${pid}/discovery/${step}`);
      const button = page.locator('[data-card="decision"]').getByRole("button", { name });
      await expect(button).toBeVisible();
      await expect(button).toBeInViewport({ ratio: 1 });
      await page.screenshot({ path: info.outputPath("fold.png") });
    });
  }
}

test("P06 用 Tab 走過選項：焦點不會停在固定的按鈕列後面", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/projects/real-debate_decide/discovery/debate");
  const card = page.locator('[data-card="decision"]');
  const fields = card.locator("input, textarea");
  const footer = card.getByRole("button", { name: /用問卷驗證/ }).locator("xpath=ancestor::div[2]");
  await fields.first().focus();
  for (let i = 1; i < (await fields.count()); i++) {
    await page.keyboard.press("Tab");
    const focused = await page.evaluate(() => document.activeElement!.getBoundingClientRect().bottom);
    expect(focused, `第 ${i + 1} 個欄位`).toBeLessThanOrEqual((await footer.boundingBox())!.y + 1);
  }
});

test("P06 右欄放得下時兩個按鈕同一行，停用原因在上面", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/projects/real-debate_decide/discovery/debate");
  const card = page.locator('[data-card="decision"]');
  const primary = (await card.getByRole("button", { name: /用問卷驗證/ }).boundingBox())!;
  const secondary = (await card.getByRole("button", { name: "直接產出產品計畫" }).boundingBox())!;
  expect(primary.y).toBe(secondary.y);
  expect((await card.getByText("至少勾 1 個假設").boundingBox())!.y).toBeLessThan(primary.y);
});
