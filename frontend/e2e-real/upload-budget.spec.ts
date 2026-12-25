/**
 * 上傳專案（1→100）在 P13 到花費上限 → 調高 → 自動續跑，接真後端（假模型）。
 * 後端要用 IDEA2POC_BUDGET_USD=0 啟動（專案一建立就在上限），所以要單獨跑：
 *   E2E_BUDGET=1 npx playwright test -c playwright.real.config.ts upload-budget
 */
import { expect, test } from "@playwright/test";

test.skip(!process.env.E2E_BUDGET, "需要上限為 0 的後端");

test("到上限後調高，產生人設自己接著做完", async ({ page }) => {
  await page.goto("/upload");
  await page.getByLabel("選擇檔案").setInputFiles({ name: "site.html", mimeType: "text/html", buffer: Buffer.from("<!doctype html><title>x</title><h1>座位預約</h1>") });
  await page.getByLabel(/這個產品是做什麼的/).fill("預約圖書館座位");
  await page.getByLabel("專案名稱").fill(`上限 ${Date.now().toString(36)}`);
  await page.getByRole("radio", { name: /可以送到雲端 AI/ }).check();
  await page.getByRole("button", { name: "建立測試計畫" }).click();
  await page.waitForURL(/testing\/personas$/);

  await page.getByRole("button", { name: "產生人設" }).click();
  const paused = page.getByText("已暫停：花費到上限了");
  await expect(paused).toBeVisible();
  await page.reload();
  await expect(paused).toBeVisible();

  await page.getByLabel(/新的上限/).fill("5");
  await page.getByRole("button", { name: "調高上限並繼續" }).click();
  // 不再按「產生人設」：調高後原本的工作要自己續跑
  await expect(page.getByRole("button", { name: /確認/ }).first()).toBeVisible();
  await expect(paused).toHaveCount(0);
});
