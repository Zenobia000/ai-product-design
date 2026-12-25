/** 原型預覽框不能被直向版面壓扁（P11、P18 共用；單元測試量不到版面）。 */
import { expect, test } from "@playwright/test";

const PAGES = [
  ["P11", "/projects/demo-prototype/discovery/prototype", 640],
  ["P18", "/projects/demo-prototype/iteration/revisions/2", 420],
] as const;

for (const [name, path, height] of PAGES) {
  for (const viewport of [{ width: 1440, height: 900 }, { width: 1024, height: 768 }]) {
    test(`${name} 預覽框在 ${viewport.width}×${viewport.height} 維持 ${height} 高，頁面捲得到底`, async ({ page }) => {
      await page.setViewportSize(viewport);
      await page.goto(path);
      const frame = page.locator("main iframe");
      await expect(frame).toBeVisible();
      expect((await frame.boundingBox())!.height).toBeGreaterThanOrEqual(height);
      // 外框有 overflow: hidden，量它才抓得到壓扁
      expect((await frame.locator("..").boundingBox())!.height).toBeGreaterThanOrEqual(height);
      await page.locator("main").evaluate((el) => el.scrollTo(0, el.scrollHeight));
      await expect(page.locator("main > :last-child")).toBeInViewport();
    });
  }
}
