/** 「跳到主要內容」要把焦點帶到主欄（主欄可聚焦，矮螢幕才能用鍵盤捲）。 */
import { expect, test } from "@playwright/test";

test("跳到主要內容", async ({ page }) => {
  await page.goto("/projects/real-confirm_brief/discovery/intake");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  const skip = page.getByRole("link", { name: "跳到主要內容" });
  await skip.focus();
  await page.keyboard.press("Enter");
  await expect(page.locator("main")).toBeFocused();
});
