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
